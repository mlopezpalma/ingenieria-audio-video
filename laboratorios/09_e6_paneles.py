"""Ejercicio 9.6 — el laboratorio 9 con otra superficie de paneles.

Repite la medida virtual con el 0 %, el 20 % y el 70 % de las paredes
cubiertas de paneles absorbentes (el laboratorio usa el 40 %) y
escribe resultados/09_e6_paneles.json.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "laboratorios"))
lab = import_module("09_reverberacion")

r = {}
for p in (0.0, 0.2, 0.7):
    d = lab.ejecutar(paneles=p)
    r[str(p)] = {"sabine": d["sabine"],
                 "t30": {k: v["t30"] for k, v in d["barrido"].items()}}
(REPO / "resultados" / "09_e6_paneles.json").write_text(
    json.dumps(r, indent=1, ensure_ascii=False))
print(json.dumps(r, indent=1))
