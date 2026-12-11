"""Ejercicio 12.6 — el laboratorio 12 con los objetivos de AES TD1008.

Normaliza la locución a −18 LUFS (habla) y la música y el documental
a −16 LUFS (música), con pico verdadero ≤ −1 dBTP, y escribe
resultados/12_e6_objetivos.json.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "laboratorios"))
sys.path.insert(0, str(REPO))
lab = import_module("12_sonoridad")
from libro_av import sonoridad as S  # noqa: E402

P = lab.piezas()
r = {}
for nombre, obj in (("locucion", -18.0), ("musica", -16.0),
                    ("documental", -16.0)):
    y, inf = S.normalizar(P[nombre], obj, -1.0)
    m = lab.medir(y)
    r[nombre] = {"objetivo": obj, "ganancia_db": inf["ganancia_db"],
                 "limitado": bool(inf["limitado"]), "i": m["i"],
                 "tp": m["tp"], "lra": m["lra"],
                 "lra_original": lab.medir(P[nombre])["lra"]}
(REPO / "resultados" / "12_e6_objetivos.json").write_text(
    json.dumps(r, indent=1, ensure_ascii=False))
print(json.dumps(r, indent=1))
