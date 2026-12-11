"""Pruebas del capítulo 8: colorimetría de fuentes, fotometría, DMX y sACN, laboratorio, ejercicios y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap08 as E
from ejercicios.comun import rng_de
from libro_av import fotometria as F

REPO = Path(__file__).resolve().parents[1]


def test_funciones_de_igualacion():
    x, y, z = F.cmf_1931()
    assert 550 <= F.LAMBDA[np.argmax(y)] <= 560          # V(λ) tiene su máximo hacia 555 nm
    assert y.max() == pytest.approx(1.0, abs=0.01)
    # el blanco equienergético cae cerca de x = y = 1/3
    xe, ye = F.cromaticidad(np.ones_like(F.LAMBDA))
    assert xe == pytest.approx(1 / 3, abs=0.003) and ye == pytest.approx(1 / 3, abs=0.003)


def test_cuerpo_negro_y_cct():
    for t in (2500, 3200, 5600, 6500):
        x, y = F.cromaticidad(F.planck(F.LAMBDA, t))
        tc, duv = F.cct_duv(x, y)
        assert tc == pytest.approx(t, rel=0.005) and abs(duv) < 3e-4
        assert F.cct_mccamy(x, y) == pytest.approx(t, rel=0.02)
    tc, duv = F.cct_duv(0.3127, 0.3290)                    # D65: algo por encima del locus
    assert 6400 < tc < 6600 and duv > 0


def test_eficacia():
    mono = F.gaussiana(F.LAMBDA, 555, 2)
    assert F.eficacia_radiacion(mono) == pytest.approx(683, rel=0.01)
    assert F.eficacia_radiacion(F.planck(F.LAMBDA, 5600)) < F.eficacia_radiacion(mono)


def test_fotometria_geometrica():
    assert F.iluminancia(1000, 2) == pytest.approx(250)
    assert F.iluminancia(1000, 2, 60) == pytest.approx(125)
    assert F.angulo_solido_cono(360) == pytest.approx(4 * math.pi)
    assert F.luminancia_lambert(1.0, math.pi) == pytest.approx(1.0)
    assert F.relacion_contraste(300, 100) == (4.0, 2.0)


def test_dmx_y_sacn_de_las_normas():
    assert F.dmx_trama_us(512, 88, 8) / 1000 == pytest.approx(22.7, abs=0.05)   # E1.11, tabla 7
    assert round(F.dmx_refresco(512, 92, 12)) == 44                               # E1.11, tabla 6
    bits = F.dmx_bits([77])
    assert len(bits) == 44 + 3 + 2 * 11
    assert F.sacn_bytes(512) == 638
    assert F.sacn_multidifusion(1) == "239.255.0.1" and F.sacn_multidifusion(256) == "239.255.1.0"


def test_parpadeo():
    assert F.variacion_exposicion(100, 0.5, 1 / 100) < 1e-3       # un periodo entero: sin bandas
    assert F.variacion_exposicion(1000, 0.3, 1 / 1500) > 0.5


def test_laboratorio():
    lab = json.loads((REPO / "resultados" / "08_luz.json").read_text())
    a = lab["parte_a"]
    assert a["led_rgb"]["cct_k"] == pytest.approx(5600, rel=0.002)
    assert a["led_rgb"]["duv_muestras"]["rojo"] > 2 * a["led_frio"]["duv_muestras"]["rojo"]
    b, b0 = lab["parte_b"], lab["parte_b_sin_ambiente"]
    assert b["exponente_loglog"] > -1.8 and b0["exponente_loglog"] == pytest.approx(-2, abs=0.05)
    assert b["i_ajuste_cd"] == pytest.approx(800, rel=0.05)
    sys.path.insert(0, str(REPO / "laboratorios"))
    mod = import_module("08_luz")
    assert mod.ejecutar() == mod.ejecutar()
    assert mod.ejecutar()["parte_b"]["i_ajuste_cd"] == b["i_ajuste_cd"]


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap08-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap08-{eid}"))
        E.resolver(eid, a)
        assert E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap08-p1")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_calculos_cap08_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap08.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["sacn_carga"] == "638 bytes"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_numpy" and "ip" not in k:     # versiones y direcciones IP llevan puntos
            assert not re.search(r"\d\.\d", v), (k, v)
