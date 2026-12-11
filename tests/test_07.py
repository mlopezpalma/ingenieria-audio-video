"""Pruebas del capítulo 7: óptica, sensor, curvas de captura, laboratorio virtual, ejercicios y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap07 as E
from ejercicios.comun import rng_de
from libro_av import camaras as K

REPO = Path(__file__).resolve().parents[1]


def test_bt709_puntos_de_la_norma():
    assert float(K.bt709_oetf(1.0)) == pytest.approx(1.0, abs=1e-3)
    assert float(K.bt709_oetf(0.018)) == pytest.approx(4.5 * 0.018, abs=2e-3)   # continuidad en el codo
    assert float(K.bt709_10bits(0)) == 64 and float(K.bt709_10bits(1)) == pytest.approx(940, abs=0.5)


def test_slog3_puntos_de_sony():
    assert 1023 * float(K.slog3(0.18)) == pytest.approx(420, abs=0.01)     # gris del 18 %
    assert 1023 * float(K.slog3(0.9)) == pytest.approx(598, abs=1)          # blanco del 90 %
    assert 1023 * float(K.slog3(0.01125)) == pytest.approx(171.21, abs=0.05)  # unión de los dos tramos
    x = np.array([0.0, 0.005, 0.18, 0.9, 5.0])
    assert K.slog3_inversa(K.slog3(x)) == pytest.approx(x, abs=1e-9)


def test_optica():
    w, h = K.formato_169(11.0)
    assert math.hypot(w, h) == pytest.approx(11.0)
    assert K.campo_vision(36, 18) == pytest.approx(90.0)
    assert K.pasos_entre_f(2.8, 5.6) == pytest.approx(2.0)
    c, l = K.profundidad_campo(50, 2.8, 3.0, 0.03)
    assert c < 3.0 < l
    hf = K.hiperfocal(50, 2.8, 0.03)
    assert math.isinf(K.profundidad_campo(50, 2.8, hf, 0.03)[1])
    assert K.profundidad_campo(50, 2.8, hf, 0.03)[0] == pytest.approx(hf / 2, rel=0.01)


def test_sensor_y_exposicion():
    assert K.rango_dinamico(1024, 1) == pytest.approx(10)
    assert float(K.snr(10_000, 0)) == pytest.approx(100)
    assert K.tiempo_obturador(180, 25) == pytest.approx(1 / 50)
    assert K.ganancia_db_a_pasos(6.0206) == pytest.approx(1, abs=1e-3)
    g, sr = K.ptc_ajuste([10, 20, 40], [10 / 4 + 0.5625, 20 / 4 + 0.5625, 40 / 4 + 0.5625])
    assert g == pytest.approx(4) and sr == pytest.approx(3)


def test_laboratorio_recupera_el_sensor():
    lab = json.loads((REPO / "resultados" / "07_sensor_ptc.json").read_text())
    v = lab["verdad"]
    assert lab["g_e_dn"] == pytest.approx(v["g_e_dn"], rel=0.03)
    assert lab["lectura_e"] == pytest.approx(v["lectura_e"], rel=0.1)
    assert lab["pozo_e"] == pytest.approx(v["pozo_e"], rel=0.03)
    b = lab["sensor_b"]
    assert b["g_e_dn"] == pytest.approx(b["verdad"]["g_e_dn"], rel=0.03)


def test_laboratorio_reproducible():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("07_sensor_ptc")
    a, b = lab.ejecutar(), lab.ejecutar()
    assert a == b
    guardado = json.loads((REPO / "resultados" / "07_sensor_ptc.json").read_text())
    assert a["g_e_dn"] == guardado["g_e_dn"] and a["pozo_e"] == guardado["pozo_e"]


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap07-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap07-{eid}"))
        E.resolver(eid, a)
        assert E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p2", rng_de(f"a{i}", "cap07-p2")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_calculos_cap07_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap07.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["slog3_18"] == "420" and d["bt709_100"] == "940"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
