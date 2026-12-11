"""Ejercicio 17.7 — el mismo CRF con tres presets de libx264.

Codifica la referencia del laboratorio 17 con CRF 28 y los presets
ultrafast, medium y veryslow, y mide tasa, PSNR y SSIM. Escribe
resultados/17_e7_preset.json. El tiempo de codificación depende del
ordenador: se imprime, pero no se guarda.
"""
import json
import shutil
import sys
import time
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

lab = import_module("17_tasa_calidad")
lab.CACHE.mkdir(parents=True, exist_ok=True)
ref = lab.CACHE / "ref.mkv"
lab.ffmpeg("-f", "lavfi", "-i", lab.FUENTE, "-t", "3",
           "-c:v", "ffv1", str(ref))
res = {}
for preset in ("ultrafast", "medium", "veryslow"):
    t0 = time.perf_counter()
    res[preset] = lab.codificar(ref, f"x264-{preset}", [
        "-c:v", "libx264", "-preset", preset, "-crf", "28"], False)
    print(preset, f"{time.perf_counter() - t0:.1f} s")
shutil.rmtree(lab.CACHE)
salida = lab.REPO / "resultados" / "17_e7_preset.json"
salida.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
