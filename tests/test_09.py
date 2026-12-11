"""Pruebas del capítulo 9: fórmulas de acústica, medida de T, ejercicios, diagnóstico y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap09 as E
from ejercicios.comun import rng_de
from libro_av import acustica as A

REPO = Path(__file__).resolve().parents[1]


def test_constantes():
    assert A.k_sabine() == pytest.approx(0.161, abs=5e-4)
    assert A.c_sonido(20) == pytest.approx(343.2, abs=0.2)
    assert math.sqrt(A.k_sabine() / (16 * math.pi)) == pytest.approx(0.057, abs=5e-4)


def test_sabine_y_eyring():
    assert A.eyring(100, 130, 0.01) == pytest.approx(A.sabine(100, 1.3), rel=0.01)
    assert A.eyring(100, 130, 0.5) < A.sabine(100, 65)


def test_modos_axiales_y_coincidencia():
    m = A.modos(6.0, 4.5, 3.0, 60)
    assert m[0][0] == pytest.approx(343 / 12) and m[0][2] == "axial"
    f57 = [x for x in m if abs(x[0] - 343 / 6) < 1e-9]
    assert {x[1] for x in f57} == {(2, 0, 0), (0, 0, 1)}


def test_bs1116():
    assert A.tm_bs1116(100) == pytest.approx(0.25)
    assert A.proporciones_bs1116(6.0, 4.5, 3.0)
    assert not A.proporciones_bs1116(9.0, 3.0, 3.0)


def test_ley_de_masa_6_db():
    assert A.ley_de_masa(20, 500) - A.ley_de_masa(10, 500) == pytest.approx(6.02, abs=0.01)
    assert A.suma_niveles([35, 35]) == pytest.approx(38.01, abs=0.01)


def test_medida_recupera_t60():
    fs = 48_000
    h = A.ri_sintetica({1000: 0.5}, fs, 1.5, semilla=1)
    e = A.curva_schroeder(A.octava(h, 1000, fs), fs)
    assert A.t_reverb(e, fs, -5, -35) == pytest.approx(0.5, rel=0.1)


def test_barrido_deconvoluciona_un_retardo():
    fs = 48_000
    x, inv = A.barrido(40, 16_000, 1.0, fs)
    y = np.concatenate([np.zeros(480), x])
    h = A.deconvolucion(y, inv)
    assert abs(int(np.argmax(np.abs(h))) - 480) <= 1


def test_laboratorio_reproducible():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("09_reverberacion")
    a, b = lab.ejecutar(), lab.ejecutar()
    assert a["barrido"]["1000"]["t30"] == b["barrido"]["1000"]["t30"]
    for k, t in a["sabine"].items():
        assert a["barrido"][k]["t30"] == pytest.approx(t, rel=0.15)
    assert a["globo_sin_compensar"]["4000"]["t30"] > 2 * a["globo"]["4000"]["t30"]


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        d = E.datos(eid, rng_de("alumno-1", f"cap09-{eid}"))
        assert d == E.datos(eid, rng_de("alumno-1", f"cap09-{eid}"))
        assert E.enunciado(eid, d) and E.resolver(eid, d)
    assert len({json.dumps(E.datos("p1", rng_de(f"a{i}", "cap09-p1"))) for i in range(40)}) > 10


def test_diagnostico_parte3():
    banco = json.loads((REPO / "ia" / "diagnostico" / "parte3.json").read_text())
    for p in banco["preguntas"]:
        assert p["clave"] in p["opciones"]
        if p["comprobar"]:
            v = eval(p["comprobar"], {"log10": math.log10, "log": math.log, "exp": math.exp})
            num = float(re.search(r"−?\d[\d ]*(?:,\d+)?", p["opciones"][p["clave"]]).group(0)
                        .replace(" ", "").replace(",", ".").replace("−", "-"))
            assert v == pytest.approx(num, rel=0.02, abs=0.01), p["id"]
    diag = import_module("ia.diagnostico")
    claves = [p["clave"] for p in banco["preguntas"]]
    assert diag.corregir(banco, claves)["itinerario"] == "ampliacion"


def test_catalogo_y_tarjetas():
    err = json.loads((REPO / "ia" / "errores" / "cap09.json").read_text())
    assert 6 <= len(err) <= 10
    assert all({"id", "error", "sintoma", "explicacion", "pregunta_tutor"} <= set(e) for e in err)
    filas = (REPO / "ia" / "tarjetas" / "cap09.csv").read_text().strip().splitlines()
    assert 8 <= len(filas) - 1 <= 15 and all(f.count(";") == 1 for f in filas)


def test_calculos_cap09():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap09.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["k_sabine"] == "0,161 s/m" and d["ej2_f001"] == "57,2 Hz"
    for k, v in d.items():
        assert isinstance(v, str)
        if not k.startswith("lab_numpy") and not k.startswith("lab_scipy"):
            assert not re.search(r"\d\.\d", v), (k, v)
