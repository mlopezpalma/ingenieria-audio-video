"""Ejercicio 20.7 — el error de una LUT 3D depende de la curvatura.

Repite la medida del laboratorio 20 (LUT de 33 nodos, interpolación
tetraédrica, 20 000 colores aleatorios) con una corrección que solo
cambia la potencia del CDL, igual en los tres canales: 1,0, 0,9, 0,7 y
0,5. Escribe resultados/20_e7_potencia.json.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
lab = import_module("20_lut_cdl")
G = lab.G
x = np.random.default_rng(20).random((20_000, 3))
res = {}
for p in (1.0, 0.9, 0.7, 0.5):
    def f(v, p=p):
        return G.cdl(v, potencia=(p, p, p))
    y = G.aplicar_tetraedrica(x, G.generar_lut(f, 33))
    de = G.delta_e_pantalla(f(x), y)
    oscuros = x.max(axis=1) < 0.1
    res[f"{p:g}"] = {"de_medio": float(de.mean()), "de_max": float(de.max()),
                     "de_medio_oscuros": float(de[oscuros].mean())}
salida = lab.REPO / "resultados" / "20_e7_potencia.json"
salida.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
