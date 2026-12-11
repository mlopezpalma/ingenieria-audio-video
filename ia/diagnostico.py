"""Corrige el diagnóstico inicial de una parte y propone itinerario. La clave es fija: la IA no corrige,
solo explica el resultado que da este programa.

Uso: python ia/diagnostico.py diagnostico/parte1.json b,c,b,a,d,b,b,b,c,b
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def corregir(banco: dict, respuestas: list[str]) -> dict:
    preg = banco["preguntas"]
    if len(respuestas) != len(preg):
        raise ValueError(f"hacen falta {len(preg)} respuestas y hay {len(respuestas)}")
    fallos = [p for p, r in zip(preg, respuestas) if r.strip().lower() != p["clave"]]
    aciertos = len(preg) - len(fallos)
    itinerario = next(k for k, (a, b) in banco["umbrales"].items() if a <= aciertos <= b)
    return {"aciertos": aciertos, "de": len(preg), "itinerario": itinerario,
            "repasar": sorted({f"{p['concepto']} ({p['repaso']})" for p in fallos})}


if __name__ == "__main__":
    banco = json.loads((Path(__file__).parent / sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(corregir(banco, sys.argv[2].split(",")), ensure_ascii=False, indent=1))
