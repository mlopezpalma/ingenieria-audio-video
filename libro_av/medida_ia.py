"""Medir la salida de una IA frente a una referencia humana
(capítulo «IA en la producción audiovisual»).

- WER y CER: distancia de Levenshtein entre palabras (o caracteres)
  de la referencia y de la hipótesis, (S + D + I) / N, como en la
  herramienta sclite del NIST (SCTK, github.com/usnistgov/SCTK).
- SI-SDR: relación señal a distorsión invariante a la escala
  (Le Roux et al., arXiv:1811.02508), para la separación de fuentes.
- mezclar: suma una señal y un ruido con una SNR dada.
"""
from __future__ import annotations

import re
import unicodedata

import numpy as np

_UNI = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis",
        "siete", "ocho", "nueve", "diez", "once", "doce", "trece",
        "catorce",
        "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve",
        "veinte", "veintiuno", "veintidós", "veintitrés",
        "veinticuatro", "veinticinco", "veintiséis", "veintisiete",
        "veintiocho", "veintinueve"]
_DEC = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta",
        7: "setenta", 8: "ochenta", 9: "noventa"}
_CEN = {1: "ciento", 2: "doscientos", 3: "trescientos",
        4: "cuatrocientos", 5: "quinientos", 6: "seiscientos",
        7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def num_a_palabras(n: int) -> str:
    """Entero de 0 a 999 999 en palabras (español)."""
    if n < 30:
        return _UNI[n]
    if n < 100:
        d, u = divmod(n, 10)
        return _DEC[d] + ("" if u == 0 else " y " + _UNI[u])
    if n < 1000:
        c, r = divmod(n, 100)
        if n == 100:
            return "cien"
        return _CEN[c] + ("" if r == 0 else " " + num_a_palabras(r))
    m, r = divmod(n, 1000)
    pre = "mil" if m == 1 else num_a_palabras(m) + " mil"
    return pre + ("" if r == 0 else " " + num_a_palabras(r))


def normalizar(texto: str, numeros: bool = True,
               tildes: bool = True) -> list[str]:
    """Minúsculas, sin puntuación; cifras en palabras si numeros."""
    t = texto.lower()
    if numeros:
        t = re.sub(r"(?<=\d)[.\s](?=\d{3}\b)", "", t)   # 1.500
        t = re.sub(r"\d+", lambda m: " " + num_a_palabras(
            int(m.group(0))) + " ", t)
    t = re.sub(r"[^\w\s]", " ", t)
    if not tildes:
        t = "".join(c for c in unicodedata.normalize("NFD", t)
                    if unicodedata.category(c) != "Mn")
    return t.split()


def alinear(ref: list, hip: list) -> dict:
    """Alineación de Levenshtein con pesos iguales.

    Devuelve S, D, I, N y la lista de operaciones
    (('=', r, h), ('S', r, h), ('D', r, None), ('I', None, h)).
    """
    n, m = len(ref), len(hip)
    d = np.zeros((n + 1, m + 1), dtype=int)
    d[:, 0] = np.arange(n + 1)
    d[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = 0 if ref[i - 1] == hip[j - 1] else 1
            d[i, j] = min(d[i - 1, j - 1] + c, d[i - 1, j] + 1,
                          d[i, j - 1] + 1)
    ops, i, j = [], n, m
    while i or j:
        if i and j and d[i, j] == d[i - 1, j - 1] + (
                ref[i - 1] != hip[j - 1]):
            ops.append(("=" if ref[i - 1] == hip[j - 1] else "S",
                        ref[i - 1], hip[j - 1]))
            i, j = i - 1, j - 1
        elif i and d[i, j] == d[i - 1, j] + 1:
            ops.append(("D", ref[i - 1], None))
            i -= 1
        else:
            ops.append(("I", None, hip[j - 1]))
            j -= 1
    ops.reverse()
    cuenta = {k: sum(o[0] == k for o in ops) for k in "SDI"}
    return {**cuenta, "N": n, "ops": ops}


def wer(ref: list, hip: list) -> float:
    """Tasa de error de palabras (S + D + I) / N. Puede pasar de 1."""
    a = alinear(ref, hip)
    return (a["S"] + a["D"] + a["I"]) / a["N"]


def cer(ref: str, hip: str) -> float:
    """Tasa de error de caracteres, sin contar los espacios."""
    r = list("".join(normalizar(ref)))
    h = list("".join(normalizar(hip)))
    a = alinear(r, h)
    return (a["S"] + a["D"] + a["I"]) / a["N"]


def si_sdr(ref: np.ndarray, est: np.ndarray) -> float:
    """SI-SDR en dB: proyecta la estimación sobre la referencia
    (sin media) y compara la parte proyectada con el resto."""
    ref = ref - ref.mean()
    est = est - est.mean()
    alfa = np.dot(est, ref) / np.dot(ref, ref)
    obj = alfa * ref
    return float(10 * np.log10(np.sum(obj ** 2)
                               / np.sum((est - obj) ** 2)))


def ruido_rosa(n: int, semilla: int = 26) -> np.ndarray:
    """Ruido rosa (densidad ∝ 1/f) por filtrado en frecuencia."""
    rng = np.random.default_rng(semilla)
    x = np.fft.rfft(rng.standard_normal(n))
    f = np.arange(len(x))
    f[0] = 1
    y = np.fft.irfft(x / np.sqrt(f), n)
    return y / np.sqrt(np.mean(y ** 2))


def mezclar(senal: np.ndarray, ruido: np.ndarray,
            snr_db: float) -> np.ndarray:
    """senal + ruido escalado para dar snr_db (potencias medias)."""
    ps = np.mean(senal ** 2)
    pr = np.mean(ruido[:len(senal)] ** 2)
    g = np.sqrt(ps / (pr * 10 ** (snr_db / 10)))
    return senal + g * ruido[:len(senal)]
