"""Ejercicio 19.6 — la sustracción espectral con otros ajustes.

Repite la última etapa de la parte A del laboratorio 19 con varios
valores del factor de sustracción alfa y del suelo, y con un tramo de
ruido de referencia de 0,1 s en lugar de 1 s. Mide la relación señal a
error frente a la voz limpia. Escribe resultados/19_e6_sustraccion.json.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
lab = import_module("19_restauracion_mezcla")
P, FS = lab.P, lab.FS
limpia = lab.voz()
sucia, _ = lab.degradar(limpia)
e1 = P.quitar_zumbido(sucia, 50, 6, 30)
e2 = P.reparar_clics(e1, P.detectar_clics(e1))
res = {"sin_sustraccion": P.snr_db(limpia, e2)}
for alfa in (1.0, 2.0, 4.0):
    for suelo in (0.05, 0.2):
        y = P.sustraccion_espectral(e2, e2[:FS], alfa=alfa, suelo=suelo)
        res[f"a{alfa:g}_s{suelo:g}"] = P.snr_db(limpia, y)
y = P.sustraccion_espectral(e2, e2[:FS // 10], alfa=2.0, suelo=0.05)
res["a2_s0.05_ref0.1s"] = P.snr_db(limpia, y)
salida = lab.REPO / "resultados" / "19_e6_sustraccion.json"
salida.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
