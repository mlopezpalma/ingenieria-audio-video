"""Laboratorio 17 — curvas de calidad frente a tasa binaria.

Genera 3 s de una señal de prueba 720p25 (carta en movimiento con un
ruido temporal suave) y la guarda sin pérdidas (FFV1) como
referencia. La codifica con:
  - H.264 (libx264), HEVC (libx265) y AV1 (libaom-av1) a varios
    valores de CRF, para trazar la curva tasa-calidad de cada uno;
  - H.264 solo intracuadro (-g 1), para ver lo que aporta la
    predicción entre cuadros;
  - dos códecs de producción: ProRes 422 HQ (prores_ks) y DNxHR HQ.
Mide la tasa con ffprobe, y la PSNR y el SSIM de la luminancia con
los filtros psnr y ssim de FFmpeg. Si FFmpeg tiene libvmaf, mide
también VMAF; si no, lo anota. Escribe resultados/17_tasa_calidad.json.
Los vídeos van a ~/.cache/libro022/lab17 y se borran al final.

Uso: python laboratorios/17_tasa_calidad.py [--segundos 3]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CACHE = Path.home() / ".cache" / "libro022" / "lab17"
FUENTE = ("testsrc2=size=1280x720:rate=25,"
          "noise=alls=3:allf=t,format=yuv420p")
CRF = {"h264": (18, 23, 28, 33, 38),
       "hevc": (18, 23, 28, 33, 38),
       "av1": (25, 32, 39, 46, 53)}


def ffmpeg(*args: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *args],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stderr


def tasa_video(ruta: Path) -> int:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams",
                        "v:0", "-show_entries", "stream=bit_rate",
                        "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, check=True)
    txt = r.stdout.strip()
    if txt.isdigit():
        return int(txt)
    return 0


def hay_vmaf() -> bool:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"],
                       capture_output=True, text=True)
    return "libvmaf" in r.stdout


def medir(copia: Path, ref: Path, vmaf: bool) -> dict:
    """PSNR y SSIM de Y (y VMAF si hay) de la copia frente a ref."""
    filtro = ("[0:v]format=yuv420p[a];[1:v]format=yuv420p[b];"
              "[a]split[a1][a2];[b]split[b1][b2];"
              "[a1][b1]psnr;[a2][b2]ssim")
    err = ffmpeg("-i", str(copia), "-i", str(ref), "-lavfi", filtro,
                 "-f", "null", "-")
    p = re.search(r"PSNR y:([\d.]+)", err)
    s = re.search(r"SSIM Y:([\d.]+)", err)
    out = {"psnr_y": float(p.group(1)), "ssim_y": float(s.group(1))}
    if vmaf:
        e = ffmpeg("-i", str(copia), "-i", str(ref), "-lavfi",
                   "libvmaf", "-f", "null", "-")
        out["vmaf"] = float(re.search(r"VMAF score: ([\d.]+)",
                                      e).group(1))
    return out


def codificar(ref: Path, nombre: str, args: list, vmaf: bool,
              ext: str = "mp4") -> dict:
    sal = CACHE / f"{nombre}.{ext}"
    ffmpeg("-i", str(ref), *args, "-an", str(sal))
    return {"bit_rate": tasa_video(sal) or
            int(sal.stat().st_size * 8 / SEG), "bytes":
            sal.stat().st_size, **medir(sal, ref, vmaf)}


SEG = 3.0


def ejecutar(segundos: float = 3.0, conservar: bool = False,
             crf: dict | None = None) -> dict:
    global SEG
    SEG = segundos
    crf = crf or CRF
    CACHE.mkdir(parents=True, exist_ok=True)
    ref = CACHE / "ref.mkv"
    ffmpeg("-f", "lavfi", "-i", FUENTE, "-t", str(segundos),
           "-c:v", "ffv1", str(ref))
    vmaf = hay_vmaf()
    curvas = {"h264": {}, "hevc": {}, "av1": {}}
    for q in crf["h264"]:
        curvas["h264"][str(q)] = codificar(ref, f"h264-{q}", [
            "-c:v", "libx264", "-preset", "medium", "-crf", str(q)],
            vmaf)
    for q in crf["hevc"]:
        curvas["hevc"][str(q)] = codificar(ref, f"hevc-{q}", [
            "-c:v", "libx265", "-preset", "medium", "-crf", str(q),
            "-x265-params", "log-level=error"], vmaf)
    for q in crf["av1"]:
        curvas["av1"][str(q)] = codificar(ref, f"av1-{q}", [
            "-c:v", "libaom-av1", "-cpu-used", "8", "-row-mt", "1",
            "-crf", str(q), "-b:v", "0"], vmaf)
    intra = codificar(ref, "h264-intra", [
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-g", "1"], vmaf)
    prores = codificar(ref, "prores-hq", [
        "-c:v", "prores_ks", "-profile:v", "3",
        "-pix_fmt", "yuv422p10le"], vmaf, "mov")
    dnxhr = codificar(ref, "dnxhr-hq", [
        "-c:v", "dnxhd", "-profile:v", "dnxhr_hq",
        "-pix_fmt", "yuv422p"], vmaf, "mxf")
    version = subprocess.run(["ffmpeg", "-version"],
                             capture_output=True,
                             text=True).stdout.split("\n")[0]
    res = {"segundos": segundos, "ffmpeg": version, "fuente": FUENTE,
           "ancho": 1280, "alto": 720, "fps": 25,
           "vmaf": "medido" if vmaf else
           "no disponible (FFmpeg sin libvmaf)",
           "curvas": curvas, "h264_intra_crf23": intra,
           "prores_hq": prores, "dnxhr_hq": dnxhr}
    if not conservar:
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--segundos", type=float, default=3.0)
    ap.add_argument("--conservar", action="store_true")
    a = ap.parse_args()
    r = ejecutar(a.segundos, a.conservar)
    salida = REPO / "resultados" / "17_tasa_calidad.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
