"""Laboratorio 27 — control de calidad técnico de una entrega.

1. Genera con FFmpeg una entrega v1 con defectos típicos (cadencia
   de 30 cuadros/s, 1 s de negro, audio a 44,1 kHz y demasiado alto)
   y la v2 corregida: exportada de nuevo a 25 cuadros/s, remuestreada
   a 48 kHz y normalizada con loudnorm en dos pasadas.
2. Mide cada archivo: ffprobe; sonoridad y pico verdadero con el
   filtro ebur128 de FFmpeg y, como segundo medidor, con
   libro_av.sonoridad; negro inicial con blackdetect.
3. Compara con laboratorios/27_especificacion.json (libro_av.qc) y
   escribe el informe de aceptación o de rechazo.
La señal es sintética (carta de ajuste y ruido rosa con semilla).
Escribe resultados/27_control_calidad.json y los informes breves
resultados/27_informe_v1.txt y _v2.txt; los vídeos van a
~/.cache/libro022/lab27/.

Uso: python laboratorios/27_control_calidad.py [--archivo X.mov]
     (con --archivo, solo mide y juzga tu propia entrega)
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import qc  # noqa: E402
from libro_av import sonoridad as SON  # noqa: E402

CACHE = Path.home() / ".cache" / "libro022" / "lab27"
ESP = json.loads((Path(__file__).parent / "27_especificacion.json")
                 .read_text())
SEG = 12
# programa: ruido rosa con dos niveles alternos (habla y pausas)
AUDIO = ("anoisesrc=color=pink:seed=27:amplitude=0.5:"
         "sample_rate={fs},volume='if(lt(mod(t,10),6),1,0.25)'"
         ":eval=frame,pan=stereo|c0=c0|c1=c0")
SUBIDA = ",volume=7dB"      # el defecto de nivel de la v1


def ffmpeg(*args: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-nostats",
                        *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stderr


def generar_v1(ruta: Path) -> None:
    ffmpeg("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30,"
           "fade=t=in:st=1:d=0.04", "-f", "lavfi",
           "-i", AUDIO.format(fs=44_100) + SUBIDA, "-t", str(SEG),
           "-c:v", "prores_ks", "-profile:v", "3",
           "-pix_fmt", "yuv422p10le", "-c:a", "pcm_s24le", str(ruta))


def generar_v2(ruta: Path) -> dict:
    """Vídeo exportado de nuevo a 25 cuadros/s; el audio de la v1,
    remuestreado a 48 kHz y normalizado en dos pasadas."""
    obj = f"I={ESP['sonoridad_lufs']}:TP=-2:LRA=11"
    base = (AUDIO.format(fs=44_100) + SUBIDA
            + ",aresample=48000:resampler=soxr")
    err = ffmpeg("-f", "lavfi", "-i", base, "-t", str(SEG),
                 "-af", f"loudnorm={obj}:print_format=json",
                 "-f", "null", "-")
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    medido = (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
              f":measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}"
              f":offset={m['target_offset']}:linear=true")
    ffmpeg("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=25",
           "-f", "lavfi", "-i", base, "-t", str(SEG),
           "-af", f"loudnorm={obj}{medido},aresample=48000,"
           "aformat=channel_layouts=stereo",
           "-c:v", "prores_ks", "-profile:v", "3",
           "-pix_fmt", "yuv422p10le", "-c:a", "pcm_s24le", str(ruta))
    return {k: float(m[k]) for k in ("input_i", "input_tp",
                                     "input_lra")}


def medir(ruta: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams",
                        "-show_format", "-of", "json", str(ruta)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next(s for s in d["streams"] if s["codec_type"] == "audio")
    err = ffmpeg("-i", str(ruta), "-map", "0:a",
                 "-af", "ebur128=peak=true", "-f", "null", "-")
    resumen = err[err.rindex("Summary:"):]
    i_ff = float(re.search(r"I:\s+(-?[\d.]+) LUFS", resumen).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", resumen).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", resumen).group(1))
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta),
                          "-map", "0:a", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, dtype=np.float32).reshape(
        -1, int(a["channels"])).astype(np.float64)
    fs = int(a["sample_rate"])
    neg = ffmpeg("-i", str(ruta), "-map", "0:v",
                 "-vf", "blackdetect=d=0.1:pix_th=0.10",
                 "-f", "null", "-")
    b = re.search(r"black_start:0(?:\.0+)? black_end:([\d.]+)", neg)
    return {"formato": d["format"]["format_name"],
            "duracion_s": float(d["format"]["duration"]),
            "video": {"codec": v["codec_name"],
                      "perfil": v.get("profile"),
                      "ancho": v["width"], "alto": v["height"],
                      "fps": v["r_frame_rate"],
                      "pix_fmt": v["pix_fmt"]},
            "audio": {"codec": a["codec_name"], "fs": fs,
                      "canales": int(a["channels"])},
            "sonoridad": {"I": i_ff, "LRA": lra, "TP": tp,
                          "I_python": SON.integrada(x, fs),
                          "TP_python": SON.pico_verdadero(x, fs)},
            "negro_inicial_s": float(b.group(1)) if b else 0.0}


def juzgar(nombre: str, ruta: Path) -> dict:
    m = medir(ruta)
    p = qc.comprobar(m, ESP)
    return {"medidas": m, "pruebas": [vars(x) for x in p],
            "fallos": [x.id for x in p if not x.ok],
            "informe": qc.informe(nombre, p)}


def ejecutar(conservar: bool = False) -> dict:
    if CACHE.exists():
        shutil.rmtree(CACHE)
    CACHE.mkdir(parents=True)
    v1, v2 = CACHE / "entrega-v1.mov", CACHE / "entrega-v2.mov"
    generar_v1(v1)
    primera = generar_v2(v2)
    version = subprocess.run(["ffmpeg", "-version"],
                             capture_output=True,
                             text=True).stdout.split("\n")[0]
    res = {"ffmpeg": version, "segundos": SEG, "especificacion": ESP,
           "loudnorm_primera_pasada": primera,
           "v1": juzgar("entrega-v1.mov", v1),
           "v2": juzgar("entrega-v2.mov", v2)}
    if not conservar:
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--archivo")
    ap.add_argument("--conservar", action="store_true")
    a = ap.parse_args()
    if a.archivo:
        print(juzgar(Path(a.archivo).name, Path(a.archivo))["informe"])
        raise SystemExit
    r = ejecutar(a.conservar)
    salida = REPO / "resultados" / "27_control_calidad.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    for v in ("v1", "v2"):   # informes breves, para el libro
        p = [qc.Prueba(**x) for x in r[v]["pruebas"]]
        (REPO / "resultados" / f"27_informe_{v}.txt").write_text(
            qc.informe_corto(f"entrega-{v}.mov", p))
    print(r["v1"]["informe"], "\n")
    print(r["v2"]["informe"])
