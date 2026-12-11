"""Laboratorio 25 — empaquetar una pieza en varias calidades (HLS).

Genera una pieza de prueba 1080p25 (carta en movimiento con un poco
de ruido y un tono), la codifica con FFmpeg en una escalera de cuatro
calidades H.264 tomadas de la escalera de Apple (HLS Authoring Spec)
y la empaqueta en HLS con segmentos fMP4 (compatibles con CMAF) de
2 s, IDR cada 2 s y lista maestra. Mide:
  - la duración real de cada segmento (de las listas .m3u8);
  - la tasa media y la de pico por segmento de cada calidad;
  - la PSNR y la SSIM de cada calidad, reescalada a 1080, frente a
    la fuente.
Escribe resultados/25_escalera_hls.json. Los archivos van a
~/.cache/libro022/lab25/ (con --conservar se quedan, para servirlos
con laboratorios/25_reproductor/index.html).

Uso: python laboratorios/25_escalera_hls.py [--segundos 24]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CACHE = Path.home() / ".cache" / "libro022" / "lab25"
FPS, SEG = 25, 2
FUENTE = (f"testsrc2=size=1920x1080:rate={FPS},"
          "noise=alls=3:allf=t,format=yuv420p")
TONO = "sine=frequency=1000:sample_rate=48000"
# (ancho, alto, kb/s): cuatro peldaños de la escalera de Apple
ESCALERA = [(640, 360, 730), (960, 540, 2000),
            (1280, 720, 3000), (1920, 1080, 6000)]


def ffmpeg(*args: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *args],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stderr


def empaquetar(segundos: float) -> None:
    """Una sola orden: codifica las cuatro calidades y escribe HLS."""
    n = len(ESCALERA)
    split = f"[0:v]split={n}" + "".join(f"[s{k}]" for k in range(n))
    filtros = ";".join([split] + [
        f"[s{k}]scale={w}:{h}:flags=bicubic[v{k}]"
        for k, (w, h, _) in enumerate(ESCALERA)])
    args = ["-f", "lavfi", "-i", FUENTE, "-f", "lavfi", "-i", TONO,
            "-t", str(segundos), "-filter_complex", filtros]
    for k, (w, h, kbs) in enumerate(ESCALERA):
        args += ["-map", f"[v{k}]", "-map", "1:a",
                 f"-c:v:{k}", "libx264", f"-b:v:{k}", f"{kbs}k",
                 f"-maxrate:v:{k}", f"{int(kbs * 1.1)}k",
                 f"-bufsize:v:{k}", f"{2 * kbs}k"]
    args += ["-preset", "veryfast", "-threads", "1",
             "-g", str(SEG * FPS), "-keyint_min", str(SEG * FPS),
             "-sc_threshold", "0", "-c:a", "aac", "-b:a", "96k",
             "-ac", "2", "-f", "hls", "-hls_time", str(SEG),
             "-hls_playlist_type", "vod",
             "-hls_segment_type", "fmp4",
             "-hls_segment_filename", str(CACHE / "c%v_%03d.m4s"),
             "-master_pl_name", "maestra.m3u8",
             "-var_stream_map",
             " ".join(f"v:{k},a:{k}" for k in range(n)),
             str(CACHE / "c%v.m3u8")]
    ffmpeg(*args)


def leer_lista(k: int) -> list[tuple[float, int]]:
    """(duración en s, bytes) de cada segmento de la calidad k."""
    txt = (CACHE / f"c{k}.m3u8").read_text()
    durs = [float(x) for x in re.findall(r"#EXTINF:([\d.]+),", txt)]
    segs = re.findall(r"^(c\d+_\d+\.m4s)$", txt, re.M)
    return [(d, (CACHE / s).stat().st_size) for d, s in zip(durs, segs)]


def calidad(k: int, segundos: float) -> dict:
    """PSNR y SSIM de la calidad k reescalada a 1080 frente a la
    fuente (regenerada: testsrc2 y noise son deterministas)."""
    filtro = ("[0:v]setpts=PTS-STARTPTS,scale=1920:1080:"
              "flags=bicubic,format=yuv420p,split[a1][a2];"
              "[1:v]setpts=PTS-STARTPTS,split[b1][b2];"
              "[a1][b1]psnr;[a2][b2]ssim")
    err = ffmpeg("-i", str(CACHE / f"c{k}.m3u8"), "-f", "lavfi",
                 "-i", FUENTE, "-t", str(segundos),
                 "-lavfi", filtro, "-f", "null", "-")
    p = re.search(r"PSNR y:([\d.]+) .*?average:([\d.]+)", err)
    s = re.search(r"SSIM Y:([\d.]+) .*?All:([\d.]+)", err)
    return {"psnr_y": float(p.group(1)), "psnr": float(p.group(2)),
            "ssim_y": float(s.group(1)), "ssim": float(s.group(2))}


def ejecutar(segundos: float = 24.0, conservar: bool = False) -> dict:
    if CACHE.exists():
        shutil.rmtree(CACHE)
    CACHE.mkdir(parents=True)
    empaquetar(segundos)
    maestra = (CACHE / "maestra.m3u8").read_text()
    anchos = [int(x) for x in re.findall(r"BANDWIDTH=(\d+)", maestra)]
    calidades = []
    for k, (w, h, kbs) in enumerate(ESCALERA):
        segs = leer_lista(k)
        tasas = [8 * b / d for d, b in segs]
        tot = sum(d for d, _ in segs)
        calidades.append({
            "ancho": w, "alto": h, "objetivo_bps": kbs * 1000,
            "bandwidth_maestra": anchos[k],
            "duraciones_s": [d for d, _ in segs],
            "bytes_segmentos": [b for _, b in segs],
            "tasa_media_bps": 8 * sum(b for _, b in segs) / tot,
            "tasa_pico_bps": max(tasas),
            **calidad(k, segundos)})
    version = subprocess.run(["ffmpeg", "-version"],
                             capture_output=True,
                             text=True).stdout.split("\n")[0]
    res = {"segundos": segundos, "ffmpeg": version, "fuente": FUENTE,
           "segmento_s": SEG, "fps": FPS, "calidades": calidades}
    if not conservar:
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--segundos", type=float, default=24.0)
    ap.add_argument("--conservar", action="store_true")
    a = ap.parse_args()
    r = ejecutar(a.segundos, a.conservar)
    salida = REPO / "resultados" / "25_escalera_hls.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in r.items()
                      if k != "calidades"}, ensure_ascii=False))
    for c in r["calidades"]:
        print(c["alto"], round(c["tasa_media_bps"]), c["psnr_y"],
              c["ssim_y"])
