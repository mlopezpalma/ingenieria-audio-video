"""Laboratorio 24 — un enlace OFDM como el de DVB-T, simulado con NumPy.

Modula portadoras 64-QAM en símbolos OFDM del modo 2k de DVB-T
(FFT de 2048 puntos, 1705 portadoras activas, guarda de 1/4) y los
pasa por dos canales:
  1. ruido blanco gaussiano con varias relaciones C/N, para medir la
     MER y la tasa de error de bit (BER) sin codificar, y compararlas
     con la teoría de la 64-QAM;
  2. un eco de −6 dB con un retardo dentro y fuera del intervalo de
     guarda, con C/N = 35 dB, para ver qué protege la guarda.
El receptor quita la guarda, hace la FFT e iguala con el canal
conocido (estimación perfecta): es el mejor caso posible. No hay
codificación de canal; la BER es la de entrada al decodificador.
Escribe resultados/24_ofdm.json. Tarda unos segundos; con semilla fija,
el JSON sale igual en cada ejecución.

Uso: python laboratorios/24_ofdm.py [--simbolos 120]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import erfc

REPO = Path(__file__).resolve().parents[1]
N_FFT, K_ACT, GUARDA = 2048, 1705, 1 / 4      # modo 2k de EN 300 744
TU = 224e-6                                    # s, canal de 8 MHz
T_MUESTRA = TU / N_FFT
NIV = np.array([-7, -5, -3, -1, 1, 3, 5, 7]) / np.sqrt(42)   # 64-QAM, Es = 1
GRAY = np.array([0, 1, 3, 2, 6, 7, 5, 4])      # índice de nivel → 3 bits Gray
BINS = (np.arange(K_ACT) - K_ACT // 2) % N_FFT  # portadoras alrededor de la frecuencia central


def modular(rng, n_simb):
    idx = rng.integers(0, 8, size=(n_simb, K_ACT, 2))
    return NIV[idx[..., 0]] + 1j * NIV[idx[..., 1]], idx


def demodular(z):
    """Decisión por el nivel más cercano en cada eje."""
    i = np.clip(np.round((z.real * np.sqrt(42) + 7) / 2), 0, 7).astype(int)
    q = np.clip(np.round((z.imag * np.sqrt(42) + 7) / 2), 0, 7).astype(int)
    return np.stack([i, q], axis=-1)


def errores_bit(a, b):
    x = GRAY[a] ^ GRAY[b]
    return int(sum(((x >> k) & 1).sum() for k in range(3)))


def simular(cn_db: float, eco=None, n_simb: int = 120,
            semilla: int = 24, guarda: float = GUARDA):
    """Devuelve (MER en dB, BER, puntos igualados, puntos ideales).

    eco = (amplitud, retardo en muestras) o None. C/N es la relación
    entre la potencia de la señal y la del ruido en el ancho ocupado.
    """
    rng = np.random.default_rng(semilla)
    ideal, idx = modular(rng, n_simb)
    X = np.zeros((n_simb, N_FFT), complex)
    X[:, BINS] = ideal                       # portadoras activas
    x = np.fft.ifft(X, axis=1, norm="ortho")   # símbolos OFDM
    ng = int(N_FFT * guarda)
    tx = np.concatenate([x[:, -ng:], x], axis=1).ravel()  # + guarda
    h = np.zeros(1 + (eco[1] if eco else 0), complex)
    h[0] = 1.0
    if eco:
        h[eco[1]] += eco[0]                  # trayecto directo + eco
    rx = np.convolve(tx, h)[: tx.size]
    s2 = 1 / 10 ** (cn_db / 10)    # ruido por portadora tras la FFT
    n = rx.size
    ruido = rng.standard_normal(n) + 1j * rng.standard_normal(n)
    rx = rx + np.sqrt(s2 / 2) * ruido
    simb = rx.reshape(n_simb, N_FFT + ng)[:, ng:]   # quita la guarda
    Y = np.fft.fft(simb, axis=1, norm="ortho")[:, BINS]
    H = np.fft.fft(h, N_FFT)[BINS]
    z = Y / H                         # igualación con canal conocido
    err = np.mean(np.abs(z - ideal) ** 2)
    mer = 10 * np.log10(np.mean(np.abs(ideal) ** 2) / err)
    ber = errores_bit(idx, demodular(z)) / (idx.size * 3)
    return float(mer), float(ber), z, ideal


def ber_teorica(cn_db: float) -> float:
    """BER de la 64-QAM con código Gray en ruido gaussiano (aproximación de vecinos más cercanos)."""
    m, es_n0 = 64, 10 ** (cn_db / 10)
    q = 0.5 * erfc(np.sqrt(3 * es_n0 / (m - 1)) / np.sqrt(2))
    return float(4 * (1 - 1 / np.sqrt(m)) * q / np.log2(m))


def ejecutar(n_simb: int = 120) -> dict:
    ng = int(N_FFT * GUARDA)
    barrido = []
    for cn in range(12, 32, 2):
        mer, ber, *_ = simular(cn, None, n_simb)
        barrido.append({"cn_db": cn, "mer_db": round(mer, 3), "ber": ber, "ber_teorica": ber_teorica(cn)})
    ecos = {}
    for nombre, retardo in (("sin_eco", 0), ("dentro", ng // 2), ("fuera", int(1.25 * ng))):
        mer, ber, *_ = simular(35.0, (0.5, retardo) if retardo else None, n_simb)
        ecos[nombre] = {"retardo_muestras": retardo, "retardo_us": retardo * T_MUESTRA * 1e6,
                        "mer_db": round(mer, 3), "ber": ber}
    return {"numpy": np.__version__, "n_fft": N_FFT, "portadoras": K_ACT, "guarda": GUARDA,
            "simbolos": n_simb, "bits_por_punto": n_simb * K_ACT * 6, "awgn": barrido,
            "eco_amplitud": 0.5, "eco_cn_db": 35.0, "ecos": ecos}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--simbolos", type=int, default=120)
    r = ejecutar(ap.parse_args().simbolos)
    salida = REPO / "resultados" / "24_ofdm.json"
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: r[k] for k in ("ecos",)}, ensure_ascii=False, indent=1))
    print(salida)
