"""Laboratorio 4 — convertir entre espacios de color y ver el error en
un vectorscopio.

Unas barras de color al 75 % se codifican en Y'CbCr de definición
estándar (UIT-R BT.601) y llegan a una cadena de alta definición
(BT.709) de dos maneras:
  - bien convertidas: matriz, primarios y rango de BT.601 a BT.709;
  - mal etiquetadas: los mismos códigos, leídos como si fueran BT.709
    (lo que hace un escalador que solo cambia la resolución).
Para cada barra se mide su posición en el vectorscopio (ángulo y
módulo de Cb, Cr) y el error de color ΔE*ab frente al color correcto.

FFmpeg (si está) comprueba la biblioteca: codifica las mismas barras
con sus matrices BT.601 y BT.709 y convierte de una a otra con el
filtro colorspace; se comparan sus códigos con los de libro_av.color.
Escribe resultados/04_color.json (o 04_color_<origen>.json).

Uso: python laboratorios/04_color.py [--origen bt601|bt2020]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import color as C  # noqa: E402

ORIGEN = {"bt601": ("bt601", "bt601_625"),
          "bt2020": ("bt2020", "bt2020")}
ANCHO, ALTO = 100, 16          # píxeles por barra; 7 barras


def vector(ycc):
    """Ángulo (grados) y módulo de (Cb, Cr) en el vectorscopio."""
    cb, cr = ycc[..., 1], ycc[..., 2]
    return np.degrees(np.arctan2(cr, cb)) % 360, np.hypot(cb, cr)


def oetf_con_signo(lin):
    """OETF de BT.709 extendida a valores negativos (colores fuera de
    la gama de destino), como hace FFmpeg: no se recorta."""
    return np.sign(lin) * C.oetf_709(np.abs(lin))


def lab_de(rgb_no_lineal, espacio):
    """R'G'B' (0..1) → L*a*b* con la OETF inversa de BT.709."""
    lin = np.sign(rgb_no_lineal) * C.oetf_709_inv(np.abs(rgb_no_lineal))
    return C.rgb_lineal_a_lab(lin, espacio)


def comparar(origen="bt601"):
    mat, prim = ORIGEN[origen]
    filas = {}
    for nombre, rgb in C.barras(0.75).items():
        rgb = np.array(rgb, float)
        cod = C.a_codigos(C.rgb_a_ycbcr(rgb, C.KRKB[mat]), 10)
        # bien: decodificar con su matriz, pasar a lineal, cambiar de
        # primarios y volver a codificar en BT.709
        rgb_o = C.ycbcr_a_rgb(C.de_codigos(cod), C.KRKB[mat])
        lin = C.oetf_709_inv(rgb_o)
        lin709 = C.matriz_entre(prim, "bt709") @ lin
        bien = C.rgb_a_ycbcr(oetf_con_signo(lin709))
        # mal: los mismos códigos leídos como BT.709
        mal = C.de_codigos(cod)
        ref = bien
        a_b, m_b = vector(bien)
        a_m, m_m = vector(mal)
        if nombre == "blanco":          # sin color: el ángulo no existe
            a_b = a_m = None
        rgb_mal = C.ycbcr_a_rgb(mal)
        filas[nombre] = {
            "codigos_origen": cod.tolist(),
            "codigos_709_bien": C.a_codigos(bien, 10).tolist(),
            "angulo_bien": None if a_b is None else float(a_b),
            "modulo_bien": float(m_b),
            "angulo_mal": None if a_m is None else float(a_m),
            "modulo_mal": float(m_m),
            "de_mal": float(C.delta_e76(lab_de(rgb_mal, "bt709"),
                                        lab_de(C.ycbcr_a_rgb(ref),
                                               "bt709"))),
        }
    return filas


def barras_rgb24():
    fila = np.concatenate([np.tile(np.round(np.array(v) * 255),
                                   (ANCHO, 1))
                           for v in C.barras(0.75).values()])
    return np.tile(fila, (ALTO, 1, 1)).astype(np.uint8)


def ffmpeg_codigos(filtro: str) -> np.ndarray:
    """Códigos Y'CbCr 4:4:4 de 10 bits medios por barra tras FFmpeg."""
    img = barras_rgb24()
    orden = ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt",
             "rgb24", "-s", f"{7 * ANCHO}x{ALTO}", "-i", "-",
             "-vf", filtro, "-f", "rawvideo", "-pix_fmt", "yuv444p10le",
             "-"]
    r = subprocess.run(orden, input=img.tobytes(), capture_output=True,
                       check=True)
    p = np.frombuffer(r.stdout, np.uint16).reshape(3, ALTO, 7 * ANCHO)
    p = p[:, ALTO // 2, :].reshape(3, 7, ANCHO)[:, :, 10:-10]
    return p.mean(axis=2).T


def con_ffmpeg():
    if shutil.which("ffmpeg") is None:
        return None
    ver = subprocess.run(["ffmpeg", "-version"], capture_output=True,
                         text=True).stdout.split("\n")[0]
    rgb = barras_rgb24()[0, ANCHO // 2::ANCHO] / 255
    out = {"ffmpeg": ver}
    for mat, nombre in (("bt601", "bt601"), ("bt709", "bt709")):
        f = (f"scale=out_color_matrix={nombre}:out_range=tv,"
             "format=yuv444p10le")
        med = ffmpeg_codigos(f)
        teo = C.a_codigos(C.rgb_a_ycbcr(rgb, C.KRKB[mat]), 10)
        out[f"max_dif_{mat}"] = float(np.abs(med - teo).max())
    f = ("scale=out_color_matrix=bt601:out_range=tv,format=yuv444p10le,"
         "colorspace=all=bt709:iall=bt601-6-625:format=yuv444p10")
    med = ffmpeg_codigos(f)
    py = np.array([v["codigos_709_bien"] for v in comparar().values()])
    out["max_dif_conversion"] = float(np.abs(med - py).max())
    out["codigos_conversion"] = med.round(1).tolist()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--origen", default="bt601", choices=sorted(ORIGEN))
    a = ap.parse_args(argv)
    res = {"numpy": np.__version__, "origen": a.origen,
           "barras": comparar(a.origen)}
    if a.origen == "bt601":
        res["ffmpeg"] = con_ffmpeg()
        nombre = "04_color.json"
    else:
        nombre = f"04_color_{a.origen}.json"
    (REPO / "resultados" / nombre).write_text(json.dumps(res, indent=1))
    for k, v in res["barras"].items():
        print(f"{k:9s} ángulo {v['angulo_bien'] or 0:6.1f} → "
              f"{v['angulo_mal'] or 0:6.1f}°  ΔE {v['de_mal']:5.1f}")
    if res.get("ffmpeg"):
        print({k: v for k, v in res["ffmpeg"].items()
               if k.startswith("max")})


if __name__ == "__main__":
    main()
