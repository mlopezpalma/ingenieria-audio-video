"""Laboratorio 18 — proxies con FFmpeg y sincronización multicámara.

Parte A. Genera 4 s de un máster 1080p25 (carta en movimiento con
ruido temporal) en ProRes 422 HQ y, a partir de él, tres proxies:
ProRes 422 Proxy a 1920 × 1080 y a 960 × 540, y H.264 a 960 × 540
solo intracuadro. Mide con ffprobe tasa y tamaño, y la PSNR de cada
proxy reescalado a 1080 frente al máster.
Parte B. Simula el sonido de dos cámaras que graban la misma escena:
la B arranca más tarde, con otra ganancia, otro ruido y un micrófono
más oscuro (paso bajo). Encuentra el desfase por correlación
cruzada y lo convierte en cuadros.
Escribe resultados/18_proxies_sincro.json. Vídeos en
~/.cache/libro022/lab18, que se borra al final.

Uso: python laboratorios/18_proxies_sincro.py [--segundos 4]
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
from scipy import signal

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import medios as M  # noqa: E402

CACHE = Path.home() / ".cache" / "libro022" / "lab18"
FUENTE = ("testsrc2=size=1920x1080:rate=25,noise=alls=6:allf=t,"
          "format=yuv422p10le")
PROXIES = {
    "prores_proxy_1080": ["-c:v", "prores_ks", "-profile:v", "0"],
    "prores_proxy_540": ["-vf", "scale=960:540", "-c:v", "prores_ks",
                         "-profile:v", "0"],
    "h264_intra_540": ["-vf", "scale=960:540", "-c:v", "libx264",
                       "-crf", "23", "-g", "1", "-pix_fmt", "yuv420p"],
}
FS = 48_000
DESFASE_REAL = 1.37        # s (dato del montaje simulado)


def ffmpeg(*args: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *args],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stderr


def tasa_y_bytes(ruta: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams",
                        "v:0", "-show_entries", "stream=bit_rate",
                        "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, check=True)
    return {"bit_rate": int(r.stdout.strip()),
            "bytes": ruta.stat().st_size}


def psnr_1080(proxy: Path, master: Path) -> float:
    err = ffmpeg("-i", str(proxy), "-i", str(master), "-lavfi",
                 "[0:v]scale=1920:1080,format=yuv422p10le[a];"
                 "[1:v]format=yuv422p10le[b];[a][b]psnr",
                 "-f", "null", "-")
    return float(re.search(r"PSNR y:([\d.]+)", err).group(1))


def parte_a(segundos: float) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    master = CACHE / "master-hq.mov"
    ffmpeg("-f", "lavfi", "-i", FUENTE, "-t", str(segundos),
           "-c:v", "prores_ks", "-profile:v", "3", str(master))
    out = {"master_hq": tasa_y_bytes(master)}
    for nombre, args in PROXIES.items():
        p = CACHE / f"{nombre}.mov"
        ffmpeg("-i", str(master), *args, str(p))
        out[nombre] = {**tasa_y_bytes(p), "psnr_y": psnr_1080(p, master)}
    return out


def escena(segundos: float, semilla: int = 18) -> np.ndarray:
    """Sonido de la escena: voz simulada (ráfagas de ruido modulado)
    y una palmada de claqueta al principio."""
    rng = np.random.default_rng(semilla)
    n = int(segundos * FS)
    t = np.arange(n) / FS
    env = (np.sin(2 * np.pi * 3.1 * t) > 0.2) * (0.5 + 0.5 *
                                                 np.sin(2 * np.pi * 0.7 * t))
    x = 0.2 * env * rng.normal(size=n)
    x[int(0.5 * FS):int(0.5 * FS) + 200] += rng.normal(size=200)
    return x


def parte_b(segundos: float = 12.0) -> dict:
    rng = np.random.default_rng(81)
    n = int(segundos * FS)
    x = escena(segundos + DESFASE_REAL)
    a = x[:n] + 0.01 * rng.normal(size=n)
    retraso = int(round(DESFASE_REAL * FS))
    b_sos = signal.butter(4, 3000, fs=FS, output="sos")
    b = 0.4 * signal.sosfilt(b_sos, x)
    b = np.concatenate((np.zeros(retraso), b))[:n]
    b = b + 0.02 * rng.normal(size=n)
    d = M.desfase_correlacion(a, b, FS)
    return {"fs": FS, "segundos": segundos,
            "desfase_real_s": DESFASE_REAL, "desfase_medido_s": d,
            "error_muestras": int(round((d - DESFASE_REAL) * FS)),
            "cuadros_25": d * 25}


def ejecutar(segundos: float = 4.0, conservar: bool = False) -> dict:
    a = parte_a(segundos)
    version = subprocess.run(["ffmpeg", "-version"], capture_output=True,
                             text=True).stdout.split("\n")[0]
    res = {"segundos": segundos, "ffmpeg": version, "fuente": FUENTE,
           "proxies": a, "sincro": parte_b()}
    if not conservar:
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--segundos", type=float, default=4.0)
    ap.add_argument("--conservar", action="store_true")
    arg = ap.parse_args()
    r = ejecutar(arg.segundos, arg.conservar)
    salida = REPO / "resultados" / "18_proxies_sincro.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
