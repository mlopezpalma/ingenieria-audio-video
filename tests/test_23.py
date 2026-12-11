"""Pruebas del capítulo 23: BS.1770 frente a casos analíticos, código de tiempo, publicidad, ejercicios y cálculos."""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap23 as E
from ejercicios.comun import rng_de
from libro_av import continuidad as C

REPO = Path(__file__).resolve().parents[1]
FS = 48_000


def _seno(db, seg=5.0, f=1000.0):
    t = np.arange(int(seg * FS)) / FS
    return 10 ** (db / 20) * np.sin(2 * np.pi * f * t)


def test_seno_1khz():
    s = _seno(-20)
    assert C.integrada(np.stack([s, s], 1)) == pytest.approx(-20.0, abs=0.05)   # estéreo
    assert C.integrada(np.stack([s, 0 * s], 1)) == pytest.approx(-23.0, abs=0.05)
    assert C.pico_verdadero(np.stack([s, s], 1)) == pytest.approx(-20.0, abs=0.05)


def test_ganancia_aditiva_y_puertas():
    rng = np.random.default_rng(1)
    x = 0.05 * rng.standard_normal((5 * FS, 2))
    assert C.integrada(0.5 * x) - C.integrada(x) == pytest.approx(20 * np.log10(0.5), abs=0.01)
    con_silencio = np.vstack([x, 1e-5 * rng.standard_normal((5 * FS, 2))])
    # solo cuentan los bloques de la frontera, que mezclan ruido y silencio
    assert C.integrada(con_silencio) == pytest.approx(C.integrada(x), abs=0.2)
    with pytest.raises(ValueError):
        C.ponderar_k(x, 44_100)


def test_pico_verdadero_entre_muestras():
    # seno a fs/4 con fase de 45°: las muestras valen 0,707 del pico real
    n = np.arange(4800)
    x = np.sin(2 * np.pi * n / 4 + np.pi / 4)
    assert C.pico_muestra(x) == pytest.approx(-3.01, abs=0.02)
    assert C.pico_verdadero(x) == pytest.approx(0.0, abs=0.2)


def test_codigo_de_tiempo_y_publicidad():
    assert C.tc_a_cuadros("00:00:01:00") == 25
    assert C.cuadros_a_tc(C.tc_a_cuadros("23:59:59:24") + 1) == "24:00:00:00"
    with pytest.raises(ValueError):
        C.tc_a_cuadros("00:00:00:25")
    m = C.minutos_publicidad([(23 * 3600 + 58 * 60, 300, "anuncio"), (20 * 3600, 600, "autopromocion")])
    assert m["18-24"]["minutos"] == pytest.approx(2.0) and m["18-24"]["limite"] == 72


def test_ejercicios():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap23-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap23-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p2", E.LIBRO["p2"])["minutos"] == "51,0 min"
    assert E.resolver("p3", E.LIBRO["p3"])["art121"] == "no"


def test_laboratorio_contra_ffmpeg():
    L = json.loads((REPO / "resultados" / "23_sonoridad_pausa.json").read_text())
    for k, v in L["antes"].items():
        if L["ffmpeg_ebur128"].get(k):
            assert v["integrada"] == pytest.approx(L["ffmpeg_ebur128"][k]["integrada"], abs=0.1)
    assert not L["despues"]["anuncio_B"]["cumple_s1"]["corto_plazo"]
    assert not L["despues"]["anuncio_C"]["cumple_s1"]["pico"]


def test_ia_y_calculos():
    errores = json.loads((REPO / "ia" / "errores" / "cap23.json").read_text())
    assert 6 <= len(errores) <= 10
    filas = list(csv.reader((REPO / "ia" / "tarjetas" / "cap23.csv").open(encoding="utf-8"), delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap23.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["seno_mono"] == "−23,0 LUFS"
    for k, v in d.items():
        if k != "lab_ffmpeg":
            assert isinstance(v, str) and not re.search(r"\d\.\d", v), (k, v)
