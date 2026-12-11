"""Todos los catálogos de errores de IA llevan la marca de autoría
(revisión de coherencia del 2026-12-10)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
AUTORIA = "borrador IA, pendiente de revisión de los autores"


def test_autoria_en_todos_los_catalogos():
    rutas = sorted((REPO / "ia" / "errores").glob("cap*.json"))
    assert len(rutas) == 27
    for r in rutas:
        for e in json.loads(r.read_text()):
            assert e.get("autoria") == AUTORIA, (r.name, e.get("id"))
