"""Pruebas del capítulo 22: álgebra de claves, croma, latencia, ejercicios, diagnóstico de la Parte VI y cálculos."""
import csv
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap22 as E
from ejercicios.comun import rng_de
from libro_av import directo as D

REPO = Path(__file__).resolve().parents[1]


def test_claves_equivalentes():
    rng = np.random.default_rng(0)
    F, B = rng.random((8, 8, 3)), rng.random((8, 8, 3))
    a = rng.random((8, 8))
    recto = D.componer_recto(F, a, B)
    premult = D.componer_premultiplicado(D.premultiplicar(F, a), a, B)
    assert np.allclose(recto, premult)
    # el error típico: alfa al cuadrado
    mal = D.componer_recto(D.premultiplicar(F, a), a, B)
    assert np.allclose(mal - recto, F * (a * (a - 1))[..., None])


def test_croma_y_transiciones():
    ycc = np.zeros((1, 3, 3))
    ycc[0, :, 1] = [-0.2, -0.1, 0.0]
    alfa = D.clave_croma(ycc, -0.2, 0.0, 0.0, 0.2)
    assert np.allclose(alfa[0], [0, 0.5, 1])
    a, b = np.zeros((2, 4, 3)), np.ones((2, 4, 3))
    assert np.allclose(D.fundido(a, b, 0.25), 0.25)
    assert D.cortinilla(a, b, 0.5)[0, :, 0].tolist() == [1, 1, 0, 0]


def test_fisica_directo():
    assert D.retardo_fibra(1) * 1e6 == pytest.approx(4.897, abs=0.005)
    assert D.factor_lento(150, 50) == 3
    assert D.a_codigos_10bit(0) == 64 and D.a_codigos_10bit(1) == 940
    assert D.presupuesto({"a": 1, "b": 3})["fraccion"]["b"] == 0.75


def test_ejercicios():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap22-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap22-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p4", E.LIBRO["p4"])["bien"] == "0,560"
    assert E.resolver("p2", E.LIBRO["p2"])["antena"] == "12 s"


def test_laboratorio():
    L = json.loads((REPO / "resultados" / "22_mezclador_virtual.json").read_text())
    k, c = L["claves"], L["croma"]
    assert k["premult_como_recto"]["borde"]["medio"] < -100 < 100 < k["recto_como_premult"]["borde"]["medio"]
    assert c["a_medida"]["err_borde"] < c["estrecha"]["err_borde"] and c["a_medida"]["err_interior"] < 0.05


def test_diagnostico_parte6():
    banco = json.loads((REPO / "ia" / "diagnostico" / "parte6.json").read_text())
    assert 8 <= len(banco["preguntas"]) <= 12
    for p in banco["preguntas"]:
        assert p["clave"] in p["opciones"]
        valor = eval(p["comprobar"], {"log10": math.log10})
        num = float(re.search(r"\d+(?:,\d+)?", p["opciones"][p["clave"]]).group(0).replace(",", "."))
        assert valor == pytest.approx(num, rel=0.05), p["id"]
    diag = import_module("ia.diagnostico")
    claves = [p["clave"] for p in banco["preguntas"]]
    assert diag.corregir(banco, claves)["itinerario"] == "ampliacion"
    assert diag.corregir(banco, ["x"] * len(claves))["itinerario"] == "refuerzo"


def test_ia_y_calculos():
    errores = json.loads((REPO / "ia" / "errores" / "cap22.json").read_text())
    assert 6 <= len(errores) <= 10
    filas = list(csv.reader((REPO / "ia" / "tarjetas" / "cap22.csv").open(encoding="utf-8"), delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap22.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["fibra_us_km"] == "4,90 µs/km"
    for kk, v in d.items():
        if kk != "lab_numpy":
            assert isinstance(v, str) and not re.search(r"\d\.\d", v), (kk, v)
