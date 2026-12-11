"""Ejercicios paramétricos: misma idea, otros números para cada estudiante.

Cada módulo ejercicios/capNN.py define, por ejercicio paramétrico, tres cosas:
  - LIBRO[id]: los datos de la versión impresa (las soluciones del libro salen de ellos, en calculos/capNN.py);
  - datos(id, rng): datos nuevos, dentro de rangos realistas;
  - enunciado(id, d) y resolver(id, d): el texto del enunciado y la solución, ya formateados.
La semilla sale del identificador del estudiante y del ejercicio: el mismo estudiante obtiene siempre los
mismos datos y dos estudiantes, casi siempre distintos. Ni el enunciado ni la solución los escribe una IA.
"""
from __future__ import annotations

import hashlib

import numpy as np


def rng_de(alumno: str, ejercicio: str) -> np.random.Generator:
    h = hashlib.sha256(f"{alumno}|{ejercicio}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "big"))


def elegir(rng: np.random.Generator, opciones):
    return opciones[int(rng.integers(len(opciones)))]
