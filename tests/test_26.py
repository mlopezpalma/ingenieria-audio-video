"""Pruebas del capítulo 26: WER, CER, normalización, SI-SDR,
ejercicios paramétricos y cálculos (el laboratorio con Whisper se
prueba solo con --solo-medir, sin modelos)."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap26 as E
from ejercicios.comun import rng_de
from libro_av import medida_ia as M

REPO = Path(__file__).resolve().parents[1]


def test_wer_sdi():
    a = M.alinear("el gato come pescado".split(),
                  "el pato come mucho pescado".split())
    assert (a["S"], a["D"], a["I"], a["N"]) == (1, 0, 1, 4)
    assert M.wer(["a"], ["a", "b", "c"]) == 2.0      # puede pasar de 1
    assert M.wer("x y".split(), "x y".split()) == 0


def test_numeros_y_normalizacion():
    assert M.num_a_palabras(22) == "veintidós"
    assert M.num_a_palabras(120) == "ciento veinte"
    assert M.num_a_palabras(1500) == "mil quinientos"
    assert M.normalizar("Han caído 40 litros.") == \
        ["han", "caído", "cuarenta", "litros"]
    assert M.normalizar("Árbol", tildes=False) == ["arbol"]


def test_si_sdr_invariante_a_la_escala():
    rng = np.random.default_rng(0)
    s = rng.standard_normal(10_000)
    n = rng.standard_normal(10_000)
    n *= np.sqrt(np.mean(s ** 2) / np.mean(n ** 2)) * 0.1   # 20 dB
    assert M.si_sdr(s, s + n) == pytest.approx(20, abs=0.2)
    assert M.si_sdr(s, 3 * (s + n)) == pytest.approx(
        M.si_sdr(s, s + n), abs=1e-9)


def test_mezclar_da_la_snr():
    rng = np.random.default_rng(1)
    s = rng.standard_normal(20_000)
    r = M.ruido_rosa(20_000)
    x = M.mezclar(s, r, 5.0)
    snr = 10 * np.log10(np.mean(s ** 2) / np.mean((x - s) ** 2))
    assert snr == pytest.approx(5.0, abs=1e-6)


def test_p3_coincide_con_si_sdr_numerica():
    d = E.LIBRO["p3"]
    rng = np.random.default_rng(2)
    s = rng.standard_normal(200_000)
    s /= np.sqrt(np.mean(s ** 2))
    e = rng.standard_normal(200_000)
    si = d["snr_in"] + d["aten"]
    e *= d["g"] * 10 ** (-si / 20) / np.sqrt(np.mean(e ** 2))
    assert M.si_sdr(s, d["g"] * s + e) == pytest.approx(si, abs=0.1)


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("x", f"cap26-{eid}"))
        assert a == E.datos(eid, rng_de("x", f"cap26-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)


def test_calculos_cap26():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos" / "cap26.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["ej1_wer"] == "33 %"
    for k, v in d.items():
        if k != "lab_fw":
            assert not re.search(r"\d\.\d", v), (k, v)


def test_solo_medir(tmp_path):
    (tmp_path / "r.txt").write_text("Han caído cuarenta litros.")
    (tmp_path / "h.txt").write_text("Han caído 40 litro.")
    r = subprocess.run([sys.executable, str(REPO / "laboratorios" /
                                            "26_transcripcion.py"),
                        "--solo-medir", str(tmp_path / "r.txt"),
                        str(tmp_path / "h.txt")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    m = json.loads(r.stdout)
    assert m["S"] == 1 and m["wer"] == 0.25
