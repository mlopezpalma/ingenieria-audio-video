"""Laboratorio 1 — la cadena audiovisual en un ordenador, con FFmpeg.

Genera 4 s de una señal de prueba 1080p50 (carta en movimiento con
ruido temporal, que imita el de un sensor) con un tono de 1 kHz a
−20 dBFS, y la pasa por tres eslabones de la cadena:
  1. máster sin comprimir: vídeo v210 (4:2:2, 10 bits) y audio PCM
     de 24 bits a 48 kHz, en MOV;
  2. intermedio: Apple ProRes 422 HQ (codificador prores_ks), en MOV;
  3. distribución: H.264 (libx264, CRF 23, 4:2:0 de 8 bits) y AAC
     a 128 kb/s, en MP4.
Mide con ffprobe el tamaño y la tasa de cada flujo, y con el filtro
psnr la diferencia de cada copia con el máster. Escribe
resultados/01_cadena.json. Los vídeos van a ~/.cache/libro022/ y se
borran al final.

Uso: python laboratorios/01_cadena_ffmpeg.py [--segundos 4]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CACHE = Path.home() / ".cache" / "libro022" / "lab01"
FUENTE = ("testsrc2=size=1920x1080:rate=50,noise=alls=6:allf=t,"
          "format=yuv422p10le")
TONO = "sine=frequency=1000:sample_rate=48000"


def ffmpeg(*args: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *args],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stderr


def flujos(ruta: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams",
                        "-show_format", "-of", "json", str(ruta)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    out = {"bytes": ruta.stat().st_size,
           "duracion_s": float(d["format"]["duration"])}
    for s in d["streams"]:
        out[s["codec_type"]] = {"codec": s["codec_name"],
                                "bit_rate": int(s.get("bit_rate", 0)),
                                "pix_fmt": s.get("pix_fmt")}
    return out


def psnr(copia: Path, master: Path) -> dict:
    """PSNR de la copia frente al máster, en 4:2:2 de 10 bits."""
    err = ffmpeg("-i", str(copia), "-i", str(master), "-lavfi",
                 "[0:v]format=yuv422p10le[a];"
                 "[1:v]format=yuv422p10le[b];[a][b]psnr",
                 "-f", "null", "-")
    m = re.search(r"PSNR y:([\d.]+) u:([\d.]+) v:([\d.]+) "
                  r"average:([\d.]+)", err)
    return {k: float(v) for k, v in zip(("y", "u", "v", "media"),
                                        m.groups())}


def ejecutar(segundos: float = 4.0, conservar: bool = False,
             crf: int = 23) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    master = CACHE / "1-master-v210.mov"
    prores = CACHE / "2-prores-hq.mov"
    h264 = CACHE / "3-distribucion.mp4"
    t = str(segundos)
    ffmpeg("-f", "lavfi", "-i", FUENTE, "-f", "lavfi", "-i", TONO,
           "-t", t, "-af", "volume=-20dB", "-c:v", "v210",
           "-c:a", "pcm_s24le", "-ac", "2", str(master))
    ffmpeg("-i", str(master), "-c:v", "prores_ks", "-profile:v", "3",
           "-c:a", "copy", str(prores))
    ffmpeg("-i", str(master), "-c:v", "libx264", "-preset", "medium",
           "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac",
           "-b:a", "128k", str(h264))
    version = subprocess.run(["ffmpeg", "-version"],
                             capture_output=True,
                             text=True).stdout.split("\n")[0]
    res = {"segundos": segundos, "ffmpeg": version,
           "fuente": FUENTE, "crf": crf, "tono": TONO + ", -20 dBFS",
           "master": flujos(master), "prores_hq": flujos(prores),
           "h264": flujos(h264),
           "psnr_prores": psnr(prores, master),
           "psnr_h264": psnr(h264, master)}
    if not conservar:
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--segundos", type=float, default=4.0)
    ap.add_argument("--conservar", action="store_true")
    a = ap.parse_args()
    r = ejecutar(a.segundos, a.conservar)
    salida = REPO / "resultados" / "01_cadena.json"
    salida.write_text(json.dumps(r, indent=1,
                                 ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
