"""Pruebas del capítulo 19: sumas de niveles, fundidos, restauración, mezcla descendente, stems y cálculos."""
import json
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest
from scipy import signal

from ejercicios import cap19 as E
from ejercicios.comun import rng_de
from libro_av import postsonido as P
from libro_av import sonoridad as S

REPO = Path(__file__).resolve().parents[1]
FS = 48_000


def test_sumas_de_niveles():
    assert P.suma_niveles([0, 0]) == pytest.approx(10 * np.log10(2))
    assert P.suma_niveles([0, 0], True) == pytest.approx(20 * np.log10(2))
    assert P.suma_niveles([-20, -40]) == pytest.approx(-20 + 10 * np.log10(1.01))


def test_fundidos():
    assert P.nivel_fundido(0.5, "amplitud", True) == pytest.approx(0, abs=1e-9)
    assert P.nivel_fundido(0.5, "amplitud", False) == pytest.approx(-3.0103, abs=1e-3)
    assert P.nivel_fundido(0.5, "potencia", True) == pytest.approx(3.0103, abs=1e-3)
    for t in (0.1, 0.5, 0.9):
        assert P.nivel_fundido(t, "potencia", False) == pytest.approx(0, abs=1e-9)


def test_muesca_quita_50_hz_y_deja_1_khz():
    # una muesca de 1,7 Hz de ancho tarda décimas de segundo en asentarse: se mide en el centro
    t = np.arange(4 * FS) / FS
    x = np.sin(2 * np.pi * 50 * t) + np.sin(2 * np.pi * 1000 * t)
    y = P.quitar_zumbido(x, 50, 1, 30)[FS:3 * FS]
    n = np.arange(len(y))
    a = {f: abs(np.sum(y * np.exp(-2j * np.pi * f * n / FS))) * 2 / len(y) for f in (50, 1000)}
    assert a[1000] == pytest.approx(1, abs=0.01) and 20 * np.log10(a[1000] / a[50]) > 40


def test_clics():
    x = 0.1 * np.sin(2 * np.pi * 200 * np.arange(4800) / FS)
    s = x.copy()
    s[[1000, 3000]] += 0.8
    idx = P.detectar_clics(s)
    assert any(abs(i - 1000) <= 1 for i in idx) and any(abs(i - 3000) <= 1 for i in idx)
    assert np.max(np.abs(P.reparar_clics(s, idx) - x)) < 0.01


def test_sustraccion_espectral_mejora():
    rng = np.random.default_rng(5)
    t = np.arange(2 * FS) / FS
    limpia = 0.3 * np.sin(2 * np.pi * 440 * t) * (t > 0.5)
    sucia = limpia + 0.05 * rng.normal(size=len(t))
    y = P.sustraccion_espectral(sucia, sucia[: FS // 2])
    assert P.snr_db(limpia, y) > P.snr_db(limpia, sucia) + 3


def test_downmix_y_nulo():
    c = np.ones(10)
    lo, ro = P.downmix_51(0 * c, 0 * c, c, 5 * c, 0 * c, 0 * c)
    assert lo[0] == pytest.approx(10 ** (-3 / 20)) and ro[0] == lo[0]   # el LFE no se suma
    a, b = np.random.default_rng(1).normal(size=(2, 100))
    assert P.residuo_nulo_db(a + b, [a, b]) < -250


def test_r128_con_tono():
    # Un seno de 1 kHz de pico −23 dBFS en los dos canales: −3 dB por el valor eficaz, +3 dB por los
    # dos canales y la ponderación K a 1 kHz casi compensa la constante −0,691: unos −23 LUFS.
    x = S.tono(-23.0, 5.0, canales=2)
    assert S.integrada(x) == pytest.approx(-23.0, abs=0.1)


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap19-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap19-{eid}"))
        assert E.resolver(eid, a) and E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap19-p1")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_calculos_cap19_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap19.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["suma_inc"] == "3,01 dB"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_ffmpeg":
            assert not re.search(r"\d\.\d", v), (k, v)


def test_laboratorio():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("19_restauracion_mezcla")
    a, rest = lab.parte_a()
    assert a["snr_final"] > a["snr_clics"] > a["snr_zumbido"] > a["snr_sucia"]
    L = json.loads((REPO / "resultados" / "19_restauracion_mezcla.json").read_text())
    n = L["mezcla"]["normalizada"]
    assert n["integrada"] == pytest.approx(-23.0, abs=0.1) and n["tp"] <= -1.0
    ff = L["mezcla"]["ffmpeg_ebur128"]
    if ff:   # el filtro ebur128 de FFmpeg da lo mismo que libro_av.sonoridad
        assert ff["integrada"] == pytest.approx(n["integrada"], abs=0.2)
