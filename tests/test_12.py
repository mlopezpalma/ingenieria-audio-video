"""Pruebas del capítulo 12: medidor frente a las señales de EBU Tech 3341 y 3342, pico verdadero,
normalización, ejercicios, catálogo y cálculos."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap12 as E
from ejercicios.comun import rng_de
from libro_av import sonoridad as S

REPO = Path(__file__).resolve().parents[1]


def test_tech3341_tonos():
    assert S.integrada(S.tono(-23, 20)) == pytest.approx(-23.0, abs=0.1)
    assert S.integrada(S.tono(-33, 20)) == pytest.approx(-33.0, abs=0.1)
    m = S.momentanea(S.tono(-23, 5))
    assert np.all(np.abs(m - -23.0) < 0.1)


def test_tech3341_puertas():
    x = np.concatenate([S.tono(l, d) for l, d in ((-72, 10), (-36, 10), (-23, 60), (-36, 10), (-72, 10))])
    assert S.integrada(x) == pytest.approx(-23.0, abs=0.1)


@pytest.mark.parametrize("a,b,esperado", [(-20, -30, 10), (-20, -15, 5), (-40, -20, 20)])
def test_tech3342_lra(a, b, esperado):
    x = np.concatenate([S.tono(a, 20), S.tono(b, 20)])
    assert S.lra(x) == pytest.approx(esperado, abs=1)


def test_filtro_k_997():
    assert float(S.respuesta_k(np.array([997.0]))[0]) == pytest.approx(0.691, abs=0.005)


def test_pico_verdadero_entre_muestras():
    x = S.tono(0, 1, f=12_000, fase=np.pi / 4)
    assert S.pico_muestra(x) == pytest.approx(-3.01, abs=0.01)
    assert S.pico_verdadero(x) == pytest.approx(0.0, abs=0.3)


def test_44k1_remuestrea():
    from scipy.signal import resample_poly
    x = resample_poly(S.tono(-23, 10), 147, 160, axis=0)
    assert S.integrada(x, 44_100) == pytest.approx(-23.0, abs=0.1)


def test_normalizar_con_limitador():
    rng = np.random.default_rng(0)
    x = rng.standard_normal((10 * S.FS, 2)) * 0.01
    x[5 * S.FS: 5 * S.FS + 200] = 0.5            # un golpe
    y, inf = S.normalizar(x, -23.0, -1.0)
    assert inf["limitado"]
    assert S.integrada(y) == pytest.approx(-23.0, abs=0.2)
    assert S.pico_verdadero(y) <= -1.0 + 0.05


def test_ejercicios():
    for eid in E.IDS:
        d = E.datos(eid, rng_de("alumno-1", f"cap12-{eid}"))
        assert d == E.datos(eid, rng_de("alumno-1", f"cap12-{eid}"))
        assert E.enunciado(eid, d) and E.resolver(eid, d)
    ig, _ = E.integrada_tramos([(-72.0, 10), (-36.0, 10), (-23.0, 60), (-36.0, 10), (-72.0, 10)])
    assert ig == pytest.approx(-23.0, abs=1e-9)
    assert E.lra_tramos([(-50.0, 20), (-35.0, 20), (-20.0, 20), (-35.0, 20), (-50.0, 20)]) == pytest.approx(15, abs=1)


def test_laboratorio_coincide_con_ffmpeg():
    lab = json.loads((REPO / "resultados" / "12_sonoridad.json").read_text())
    for d in lab["piezas"].values():
        if d["ffmpeg"]:
            assert d["original"]["i"] == pytest.approx(d["ffmpeg"]["i"], abs=0.1)
            assert d["original"]["tp"] == pytest.approx(d["ffmpeg"]["tp"], abs=0.3)
        assert d["r128"]["i"] == pytest.approx(-23.0, abs=0.2)
        assert d["r128"]["tp"] <= -1.0 + 0.05


def test_catalogo_y_tarjetas():
    err = json.loads((REPO / "ia" / "errores" / "cap12.json").read_text())
    assert 6 <= len(err) <= 10
    filas = (REPO / "ia" / "tarjetas" / "cap12.csv").read_text().strip().splitlines()
    assert 8 <= len(filas) - 1 <= 15 and all(f.count(";") == 1 for f in filas)


def test_calculos_cap12():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap12.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["ej1_estereo"] == "−23,0 LUFS" and d["ej1_mono"] == "−26,0 LUFS"
    for k, v in d.items():
        if k not in ("lab_numpy", "lab_ffmpeg"):
            assert not re.search(r"\d\.\d", v), (k, v)
