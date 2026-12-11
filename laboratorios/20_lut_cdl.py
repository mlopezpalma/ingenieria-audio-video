"""Laboratorio 20 — una corrección primaria, su LUT 3D y su error.

1. Crea una carta de color sintética (inventada: 6 grises y 18
   parches de tres saturaciones, en R'G'B' BT.709) de 600 × 400.
2. Define una corrección primaria con el ASC CDL (pendiente,
   desplazamiento, potencia y saturación).
3. Muestrea la corrección en LUT 3D de 17, 33 y 65 nodos y mide, sobre
   20 000 colores aleatorios (semilla fija), el error de la
   interpolación trilineal y tetraédrica frente a la corrección exacta
   (ΔE*ab en una pantalla BT.1886 ideal y error en códigos de 10 bits).
4. Escribe la LUT de 33 nodos en .cube, la aplica a la carta con el
   filtro lut3d de FFmpeg (rgb48le) y compara con Python.
Escribe resultados/20_lut_cdl.json. Archivos en ~/.cache/libro022/lab20.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import etalonaje as G  # noqa: E402

CACHE = Path.home() / ".cache" / "libro022" / "lab20"
GRADO = {"pendiente": (1.10, 1.00, 0.90), "desplazamiento": (0.02, 0.0,
                                                                -0.01),
         "potencia": (0.90, 1.00, 1.10), "saturacion": 1.2}


def grado(x):
    return G.cdl(x, **GRADO)


def carta() -> np.ndarray:
    """Carta sintética 400 × 600 × 3 (R'G'B' de 0 a 1)."""
    grises = np.linspace(0.05, 0.95, 6)
    filas = [[(g, g, g) for g in grises]]
    for s in (0.25, 0.5, 0.75):
        fila = []
        for k in range(6):
            h = 2 * np.pi * k / 6
            fase = np.array([0, 2, 4]) * np.pi / 3
            rgb = 0.5 + s * 0.5 * np.cos(h - fase)
            fila.append(tuple(rgb))
        filas.append(fila)
    img = np.zeros((400, 600, 3))
    for i, fila in enumerate(filas):
        for j, c in enumerate(fila):
            img[100 * i:100 * (i + 1), 100 * j:100 * (j + 1)] = c
    return img


def errores_lut(n_puntos: int = 20_000) -> dict:
    x = np.random.default_rng(20).random((n_puntos, 3))
    exacta = grado(x)
    out = {}
    for n in (17, 33, 65):
        lut = G.generar_lut(grado, n)
        for nombre, f in (("trilineal", G.aplicar_trilineal),
                          ("tetraedrica", G.aplicar_tetraedrica)):
            y = f(x, lut)
            de = G.delta_e_pantalla(exacta, y)
            out[f"{n}_{nombre}"] = {
                "de_medio": float(de.mean()), "de_max": float(de.max()),
                "de_p99": float(np.percentile(de, 99)),
                "codigos_max": float(np.abs(exacta - y).max() * 1023)}
    return out


def ffmpeg_lut3d(img: np.ndarray, interp: str) -> np.ndarray:
    CACHE.mkdir(parents=True, exist_ok=True)
    lut = CACHE / "grado33.cube"
    G.escribir_cube(lut, G.generar_lut(grado, 33))
    ent, sal = CACHE / "carta.raw", CACHE / f"sal-{interp}.raw"
    (np.round(img * 65535).astype("<u2")).tofile(ent)
    h, w, _ = img.shape
    filtro = f"lut3d=file={lut}:interp={interp}"
    raw = ["-f", "rawvideo", "-pix_fmt", "rgb48le"]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *raw,
                        "-s", f"{w}x{h}", "-i", str(ent), "-vf", filtro,
                        *raw, str(sal)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return np.fromfile(sal, "<u2").reshape(h, w, 3) / 65535


def ejecutar() -> dict:
    img = carta()
    exacta = grado(img)
    lut33 = G.generar_lut(grado, 33)
    recorte = (exacta <= 0) | (exacta >= 1)
    res = {"grado": GRADO, "errores": errores_lut(),
           "recortes_carta": float(np.mean(recorte))}
    if shutil.which("ffmpeg"):
        res["ffmpeg"] = subprocess.run(["ffmpeg", "-version"],
                                       capture_output=True, text=True
                                       ).stdout.split("\n")[0]
        for interp, f in (("trilinear", G.aplicar_trilineal),
                          ("tetrahedral", G.aplicar_tetraedrica)):
            ff = ffmpeg_lut3d(img, interp)
            py = f(np.round(img * 65535) / 65535, lut33)
            res[f"ffmpeg_{interp}"] = {
                "vs_python_codigos_max":
                    float(np.abs(ff - py).max() * 1023),
                "vs_exacta_codigos_max": float(np.abs(ff - exacta).max()
                                               * 1023),
                "de_max": float(G.delta_e_pantalla(exacta, ff).max())}
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    r = ejecutar()
    salida = REPO / "resultados" / "20_lut_cdl.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
