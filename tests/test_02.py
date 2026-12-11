"""Pruebas del capítulo 2: acústica física, modelos psicoacústicos,
laboratorio virtual, ejercicios, catálogo de errores y cálculos."""
import csv
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap02 as E
from ejercicios.comun import rng_de
from libro_av import psicoacustica as A

REPO = Path(__file__).resolve().parents[1]


def test_niveles_y_propagacion():
    assert A.nivel_spl(1.0) == pytest.approx(93.98, abs=0.01)
    assert A.nivel_spl(20e-6) == pytest.approx(0)
    assert A.suma_incoherente(80, 80) == pytest.approx(83.01, abs=0.01)
    assert A.nivel_a_distancia(100, 1, 2) == pytest.approx(93.98, abs=0.01)
    assert A.velocidad_sonido(20) == pytest.approx(343.2, abs=0.1)
    assert A.impedancia_aire(20) == pytest.approx(413, abs=1)


def test_ponderacion_a_valores_conocidos():
    # valores redondeados de la ponderación A; 31,5 Hz es nominal (31,62 Hz)
    for f, ga in ((31.5, -39.4), (100, -19.1), (1000, 0.0), (4000, 1.0),
                  (10000, -2.5)):
        assert A.ponderacion_a(f) == pytest.approx(ga, abs=0.15)


def test_bandas_criticas():
    assert A.bark(1000) == pytest.approx(8.5, abs=0.1)
    assert A.ancho_critico(1000) == pytest.approx(162, abs=1)
    assert A.erb(1000) == pytest.approx(132.6, abs=0.1)
    assert 24 < A.bark(20000) < 25.5
    assert A.erb(1000) < A.ancho_critico(1000)


def test_enmascaramiento_asimetrico():
    assert A.dispersion(0) == pytest.approx(0, abs=0.01)
    assert A.dispersion(-1) < A.dispersion(1) < 0
    arriba = A.umbral_enmascarado(1000 * 1.3, 1000, 60)
    abajo = A.umbral_enmascarado(1000 / 1.3, 1000, 60)
    assert arriba > abajo
    assert A.umbral_enmascarado(20, 1000, 60) == A.umbral_absoluto(20)


def test_sonoridad_y_localizacion():
    assert A.fonios_a_sonios(60) == pytest.approx(4)
    assert A.sonios_a_fonios(16) == pytest.approx(80)
    assert A.itd_esfera(0) == 0
    assert A.itd_esfera(math.pi / 2) == pytest.approx(655e-6, rel=0.01)


def test_tono_con_rampas():
    x = A.tono(1000, 0.1, 48_000)
    assert len(x) == 4800 and abs(x[0]) < 1e-9 and abs(x[-1]) < 1e-3


def test_escalera_converge_al_umbral():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("02_enmascaramiento")
    import numpy as np
    med = [lab.escalera(40.0, np.random.default_rng(s))[0] for s in range(30)]
    # 2-abajo 1-arriba converge al 70,7 % de aciertos; con 2AFC y esta
    # logística, ese punto está algo por debajo del umbral nominal
    assert abs(float(np.mean(med)) - 40.0) < 2.5


def test_laboratorio_reproducible():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("02_enmascaramiento")
    assert lab.virtual() == lab.virtual()
    guardado = json.loads((REPO / "resultados" / "02_enmascaramiento.json").read_text())
    nuevo = json.loads(json.dumps(lab.virtual()))
    assert nuevo["sondas"] == guardado["sondas"]


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap02-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap02-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    distintos = {json.dumps(E.datos("p3", rng_de(f"a{i}", "cap02-p3")),
                            sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_catalogo_y_tarjetas():
    errores = json.loads((REPO / "ia" / "errores" / "cap02.json").read_text())
    assert 6 <= len(errores) <= 10
    for e in errores:
        assert set(e) == {"id", "autoria", "error", "sintoma", "explicacion", "pregunta_tutor"}
    with open(REPO / "ia" / "tarjetas" / "cap02.csv", encoding="utf-8") as f:
        filas = list(csv.reader(f, delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    assert all(len(f) == 2 for f in filas)


def test_calculos_cap02_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap02.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["spl_1pa"] == "94,0 dB SPL"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
