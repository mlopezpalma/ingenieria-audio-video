"""Pruebas del capítulo 4: colorimetría, matrices, Y'CbCr, funciones de
transferencia, laboratorio (con FFmpeg si está), ejercicios y cálculos."""
import csv
import json
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap04 as E
from ejercicios.comun import rng_de
from libro_av import color as C

REPO = Path(__file__).resolve().parents[1]


def test_coeficientes_desde_los_primarios():
    k = C.coef_luminancia("bt709")
    assert k == pytest.approx([0.2126, 0.7152, 0.0722], abs=1e-4)
    k = C.coef_luminancia("bt2020")
    assert k == pytest.approx([0.2627, 0.6780, 0.0593], abs=1e-4)
    assert C.matriz_rgb_a_xyz("bt709") @ np.ones(3) == pytest.approx(
        C.xy_a_xyz(*C.D65))


def test_matriz_709_a_2020_bt2087():
    m = C.matriz_entre("bt709", "bt2020")
    # BT.2087-0, ecuación del anexo 1 (redondeada a 4 decimales)
    assert m[0] == pytest.approx([0.6274, 0.3293, 0.0433], abs=1e-4)
    assert m.sum(axis=1) == pytest.approx(np.ones(3))


def test_ycbcr_y_codigos():
    assert C.a_codigos(C.rgb_a_ycbcr([1, 1, 1]), 10).tolist() == [940, 512, 512]
    assert C.a_codigos(C.rgb_a_ycbcr([0, 0, 0]), 8).tolist() == [16, 128, 128]
    x = np.array([0.3, 0.6, 0.1])
    for m in C.KRKB.values():
        assert C.ycbcr_a_rgb(C.rgb_a_ycbcr(x, m), m) == pytest.approx(x)


def test_transferencias():
    L = np.linspace(0, 1, 50)
    assert C.oetf_709_inv(C.oetf_709(L)) == pytest.approx(L, abs=1e-9)
    assert C.oetf_709(1.0) == pytest.approx(1.0)
    assert C.eotf_1886(1.0, 100) == pytest.approx(100)
    assert C.pq_eotf(C.pq_inversa(203)) == pytest.approx(203)
    assert C.pq_inversa(10_000) == pytest.approx(1.0)
    assert C.hlg_oetf(1.0) == pytest.approx(1.0, abs=1e-6)
    assert C.hlg_oetf(1 / 12) == pytest.approx(0.5)


def test_lab_y_delta_e():
    blanco = C.matriz_rgb_a_xyz("bt709") @ np.ones(3)
    assert C.xyz_a_lab(blanco, blanco) == pytest.approx([100, 0, 0], abs=1e-9)
    assert 0.3 < C.area_lugar_espectral(False) < 0.4


def test_laboratorio_reproducible():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("04_color")
    g = json.loads((REPO / "resultados" / "04_color.json").read_text())
    r = json.loads(json.dumps(lab.comparar()))
    assert r == g["barras"]
    assert r["blanco"]["de_mal"] == pytest.approx(0, abs=1e-6)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_ffmpeg_coincide_con_la_biblioteca():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("04_color")
    f = lab.con_ffmpeg()
    assert f["max_dif_bt601"] <= 1 and f["max_dif_bt709"] <= 1
    assert f["max_dif_conversion"] <= 2


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap04-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap04-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap04-p1")),
                            sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_catalogo_y_tarjetas():
    errores = json.loads((REPO / "ia" / "errores" / "cap04.json").read_text())
    assert 6 <= len(errores) <= 10
    for e in errores:
        assert set(e) == {"id", "autoria", "error", "sintoma", "explicacion", "pregunta_tutor"}
    with open(REPO / "ia" / "tarjetas" / "cap04.csv", encoding="utf-8") as f:
        filas = list(csv.reader(f, delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    assert all(len(f) == 2 for f in filas)


def test_calculos_cap04_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap04.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["kr_bt709"] == "0,2126" and d["blanco_10"] == "940"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k not in ("lab_numpy", "lab_ffmpeg"):
            assert not re.search(r"\d\.\d", v), (k, v)
