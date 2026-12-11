"""Pruebas del capítulo 3: muestreo, cuantificación, dither, jitter,
formatos, laboratorio, ejercicios, catálogo y cálculos."""
import csv
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap03 as E
from ejercicios.comun import rng_de
from libro_av import audio_digital as D

REPO = Path(__file__).resolve().parents[1]


def test_alias():
    assert D.alias(30_000, 48_000) == 18_000
    assert D.alias(47_000, 48_000) == 1_000
    assert D.alias(10_000, 48_000) == 10_000
    assert D.alias(50_000, 48_000) == 2_000


def test_snr_ideal_y_dither():
    assert D.snr_ideal(16) == pytest.approx(98.09, abs=0.01)
    assert D.snr_ideal(24) == pytest.approx(146.26, abs=0.01)
    assert (D.ruido_cuantificacion_dbfs(16, "tpdf")
            - D.ruido_cuantificacion_dbfs(16)) == pytest.approx(4.77, abs=0.01)


def test_cuantificador_con_seno_grande_sigue_el_modelo():
    n, fs = 2 ** 14, 48_000
    f = D.frecuencia_coherente(997, fs, n)
    x = 0.89 * np.sin(2 * np.pi * f * np.arange(n) / fs)
    m = D.analizar(D.cuantificar(x, 12), x, fs, f)
    assert m["sinad_db"] == pytest.approx(D.snr_ideal(12) - 1, abs=0.5)


def test_tpdf_quita_distorsion_y_modulacion():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("03_dither")
    _, _, r = lab.cuantificaciones(8, -30.0)
    assert r["ninguno"]["armonico_max_dbc"] > r["tpdf"]["armonico_max_dbc"] + 15
    assert r["tpdf"]["modulacion_db"] < 1 < r["rpdf"]["modulacion_db"]


def test_jitter_y_retencion():
    assert D.snr_jitter(20_000, 1e-9) == pytest.approx(78.0, abs=0.05)
    assert D.snr_jitter(1000, D.jitter_maximo(1000, 90)) == pytest.approx(90)
    assert D.caida_retencion(24_000, 48_000) == pytest.approx(-3.92, abs=0.01)
    assert D.ganancia_sobremuestreo(2) == pytest.approx(3.01, abs=0.01)


def test_formatos():
    assert D.duracion_max_wav(48_000, 24, 2) / 3600 == pytest.approx(4.14, abs=0.01)
    assert D.dbu(0.775) == pytest.approx(0)
    assert D.ruido_termico(200, 20_000) == pytest.approx(2.54e-7, rel=0.01)


def test_laboratorio_reproducible_y_guardado():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("03_dither")
    g = json.loads((REPO / "resultados" / "03_dither.json").read_text())
    _, _, r = lab.cuantificaciones()
    assert r["tpdf"]["error_dbfs"] == g["casos"]["tpdf"]["error_dbfs"]
    j = lab.jitter()
    assert abs(j["snr_medida_db"] - j["snr_teorica_db"]) < 0.5
    assert lab.aliasing()["pico_hz"] == pytest.approx(18_000, abs=1)


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap03-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap03-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    distintos = {json.dumps(E.datos("p3", rng_de(f"a{i}", "cap03-p3")),
                            sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_catalogo_y_tarjetas():
    errores = json.loads((REPO / "ia" / "errores" / "cap03.json").read_text())
    assert 6 <= len(errores) <= 10
    for e in errores:
        assert set(e) == {"id", "autoria", "error", "sintoma", "explicacion", "pregunta_tutor"}
    with open(REPO / "ia" / "tarjetas" / "cap03.csv", encoding="utf-8") as f:
        filas = list(csv.reader(f, delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    assert all(len(f) == 2 for f in filas)


def test_calculos_cap03_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap03.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["snr_16"] == "98,1 dB" and d["alias_30_48"] == "18 kHz"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
