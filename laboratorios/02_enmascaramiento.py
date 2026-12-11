"""Laboratorio 2 — enmascaramiento con tonos generados en Python.

Un tono de 1 kHz a 60 dB SPL enmascara sondas de otras frecuencias.
El umbral de cada sonda se busca con una escalera adaptativa de
elección forzada entre dos intervalos (2AFC): dos aciertos seguidos
bajan el nivel; un fallo lo sube (regla 2-abajo 1-arriba, que
converge al 70,7 % de aciertos; Levitt, 1971).

Dos modos:
  virtual (por defecto): un oyente simulado, con semilla fija, cuyo
    umbral verdadero es el del modelo de libro_av.psicoacustica más un
    error de oyente; escribe resultados/02_enmascaramiento.json.
  --wav: escribe en ~/.cache/libro022/lab02/ los estímulos para que
    los escuches con auriculares (escalera manual, ver el capítulo).

Uso: python laboratorios/02_enmascaramiento.py [--wav] [--nivel 80]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import psicoacustica as A  # noqa: E402

F_MASC, L_MASC = 1000.0, 60.0           # Hz, dB SPL
SONDAS = [500, 700, 850, 920, 1080, 1200, 1400, 1700, 2000, 3000]
CACHE = Path.home() / ".cache" / "libro022" / "lab02"


def p_acierto(nivel, umbral, pendiente=1.0):
    """Función psicométrica 2AFC: 50 % de azar más una logística."""
    return 0.5 + 0.5 / (1 + np.exp(-(nivel - umbral) / pendiente))


def escalera(umbral, rng, inicio=None, inversiones=12):
    """Escalera 2-abajo 1-arriba: pasos de 4 dB hasta la cuarta
    inversión y de 2 dB después. Umbral: media de las 8 últimas."""
    nivel = inicio if inicio is not None else umbral + 15
    seguidos, sentido, inv, pista = 0, 0, [], []
    while len(inv) < inversiones:
        paso = 4.0 if len(inv) < 4 else 2.0
        ok = rng.random() < p_acierto(nivel, umbral)
        pista.append((nivel, bool(ok)))
        if ok:
            seguidos += 1
            if seguidos < 2:
                continue
            seguidos, nuevo = 0, -1
        else:
            seguidos, nuevo = 0, +1
        if sentido and nuevo != sentido:
            inv.append(nivel)
        sentido = nuevo
        nivel += nuevo * paso
    return float(np.mean(inv[-8:])), pista


def virtual(semilla=2026, l_masc=L_MASC):
    rng = np.random.default_rng(semilla)
    filas = []
    for f in SONDAS:
        modelo = float(A.umbral_enmascarado(f, F_MASC, l_masc))
        verdadero = modelo + rng.normal(0, 2.0)   # oyente concreto
        medido, pista = escalera(verdadero, rng)
        filas.append({"f_hz": f, "bark": float(A.bark(f)),
                      "modelo_db": modelo, "verdadero_db": verdadero,
                      "medido_db": medido, "ensayos": len(pista)})
    _, pista = escalera(filas[5]["verdadero_db"],
                        np.random.default_rng(semilla + 1))
    return {"numpy": np.__version__, "semilla": semilla,
            "masc_hz": F_MASC, "masc_db": l_masc, "sondas": filas,
            "pista_1200": pista}


def escribir_wav(niveles_db=range(20, 62, 3), fs=48_000):
    """Pares de estímulos: enmascarador solo y enmascarador + sonda.
    0 dBFS ≙ 90 dB SPL es un SUPUESTO: calibra con un sonómetro."""
    from scipy.io import wavfile
    CACHE.mkdir(parents=True, exist_ok=True)
    ref = 90.0
    m = A.tono(F_MASC, 0.5, fs, 10 ** ((L_MASC - ref) / 20))
    silencio = np.zeros(int(0.3 * fs))
    for f in SONDAS:
        for nd in niveles_db:
            s = A.tono(f, 0.5, fs, 10 ** ((nd - ref) / 20))
            x = np.concatenate([m, silencio, m + s])
            nombre = CACHE / f"sonda_{f}Hz_{nd}dB.wav"
            wavfile.write(nombre, fs, (x * 32767).astype(np.int16))
    return CACHE


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", action="store_true")
    ap.add_argument("--nivel", type=float, default=L_MASC)
    a = ap.parse_args(argv)
    if a.wav:
        print("estímulos en", escribir_wav())
        return
    r = virtual(l_masc=a.nivel)
    nombre = ("02_enmascaramiento.json" if a.nivel == L_MASC
              else f"02_enmascaramiento_{a.nivel:.0f}dB.json")
    salida = REPO / "resultados" / nombre
    salida.write_text(json.dumps(r, indent=1))
    for s in r["sondas"]:
        print(f"{s['f_hz']:5d} Hz  modelo {s['modelo_db']:5.1f}  "
              f"medido {s['medido_db']:5.1f} dB SPL")


if __name__ == "__main__":
    main()
