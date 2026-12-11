"""Pruebas del capítulo 17: DCT, cuantificación, métricas, BD-rate, ejercicios y cálculos."""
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

from ejercicios import cap17 as E
from ejercicios.comun import rng_de
from libro_av import compresion as K

REPO = Path(__file__).resolve().parents[1]


def test_dct_ortonormal_y_reversible():
    c = K.matriz_dct(8)
    assert np.allclose(c @ c.T, np.eye(8))
    x = np.random.default_rng(1).normal(size=(8, 8))
    assert np.allclose(K.idct2(K.dct2(x)), x)
    # un bloque constante solo tiene componente continua: 8 · valor medio
    assert K.dct2(np.full((8, 8), 3.0))[0, 0] == pytest.approx(24.0)


def test_zigzag():
    z = K.zigzag(8)
    assert z[:6] == [(0, 0), (0, 1), (1, 0), (2, 0), (1, 1), (0, 2)]
    assert len(set(z)) == 64


def test_qstep_se_duplica_cada_6():
    assert K.qstep(4) == pytest.approx(1.0)
    assert K.qstep(28) / K.qstep(22) == pytest.approx(2.0)
    assert K.qstep(0) == pytest.approx(0.63, abs=0.01)      # 0,625 en la tabla de H.264


def test_metricas():
    a = np.zeros((32, 32))
    b = a + 1
    assert K.psnr(a, b) == pytest.approx(20 * math.log10(255))
    assert K.psnr(a, a) == math.inf
    assert K.psnr_de_ecm(6.5025, 8) == pytest.approx(40.0, abs=1e-3)
    img = np.random.default_rng(2).uniform(0, 255, (40, 40))
    assert K.ssim(img, img) == pytest.approx(1.0)
    ruido = np.random.default_rng(3).normal(0, 1, img.shape)
    assert K.ssim(img, img + 40 * ruido) < K.ssim(img, img + 10 * ruido) < 1


def test_bd_rate():
    r = np.array([1e6, 2e6, 4e6, 8e6])
    q = np.array([34.0, 37.0, 40.0, 43.0])
    assert K.bd_rate(r, q, r, q) == pytest.approx(0.0, abs=1e-9)
    assert K.bd_rate(r, q, r / 2, q) == pytest.approx(-0.5)   # la mitad de tasa a igual PSNR


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap17-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap17-{eid}"))
        assert E.resolver(eid, a) and E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap17-p1")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_soluciones_libro():
    assert E.resolver("p1", E.LIBRO["p1"])["relacion"] == "156:1"
    assert E.resolver("p3", E.LIBRO["p3"])["reorden"] == "60 ms"


def test_calculos_cap17_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap17.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["qstep_28"] == "16"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_ffmpeg":
            assert not re.search(r"\d\.\d", v), (k, v)


def test_resultados_coherentes():
    L = json.loads((REPO / "resultados" / "17_tasa_calidad.json").read_text())
    for cod, pts in L["curvas"].items():
        tasas = [p["bit_rate"] for p in pts.values()]
        psnr = [p["psnr_y"] for p in pts.values()]
        assert tasas == sorted(tasas, reverse=True), cod      # más CRF, menos tasa
        assert psnr == sorted(psnr, reverse=True), cod


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_laboratorio_corto():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("17_tasa_calidad")
    r = lab.ejecutar(segundos=0.2, crf={"h264": (23, 33), "hevc": (28,), "av1": (45,)})
    h = r["curvas"]["h264"]
    assert h["23"]["bit_rate"] > h["33"]["bit_rate"]
    assert r["prores_hq"]["psnr_y"] > h["33"]["psnr_y"]
