"""Laboratorio 14 — código de tiempo LTC: generarlo, estropearlo y
leerlo.

Genera palabras LTC (SMPTE ST 12-1) a 25 cuadros/s como audio de
48 kHz, con un tiempo de subida de 40 us, y las lee con el
decodificador de libro_av.codigo_tiempo en tres barridos:
  1. ruido blanco gaussiano, de 20 dB a -6 dB de relación señal a
     ruido (semilla fija);
  2. velocidad de reproducción, de 0,5 a 2 veces la nominal, como
     al avanzar o rebobinar una cinta o una línea de tiempo;
  3. un código de 29,97 cuadros/s con cuadro perdido que cruza el
     cambio de minuto.
Cuenta las palabras leídas bien y las falsas (leídas, pero con un
valor que no se envió). Escribe resultados/14_ltc.json.
Con --wav escribe además ~/.cache/libro022/lab14/ltc25.wav (10 s)
para reproducirlo por una interfaz de audio, y con --leer RUTA lee
un WAV grabado.

Uso: python laboratorios/14_ltc.py [--wav] [--leer grabacion.wav]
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

from libro_av import codigo_tiempo as C  # noqa: E402

FS = 48_000
INICIO = C.a_cuadros(10, 0, 0, 0)      # 10:00:00:00
SNR_DB = (20, 10, 6, 3, 0, -3, -6)
VELOCIDADES = (0.5, 0.9, 1.0, 1.1, 2.0)
SUAVIZADO = 6        # muestras: medio bit a 25 cuadros/s son 12


def senal(n_palabras: int, fps: float = 25.0, base: int = 25,
          drop: bool = False, inicio: int = INICIO) -> np.ndarray:
    """Una palabra de más a cada lado: el decodificador necesita
    el sincronismo anterior para alinear la primera."""
    x = C.generar_ltc(inicio - 1, n_palabras + 2, fps, FS, base, drop)
    return C.subida(x, FS)


def puntuar(leidas, esperadas, relleno=()) -> dict:
    """Palabras leídas bien y falsas (un valor que no se envió; las
    dos palabras de relleno de los extremos no cuentan)."""
    esp = set(esperadas)
    val = [(d["h"], d["m"], d["s"], d["f"]) for d in leidas]
    bien = len(esp & set(val))
    falsas = sum(1 for v in val if v not in esp and v not in relleno)
    return {"bien": bien, "de": len(esp), "falsas": falsas,
            "fraccion": bien / len(esp)}


def esperadas(n: int, base: int = 25, drop: bool = False,
              inicio: int = INICIO):
    return [C.de_cuadros(k, base, drop) for k in range(inicio,
                                                       inicio + n)]


def relleno(n: int, base: int = 25, drop: bool = False,
            inicio: int = INICIO):
    return {C.de_cuadros(inicio - 1, base, drop),
            C.de_cuadros(inicio + n, base, drop)}


def barrido_ruido(n: int = 100, semilla: int = 12,
                  suavizado: int = 0) -> dict:
    """Mismo ruido (misma semilla) con y sin filtro paso bajo."""
    rng = np.random.default_rng(semilla)
    x = senal(n)
    p_senal = float(np.mean(x ** 2))
    res = {}
    for snr in SNR_DB:
        sigma = np.sqrt(p_senal / 10 ** (snr / 10))
        y = x + rng.normal(0, sigma, len(x))
        res[str(snr)] = puntuar(C.decodificar(y, suavizado),
                                esperadas(n), relleno(n))
    return res


def barrido_velocidad(n: int = 100) -> dict:
    res = {}
    for v in VELOCIDADES:
        x = senal(n, fps=25.0 * v)
        res[str(v)] = puntuar(C.decodificar(x), esperadas(n),
                              relleno(n))
    return res


def cuadro_perdido() -> dict:
    """29,97 cuadros/s con drop frame, de 00:00:59:20 a 00:01:00:10."""
    ini = C.a_cuadros(0, 0, 59, 20, 30, True)
    n = 20
    x = senal(n, fps=30 / 1.001, base=30, drop=True, inicio=ini)
    leidas = C.decodificar(x)
    tc = [C.texto(d["h"], d["m"], d["s"], d["f"], d["drop"])
          for d in leidas]
    p = puntuar(leidas, esperadas(n, 30, True, ini),
                relleno(n, 30, True, ini))
    return {"leidas": tc, **p}


def escribir_wav(ruta: Path, segundos: float = 10.0) -> None:
    x = C.generar_ltc(INICIO, int(25 * segundos), 25.0, FS)
    x = C.subida(x, FS) * 10 ** (-10 / 20)            # −10 dBFS
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def leer_wav(ruta: Path) -> list[str]:
    with wave.open(str(ruta), "rb") as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), "<i2")[::ch].astype(float)
    return [C.texto(d["h"], d["m"], d["s"], d["f"], d["drop"])
            for d in C.decodificar(a - np.mean(a))]


def ejecutar(n: int = 100) -> dict:
    return {"numpy": np.__version__, "fs": FS, "palabras": n,
            "t_subida_s": 40e-6, "ruido": barrido_ruido(n),
            "suavizado_muestras": SUAVIZADO,
            "ruido_filtrado": barrido_ruido(n, suavizado=SUAVIZADO),
            "velocidad": barrido_velocidad(n),
            "suavizados": {str(k): barrido_ruido(n, suavizado=k)
                           for k in (3, 12, 24)},
            "drop_frame": cuadro_perdido()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", action="store_true")
    ap.add_argument("--leer")
    a = ap.parse_args()
    if a.leer:
        print("\n".join(leer_wav(Path(a.leer))))
        raise SystemExit
    r = ejecutar()
    (REPO / "resultados" / "14_ltc.json").write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
    if a.wav:
        w = Path.home() / ".cache" / "libro022" / "lab14" / "ltc25.wav"
        escribir_wav(w)
        print(w, leer_wav(w)[:3])
