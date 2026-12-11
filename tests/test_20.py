"""Pruebas del capítulo 20: CDL, lift/gamma/gain, monitores, LUT 3D, .cube, niveles y cálculos."""
import json
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap20 as E
from ejercicios.comun import rng_de
from libro_av import color as C
from libro_av import etalonaje as G

REPO = Path(__file__).resolve().parents[1]


def test_cdl_identidad_y_saturacion():
    x = np.random.default_rng(0).random((100, 3))
    assert np.allclose(G.cdl(x), x)
    gris = np.full(3, 0.4)
    assert np.allclose(G.cdl(gris, saturacion=2.0), gris)          # la saturación no toca los grises
    y = G.cdl(np.array([0.4, 0.5, 0.6]), saturacion=0.8)
    assert y @ G.LUMA_709 == pytest.approx(np.array([0.4, 0.5, 0.6]) @ G.LUMA_709)   # conserva la luma
    assert np.allclose(G.cdl(np.array([0.5, 0.5, 0.5]), pendiente=(2, 2, 2)), 1.0)   # recorte


def test_lift_gamma_gain():
    assert G.lift_gamma_gain(0.0, lift=0.1) == pytest.approx(0.1)
    assert G.lift_gamma_gain(1.0, gain=0.9) == pytest.approx(0.9)
    assert G.lift_gamma_gain(0.0, gamma=1.5) == 0 and G.lift_gamma_gain(1.0, gamma=1.5) == 1


def test_niveles_legales_bt709():
    assert list(C.a_codigos(C.rgb_a_ycbcr(np.zeros(3)), 10)) == [64, 512, 512]
    assert list(C.a_codigos(C.rgb_a_ycbcr(np.ones(3)), 10)) == [940, 512, 512]
    assert G.fuera_de_rango(np.random.default_rng(1).random((50, 3))) == 0.0


def test_forma_de_onda_cuenta_pixeles():
    y = np.random.default_rng(2).random((20, 30))
    m = G.forma_de_onda(y, 64)
    assert m.shape == (64, 30) and m.sum() == 600 and (m.sum(axis=0) == 20).all()


def test_lut_identidad_y_orden_de_error():
    x = np.random.default_rng(3).random((2000, 3))
    ident = G.generar_lut(lambda v: v, 9)
    assert np.allclose(G.aplicar_trilineal(x, ident), x)
    assert np.allclose(G.aplicar_tetraedrica(x, ident), x)
    f = lambda v: v ** 1.5            # noqa: E731
    e = [np.abs(G.aplicar_tetraedrica(x, G.generar_lut(f, n)) - f(x)).mean() for n in (9, 17, 33)]
    assert e[0] / e[1] == pytest.approx(4, rel=0.3) and e[1] / e[2] == pytest.approx(4, rel=0.3)   # ∝ h²


def test_cube_ida_y_vuelta(tmp_path):
    lut = G.generar_lut(lambda v: np.stack([v[..., 0] ** 2, v[..., 1], 1 - v[..., 2]], -1), 5)
    G.escribir_cube(tmp_path / "a.cube", lut)
    texto = (tmp_path / "a.cube").read_text().splitlines()
    assert "LUT_3D_SIZE 5" in texto
    assert texto[5] == "0.062500 0.000000 1.000000"     # segunda línea de datos: r = 1/4, g = b = 0
    assert np.allclose(G.leer_cube(tmp_path / "a.cube"), lut, atol=1e-6)


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap20-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap20-{eid}"))
        assert E.resolver(eid, a) and E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap20-p1")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_calculos_cap20_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap20.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["cod_negro"] == "64" and d["cod_blanco"] == "940" and d["hlg_203"] == "75,0 %"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_ffmpeg":
            assert not re.search(r"\d\.\d", v), (k, v)


def test_resultados_coherentes():
    L = json.loads((REPO / "resultados" / "20_lut_cdl.json").read_text())
    e = L["errores"]
    assert e["17_tetraedrica"]["de_medio"] > e["33_tetraedrica"]["de_medio"] > e["65_tetraedrica"]["de_medio"]


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_ffmpeg_lee_el_cube_como_python():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("20_lut_cdl")
    img = lab.carta()[::50, ::50]
    ff = lab.ffmpeg_lut3d(img, "tetrahedral")
    shutil.rmtree(lab.CACHE)
    py = G.aplicar_tetraedrica(np.round(img * 65535) / 65535, G.generar_lut(lab.grado, 33))
    assert np.abs(ff - py).max() * 1023 < 0.1
