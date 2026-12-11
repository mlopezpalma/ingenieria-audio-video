"""Pruebas del capítulo 11: filtros del Cookbook, compresor, reverberador, ejercicios, catálogo y cálculos."""
import json
import math
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap11 as E
from ejercicios.comun import rng_de
from libro_av import dinamica as D

REPO = Path(__file__).resolve().parents[1]
FS = 48_000


@pytest.mark.parametrize("tipo,f0,q,g,f,esperado", [
    ("campana", 1000, 1.0, 6, 1000, 6.0), ("campana", 1000, 1.0, -6, 1000, -6.0),
    ("grave", 100, 1.0, 6, 100, 3.0), ("agudo", 8000, 1.0, -6, 8000, -3.0),
    ("pasoalto", 80, 0.7071, 0, 80, -3.0), ("pasobajo", 1000, 0.7071, 0, 1000, -3.0)])
def test_cookbook(tipo, f0, q, g, f, esperado):
    b, a = D.biquad(tipo, f0, FS, q, g)
    assert float(D.respuesta(b, a, np.array([f]), FS)[0]) == pytest.approx(esperado, abs=0.05)


def test_campana_simetrica():
    b1, a1 = D.biquad("campana", 2500, FS, 4, 8)
    b2, a2 = D.biquad("campana", 2500, FS, 4, -8)
    f = np.logspace(1, 4, 50)
    assert np.allclose(D.respuesta(b1, a1, f, FS) + D.respuesta(b2, a2, f, FS), 0, atol=1e-9)


def test_curva_estatica():
    assert D.curva_estatica(-8, -20, 4) == pytest.approx(-17)
    assert D.curva_estatica(-30, -20, 4) == pytest.approx(-30)
    assert D.curva_estatica(-20, -20, 4, 10) == pytest.approx(-20 + (0.25 - 1) * 25 / 20)


def test_detector_constante_de_tiempo():
    c = np.ones(FS)
    y = D.detector(c, FS, 0.01, 0.1)
    assert int(np.argmax(y >= 1 - math.exp(-1))) == pytest.approx(480, abs=1)


def test_compresor_silencio_y_enlace():
    x = np.zeros((FS // 10, 2))
    x[:, 0] = 0.9 * np.sin(2 * np.pi * 1000 * np.arange(FS // 10) / FS)
    y, g = D.compresor(x, FS)
    assert np.all(np.isfinite(y)) and np.all(y[:, 1] == 0)
    assert g[-1] < -5


def test_reverb_t60():
    imp = np.zeros(3 * FS)
    imp[0] = 1
    h = D.reverb_schroeder(imp, FS, t60=1.0, mezcla=1.0)
    e = np.cumsum(h[::-1] ** 2)[::-1]
    edc = 10 * np.log10(e / e[0])
    i = np.nonzero((edc <= -5) & (edc >= -35))[0]
    pend = np.polyfit(i / FS, edc[i], 1)[0]
    assert -60 / pend == pytest.approx(1.0, rel=0.15)


def test_ejercicios():
    for eid in E.IDS:
        d = E.datos(eid, rng_de("alumno-1", f"cap11-{eid}"))
        assert d == E.datos(eid, rng_de("alumno-1", f"cap11-{eid}"))
        assert E.enunciado(eid, d) and E.resolver(eid, d)
    assert E.resolver("p2", {"tau_ms": 10.0, "fs": 48_000})["n63"] == "480"


def test_resultados_laboratorio():
    lab = json.loads((REPO / "resultados" / "11_compresor.json").read_text())
    for k in ("libro", "ffmpeg"):
        curva = dict(zip(lab["niveles"], lab[f"curva_{k}"]))
        assert curva[-30] == pytest.approx(-30, abs=0.2)
        assert curva[0] == pytest.approx(-15, abs=1.5)
        assert lab[f"thd_{k}_5ms"] > lab[f"thd_{k}_100ms"]


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_laboratorio_ffmpeg_corto():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("11_compresor")
    y = lab.ffmpeg(lab.tono(-10, 0.2))
    assert lab.pico_final(y) == pytest.approx(-17, abs=1.5)


def test_catalogo_y_tarjetas():
    err = json.loads((REPO / "ia" / "errores" / "cap11.json").read_text())
    assert 6 <= len(err) <= 10
    filas = (REPO / "ia" / "tarjetas" / "cap11.csv").read_text().strip().splitlines()
    assert 8 <= len(filas) - 1 <= 15 and all(f.count(";") == 1 for f in filas)


def test_calculos_cap11():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap11.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["ej2_m8"] == "−17,0 dBFS" and d["anticipo_15"] == "72"
    for k, v in d.items():
        if k not in ("lab_numpy", "lab_ffmpeg"):
            assert not re.search(r"\d\.\d", v), (k, v)
