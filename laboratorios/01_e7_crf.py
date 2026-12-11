"""Ejercicio 1.7 — el laboratorio 1 con otros CRF de libx264 (18 y 28) además del 23 del capítulo.

Escribe resultados/01_e7_crf.json con la tasa y la PSNR de la copia de distribución para cada CRF.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from importlib import import_module  # noqa: E402

lab = import_module("01_cadena_ffmpeg")
res = {}
for crf in (18, 23, 28):
    r = lab.ejecutar(crf=crf)
    res[str(crf)] = {"bit_rate": r["h264"]["video"]["bit_rate"],
                     "bytes": r["h264"]["bytes"], "psnr": r["psnr_h264"]}
salida = lab.REPO / "resultados" / "01_e7_crf.json"
salida.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
