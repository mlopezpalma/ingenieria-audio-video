"""Pruebas del capítulo 6: física de los micrófonos, laboratorio virtual, ejercicios y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap06 as E
from ejercicios.comun import rng_de
from libro_av import microfonos as M

REPO = Path(__file__).resolve().parents[1]


def test_directividad_de_primer_orden():
    assert M.indice_directividad(1.0) == pytest.approx(0.0)
    assert M.factor_directividad(0.5) == pytest.approx(3.0)          # cardioide
    assert M.factor_directividad(0.0) == pytest.approx(3.0)          # figura de ocho
    assert M.factor_directividad(0.25) == pytest.approx(4.0)         # hipercardioide: el máximo
    assert max(M.factor_directividad(a) for a in np.linspace(0, 1, 401)) == pytest.approx(4.0, rel=1e-3)
    assert M.angulo_nulo(0.5) == pytest.approx(180)
    assert M.angulo_nulo(0.25) == pytest.approx(math.degrees(math.acos(-1 / 3)))
    assert M.angulo_nulo(0.7) is None


def test_di_numerico_coincide_con_la_formula():
    th = np.arange(0, 181, 1.0)
    for a in (1.0, 0.7, 0.5, 0.25):
        db = 20 * np.log10(np.maximum(np.abs(M.polar(th, a)), 1e-9))
        assert M.di_numerico(th, db) == pytest.approx(M.indice_directividad(a), abs=0.02)


def test_proximidad_y_niveles():
    assert M.proximidad_db(20000, 1.0, 0.5) == pytest.approx(0, abs=0.01)
    assert M.proximidad_db(100, 0.05, 1.0) == pytest.approx(0)       # un omni no tiene efecto de proximidad
    assert M.proximidad_db(100, 0.05, 0.0) > M.proximidad_db(100, 0.05, 0.5) > 10
    assert M.spl_a_pa(94) == pytest.approx(1.0, rel=0.003)           # 94 dB SPL ≈ 1 Pa
    assert M.dbu(0.7746) == pytest.approx(0, abs=0.01)
    assert M.sensibilidad_db(1000) == pytest.approx(0)


def test_estereo():
    assert M.xy_diferencia_nivel(0) == pytest.approx(0)
    assert M.xy_diferencia_nivel(30) == pytest.approx(-M.xy_diferencia_nivel(-30))
    assert M.diferencia_tiempo(90, 0.17) == pytest.approx(0.17 / 343)
    l, r = M.ms_a_lr(np.array([0.0, 90.0]), 0.5, 1.0)
    assert l[0] == pytest.approx(r[0]) and l[1] == pytest.approx(1.5)


def test_intermodulacion():
    ims = dict(M.intermodulacion([100.0, 101.0]))
    assert set(ims) == {99.0, 102.0}
    assert M.conflictos([606.0, 606.5, 607.0], 0.1)                   # separación igual: choca
    plan = M.plan_compatible(606, 614, 8)
    assert len(plan) == 8 and not M.conflictos(plan, 0.1)


def test_peine():
    assert M.peine_notches(0.3, 0.9, 1)[0] == pytest.approx(343 / (2 * 0.6))
    assert M.diferencia_nivel_distancias(1, 3) == pytest.approx(9.54, abs=0.01)


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap06-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap06-{eid}"))
        E.resolver(eid, a)
        assert E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap06-p1")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_laboratorio_recupera_el_cardioide():
    lab = json.loads((REPO / "resultados" / "06_polar_barrido.json").read_text())
    cv, sv = lab["con_ventana"], lab["sin_ventana"]
    assert cv["di_db"]["1000"] == pytest.approx(M.indice_directividad(0.5), abs=0.15)
    i90 = lab["angulos"].index(90)
    assert cv["polar_db"]["1000"][i90] == pytest.approx(-6.02, abs=0.3)
    assert cv["polar_db"]["1000"][-1] < -40 < sv["polar_db"]["1000"][-1]   # la reflexión tapa el nulo
    assert cv["di_db"]["16000"] > cv["di_db"]["8000"] > cv["di_db"]["1000"]  # el pistón estrecha el haz


def test_laboratorio_reproducible():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("06_polar_barrido")
    a, b = lab.ejecutar(), lab.ejecutar()
    assert a == b
    guardado = json.loads((REPO / "resultados" / "06_polar_barrido.json").read_text())
    assert {str(k): v for k, v in a["con_ventana"]["di_db"].items()} == guardado["con_ventana"]["di_db"]


def test_diagnostico_parte2_coherente():
    banco = json.loads((REPO / "ia" / "diagnostico" / "parte2.json").read_text())
    assert 8 <= len(banco["preguntas"]) <= 12
    for p in banco["preguntas"]:
        assert p["clave"] in p["opciones"]
        if p["comprobar"]:
            valor = eval(p["comprobar"], {"log10": math.log10, "pi": math.pi, "sqrt": math.sqrt})
            texto = p["opciones"][p["clave"]].replace("−", "-")
            num = float(re.search(r"-?[\d ]+(?:,\d+)?", texto).group(0).replace(" ", "").replace(",", "."))
            assert valor == pytest.approx(num, rel=0.05), p["id"]
    diag = import_module("ia.diagnostico")
    claves = [p["clave"] for p in banco["preguntas"]]
    assert diag.corregir(banco, claves)["itinerario"] == "ampliacion"


def test_calculos_cap06_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap06.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["pat_card_di"] == "4,8 dB" and d["pat_hiper_dist"] == "2,00"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
