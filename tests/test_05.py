"""Pruebas del capítulo 5: PQ, HLG, ICtCp, ΔE ITP, metadatos,
laboratorio, ejercicios, catálogo y cálculos."""
import csv
import json
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap05 as E
from ejercicios.comun import rng_de
from libro_av import color as C

REPO = Path(__file__).resolve().parents[1]


def test_pq_constantes_y_niveles():
    assert C.M2 == pytest.approx(78.84375)
    assert C.C1 == pytest.approx(C.C3 - C.C2 + 1)       # BT.2124, paso 2
    assert C.pq_eotf(1.0) == pytest.approx(10_000)
    assert C.pq_eotf(0.0) == pytest.approx(0)
    assert C.pq_inversa(203) == pytest.approx(0.58, abs=0.005)   # BT.2408
    L = np.geomspace(0.001, 10_000, 30)
    assert C.pq_eotf(C.pq_inversa(L)) == pytest.approx(L, rel=1e-9)


def test_hlg_niveles():
    assert C.hlg_oetf(1 / 12) == pytest.approx(0.5)
    assert C.hlg_oetf(1.0) == pytest.approx(1.0, abs=1e-6)
    assert C.hlg_gamma(1000) == pytest.approx(1.2)
    assert C.hlg_inversa_gris(203, 1000) == pytest.approx(0.75, abs=0.005)
    E_ = np.linspace(0, 1, 40)
    assert C.hlg_oetf(C.hlg_oetf_inv(E_)) == pytest.approx(E_, abs=1e-9)
    assert C.hlg_eotf_gris(1.0, 2000) == pytest.approx(2000)


def test_ictcp_y_delta_e_itp():
    gris = C.rgb2020_a_ictcp(np.full(3, 100.0))
    assert gris[1] == pytest.approx(0, abs=1e-9) and gris[2] == pytest.approx(0, abs=1e-9)
    assert gris[0] == pytest.approx(C.pq_inversa(100.0))
    a = C.rgb2020_a_ictcp(np.full(3, float(C.pq_eotf(500 / 1023))))
    b = C.rgb2020_a_ictcp(np.full(3, float(C.pq_eotf(501 / 1023))))
    assert C.delta_e_itp(a, b) == pytest.approx(720 / 1023)


def test_maxcll_maxfall():
    c1 = np.zeros((2, 2, 3)); c1[0, 0] = (100, 200, 50)
    c2 = np.full((2, 2, 3), 80.0)
    cll, fall = C.maxcll_maxfall([c1, c2])
    assert cll == 200 and fall == 80


def test_laboratorio_reproducible():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("05_hdr")
    g = json.loads((REPO / "resultados" / "05_hdr.json").read_text())
    assert lab.metadatos() == g["metadatos"]
    assert lab.niveles() == g["niveles"]


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap05-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap05-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    distintos = {json.dumps(E.datos("p3", rng_de(f"a{i}", "cap05-p3")),
                            sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_catalogo_y_tarjetas():
    errores = json.loads((REPO / "ia" / "errores" / "cap05.json").read_text())
    assert 6 <= len(errores) <= 10
    for e in errores:
        assert set(e) == {"id", "autoria", "error", "sintoma", "explicacion", "pregunta_tutor"}
    with open(REPO / "ia" / "tarjetas" / "cap05.csv", encoding="utf-8") as f:
        filas = list(csv.reader(f, delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    assert all(len(f) == 2 for f in filas)


def test_calculos_cap05_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap05.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["pq_203"] == "58,1 %" and d["hlg_203"] == "75,0 %"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
