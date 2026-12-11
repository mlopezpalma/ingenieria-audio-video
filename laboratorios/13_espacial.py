"""Laboratorio 13 — panoramización y ambisonics: ¿dónde se oye la
fuente y cuán nítida es?

Para una fuente que da la vuelta completa en el plano horizontal,
calcula las ganancias de cada altavoz con seis métodos y, con ellas,
los vectores de velocidad (rV) y de energía (rE) de Gerzon:
  1. VBAP en la capa media de 0+5+0 (UIT-R BS.2051-3, sistema B);
  2. VBAP en la capa media de 4+7+0 (sistema J);
  3. VBAP en un anillo regular de 8 altavoces;
  4. ambisonics de orden 1, decodificación básica, en el anillo;
  5. ambisonics de orden 1 con pesos max-rE;
  6. ambisonics de orden 3 con pesos max-rE.
La dirección de rE predice la localización por encima de unos 700 Hz
y su módulo, la nitidez (1 = una fuente puntual). Escribe
resultados/13_espacial.json. Todo es cálculo: no hay azar.
Con --wav escribe además, en ~/.cache/libro022/lab13/, un ruido que
da la vuelta a la cabeza solo con diferencia interaural de tiempo
(cabeza esférica), para oírlo con auriculares.

Uso: python laboratorios/13_espacial.py [--wav]
"""
from __future__ import annotations

import argparse
import json
import sys
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from libro_av import inmersivo as I  # noqa: E402

ANILLO = I.plano(I.anillo(8))
METODOS = {
    "vbap_050": (I.plano(I.DISPOSICIONES["0+5+0"]), "vbap", 0, False),
    "vbap_470": (I.plano(I.DISPOSICIONES["4+7+0"]), "vbap", 0, False),
    "vbap_8": (ANILLO, "vbap", 0, False),
    "foa_basico_8": (ANILLO, "ambi", 1, False),
    "foa_maxre_8": (ANILLO, "ambi", 1, True),
    "hoa3_maxre_8": (ANILLO, "ambi", 3, True),
}


def barrido(alt, metodo, orden, max_re, paso=1):
    filas = []
    for az in range(0, 360, paso):
        if metodo == "vbap":
            g = I.vbap_2d(az, alt)
        else:
            g = I.ambi_2d(az, alt, orden, max_re)
        rv, drv, re, dre = I.vectores(g, alt)
        filas.append({"az": az, "rv": rv, "rv_dir": drv, "re": re,
                      "re_dir": dre,
                      "error_re": I.error_angular(dre, az),
                      "negativas": int((g < -1e-9).sum())})
    return filas


def resumen(filas) -> dict:
    re = np.array([f["re"] for f in filas])
    err = np.array([f["error_re"] for f in filas])
    az = np.array([f["az"] for f in filas])
    delante = (az <= 30) | (az >= 330)
    detras = (az >= 150) & (az <= 210)
    return {"error_medio": float(err.mean()),
            "error_max": float(err.max()),
            "re_medio": float(re.mean()), "re_min": float(re.min()),
            "re_delante": float(re[delante].mean()),
            "re_detras": float(re[detras].mean()),
            "anchura_detras": float(np.degrees(np.arccos(
                re[detras].mean()))),
            "con_negativas": int(sum(f["negativas"] > 0
                                     for f in filas))}


def itd() -> dict:
    return {str(a): I.itd_woodworth(a) for a in (0, 30, 60, 90, 150)}


def escribir_wav(ruta: Path, segundos: float = 8.0,
                 fs: int = 48_000) -> None:
    """Ruido rosa aproximado que gira con ITD (sin ILD ni HRTF)."""
    rng = np.random.default_rng(13)
    n = int(segundos * fs)
    x = np.cumsum(rng.normal(0, 1, n)) * 0.002
    x -= np.convolve(x, np.ones(480) / 480, "same")   # quita deriva
    x /= np.max(np.abs(x)) * 4
    t = np.arange(n) / fs
    az = 360 * t / segundos
    retardo = np.array([I.itd_woodworth(a) for a in az[::480]])
    retardo = np.repeat(retardo, 480)[:n] * np.sign(np.sin(
        np.radians(az)))
    i = np.arange(n)
    izq = np.interp(i - np.clip(-retardo, 0, None) * fs, i, x)
    der = np.interp(i - np.clip(retardo, 0, None) * fs, i, x)
    est = np.stack([izq, der], 1)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(fs)
        w.writeframes((est * 32767).astype("<i2").tobytes())


def ejecutar() -> dict:
    res = {"numpy": np.__version__, "metodos": {}, "itd_s": itd()}
    for k, (alt, m, o, mr) in METODOS.items():
        filas = barrido(alt, m, o, mr)
        res["metodos"][k] = {"altavoces": len(alt), **resumen(filas)}
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", action="store_true")
    a = ap.parse_args()
    r = ejecutar()
    (REPO / "resultados" / "13_espacial.json").write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
    if a.wav:
        w = Path.home() / ".cache" / "libro022" / "lab13" / "itd.wav"
        escribir_wav(w)
        print(w)
