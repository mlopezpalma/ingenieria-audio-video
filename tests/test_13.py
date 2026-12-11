"""Pruebas del capítulo 13: disposiciones BS.2051-3, VBAP, ambisonics, vectores de Gerzon, ITD y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap13 as E
from ejercicios.comun import rng_de
from libro_av import inmersivo as I

REPO = Path(__file__).resolve().parents[1]


def test_disposiciones_de_la_norma():
    d = I.DISPOSICIONES
    assert len(d["0+5+0"]) == 5 and len(d["4+7+0"]) == 11
    assert sum(1 for _, _, e in d["4+7+0"] if e == 30) == 4
    assert {a for _, a, e in d["4+7+0"] if e == 0} == {0, 30, -30, 90, -90, 135, -135}


def test_vbap():
    alt = np.radians([30, -30])
    g = I.vbap_2d(0, alt)
    assert g[0] == pytest.approx(g[1]) and np.sum(g ** 2) == pytest.approx(1)
    g = I.vbap_2d(30, alt)
    assert g[0] == pytest.approx(1) and g[1] == pytest.approx(0, abs=1e-12)
    for az in range(-29, 30, 7):                 # rV apunta a la fuente
        _, drv, _, _ = I.vectores(I.vbap_2d(az, alt), alt)
        assert drv == pytest.approx(az, abs=1e-6)


def test_ambisonics():
    assert I.canales_ambisonics(3) == 16 and I.canales_ambisonics(3, False) == 7
    assert np.allclose(I.foa_sn3d(90), [1, 1, 0, 0], atol=1e-12)
    ring = I.plano(I.anillo(8))
    for orden, re_teo in ((1, math.cos(math.pi / 4)), (3, math.cos(math.pi / 8))):
        _, _, re, dre = I.vectores(I.ambi_2d(37, ring, orden, True), ring)
        assert re == pytest.approx(re_teo, rel=1e-9) and dre == pytest.approx(37)
    _, _, re, _ = I.vectores(I.ambi_2d(0, ring, 1, False), ring)
    assert re == pytest.approx(2 / 3)


def test_itd_woodworth_y_cono():
    assert I.itd_woodworth(0) == 0
    assert I.itd_woodworth(90) == pytest.approx(0.0875 / 343 * (math.pi / 2 + 1))
    assert I.itd_woodworth(30) == pytest.approx(I.itd_woodworth(150))


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap13-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap13-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p1", E.LIBRO["p1"])["canales"] == "12"


def test_laboratorio():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("13_espacial")
    r = lab.ejecutar()
    g = json.loads((REPO / "resultados" / "13_espacial.json").read_text())
    assert r["metodos"] == g["metodos"]                       # reproducible
    m = g["metodos"]
    assert m["vbap_050"]["re_detras"] < m["vbap_470"]["re_detras"] < m["vbap_8"]["re_detras"]
    assert m["hoa3_maxre_8"]["re_medio"] > m["foa_maxre_8"]["re_medio"] > m["foa_basico_8"]["re_medio"]


def test_calculos_cap13():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap13.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["ambi_3"] == "16" and d["itd_90"] == "656 µs"
    for k, v in d.items():
        assert isinstance(v, str), k
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
