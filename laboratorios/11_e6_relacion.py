"""Ejercicio 11.6 — el laboratorio 11 con relaciones 2:1 y 10:1.

Repite la curva estática y la prueba de tiempos con las dos
relaciones y escribe resultados/11_e6_relacion.json.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "laboratorios"))
lab = import_module("11_compresor")

r = {}
for ratio in (2.0, 10.0):
    lab.AJUSTES["ratio"] = ratio
    d = lab.ejecutar()
    r[str(int(ratio))] = {
        "salida_0": {k: d[f"curva_{k}"][-1] for k in ("libro", "ffmpeg")},
        "salida_m10": {k: d[f"curva_{k}"][d["niveles"].index(-10)]
                       for k in ("libro", "ffmpeg")},
        "gr_final": {k: d[f"tiempos_{k}"]["gr_final"]
                     for k in ("libro", "ffmpeg")}}
(REPO / "resultados" / "11_e6_relacion.json").write_text(
    json.dumps(r, indent=1, ensure_ascii=False))
print(json.dumps(r, indent=1))
