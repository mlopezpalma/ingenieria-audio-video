"""Pruebas del capítulo 10: niveles, ruido térmico, buses, leyes panorámicas, laboratorio, ejercicios y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap10 as E
from ejercicios.comun import rng_de
from libro_av import mesa as M

REPO = Path(__file__).resolve().parents[1]


def test_referencias():
    assert M.v_dbu(0) == pytest.approx(0.7746, abs=1e-4)
    assert M.v_dbu(4) == pytest.approx(1.228, abs=1e-3)
    assert M.dbu(1.0) == pytest.approx(2.218, abs=1e-3)
    assert M.dbu(M.v_micro(1.0, 94)) == pytest.approx(M.dbu(1.0), abs=0.03)   # 94 dB SPL ≈ 1,002 Pa


def test_ruido_termico():
    assert M.ruido_termico_dbu() == pytest.approx(-131.0, abs=0.1)
    assert M.ruido_termico_dbu(600) - M.ruido_termico_dbu(150) == pytest.approx(6.02, abs=0.01)


def test_sumas_y_cadena():
    assert M.suma_bus(2, True) == pytest.approx(6.02, abs=0.01)
    assert M.suma_bus(16, False) == pytest.approx(12.04, abs=0.01)
    c = M.cadena([{"nombre": "a", "ganancia": 20, "ruido": -100, "recorte": 20},
                  {"nombre": "b", "ganancia": 0, "ruido": -80, "recorte": 18}], -40)
    assert c[0]["snr"] == pytest.approx(60) and c[1]["ruido"] == pytest.approx(-76.99, abs=0.01)


@pytest.mark.parametrize("ley,centro", [("-3", -3.01), ("-4.5", -4.52), ("-6", -6.02)])
def test_leyes_panoramicas(ley, centro):
    l_, r_ = M.ley_panoramica(0.0, ley)
    assert 20 * math.log10(l_) == pytest.approx(centro, abs=0.02) and l_ == pytest.approx(r_)
    assert M.ley_panoramica(-1.0, ley)[0] == pytest.approx(1.0)


def test_geoestacionario():
    assert M.altura_geo() / 1000 == pytest.approx(35_786, abs=1)
    assert M.retardo_satelite() == pytest.approx(0.2387, abs=1e-3)


def test_laboratorio_coincide_con_diagrama():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("10_ganancia")
    r = lab.ejecutar((50.0, 66.0))
    c = r["casos"]["50"]
    assert c["medido"]["snr_db"] == pytest.approx(c["diagrama"][-1]["snr"], abs=0.5)
    assert r["casos"]["66"]["medido"]["thd_pc"] > 1
    guardado = json.loads((REPO / "resultados" / "10_ganancia.json").read_text())
    assert guardado["casos"]["50"]["medido"]["snr_db"] == pytest.approx(70.2, abs=0.5)


def test_ejercicios():
    for eid in E.IDS:
        d = E.datos(eid, rng_de("alumno-1", f"cap10-{eid}"))
        assert d == E.datos(eid, rng_de("alumno-1", f"cap10-{eid}"))
        assert E.enunciado(eid, d) and E.resolver(eid, d)
    assert E.resolver("p1", E.LIBRO["p1"])["dbu"] == "4,0 dBu"


def test_catalogo_y_tarjetas():
    err = json.loads((REPO / "ia" / "errores" / "cap10.json").read_text())
    assert 6 <= len(err) <= 10
    filas = (REPO / "ia" / "tarjetas" / "cap10.csv").read_text().strip().splitlines()
    assert 8 <= len(filas) - 1 <= 15 and all(f.count(";") == 1 for f in filas)


def test_calculos_cap10():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap10.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["v0dbu"] == "0,7746 V" and d["geo_km"] == "35 786 km"
    for k, v in d.items():
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
