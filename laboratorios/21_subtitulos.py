"""Laboratorio 21 — control de calidad de subtítulos, contraste y huecos
para la audiodescripción.

Tres medidas, todas con datos inventados y reproducibles:
  1. Valida laboratorios/datos/21_ejemplo.srt (un noticiario inventado
     con errores puestos a propósito) frente a los límites de lectura
     (15 caracteres por segundo, 37 caracteres por línea, 2 líneas,
     de 1 a 6 s en pantalla y 2 cuadros de separación a 25 cuadros/s).
     Lo convierte a WebVTT y a un TTML del perfil de texto de IMSC, y
     comprueba que el XML se lee.
  2. Calcula la razón de contraste WCAG de varias combinaciones de
     rótulo y la opacidad mínima de una caja negra para que el texto
     blanco cumpla 4,5:1 sobre el fondo más claro posible.
  3. Busca huecos de al menos 2 s en una pista de diálogo sintética
     (ráfagas de ruido con forma de habla, con pausas colocadas a mano)
     y estima cuántas palabras de audiodescripción caben en cada uno.
Escribe resultados/21_subtitulos.json. Los archivos convertidos van a
~/.cache/libro022/lab21/.

Uso: python laboratorios/21_subtitulos.py
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import accesibilidad as A  # noqa: E402

CACHE = Path.home() / ".cache" / "libro022" / "lab21"
FS = 16_000
PALABRAS_S = 2.5            # velocidad de locución de la audiodescripción (supuesto del laboratorio)
PAUSAS = [(6.0, 9.5), (14.0, 15.2), (21.0, 26.0), (31.0, 33.5)]   # s, colocadas en la pista sintética


def pista_dialogo(rng, segundos: float = 40.0) -> np.ndarray:
    n = int(segundos * FS)
    t = np.arange(n) / FS
    x = rng.standard_normal(n) * (0.2 + 0.8 * np.sin(2 * np.pi * 3.7 * t) ** 2) * 0.1
    for a, b in PAUSAS:
        x[int(a * FS):int(b * FS)] *= 0.002                   # ambiente muy bajo (≈ −64 dBFS)
    return x


def ejecutar() -> dict:
    subs = A.leer_srt((REPO / "laboratorios" / "datos" / "21_ejemplo.srt").read_text(encoding="utf-8"))
    fallos = [dict(f, valor=round(f["valor"], 3)) for f in A.validar(subs, hueco_min=2 / 25)]
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / "21_ejemplo.vtt").write_text(A.a_webvtt(subs), encoding="utf-8")
    ttml = A.a_imsc(subs)
    (CACHE / "21_ejemplo.ttml").write_text(ttml, encoding="utf-8")
    raiz = ET.fromstring(ttml.encode("utf-8"))
    parrafos = raiz.findall(".//{http://www.w3.org/ns/ttml}p")

    colores = {
        "blanco_sobre_gris_medio": ((255, 255, 255), (128, 128, 128)),
        "amarillo_sobre_blanco": ((255, 255, 0), (255, 255, 255)),
        "blanco_sobre_negro": ((255, 255, 255), (0, 0, 0)),
        "gris_claro_sobre_azul": ((200, 200, 200), (40, 70, 160)),
    }
    contraste = {k: round(A.contraste(a, b), 2) for k, (a, b) in colores.items()}
    opacidad = A.opacidad_minima((255, 255, 255), (0, 0, 0), (255, 255, 255))

    rng = np.random.default_rng(21)
    x = pista_dialogo(rng)
    hs = A.huecos(x, FS, umbral_db=-45.0, ventana_s=0.05, min_s=2.0)
    ad = [{"inicio": a, "fin": b, "duracion": round(b - a, 2),
           "palabras": A.palabras_que_caben(b - a, PALABRAS_S)} for a, b in hs]
    return {
        "numpy": np.__version__,
        "subtitulos": len(subs), "fallos": fallos, "fallos_por_regla": dict(Counter(f["regla"] for f in fallos)),
        "subtitulos_con_fallos": len({f["n"] for f in fallos}),
        "cps": [round(s.cps, 2) for s in subs], "cps_medio": round(float(np.mean([s.cps for s in subs])), 2),
        "imsc_parrafos": len(parrafos), "vtt_bytes": len(A.a_webvtt(subs).encode()),
        "contraste": contraste, "opacidad_caja": opacidad,
        "palabras_s": PALABRAS_S, "pausas_colocadas": PAUSAS, "huecos": ad,
    }


if __name__ == "__main__":
    r = ejecutar()
    salida = REPO / "resultados" / "21_subtitulos.json"
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: r[k] for k in ("fallos_por_regla", "cps", "contraste", "opacidad_caja", "huecos")},
                     ensure_ascii=False, indent=1))
    print(salida)
