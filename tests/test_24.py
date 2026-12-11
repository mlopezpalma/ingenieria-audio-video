"""Pruebas del capítulo 24: tasas frente a las tablas de las normas, ejercicios, laboratorio y cálculos."""
import csv
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios import cap24 as E
from ejercicios.comun import rng_de
from libro_av import transmision as T

REPO = Path(__file__).resolve().parents[1]


def test_dvbt_tabla17():
    # EN 300 744 V1.6.2, tabla 17 (Mb/s)
    assert T.dvbt_tasa("64-QAM", 2 / 3, 1 / 4) / 1e6 == pytest.approx(19.91, abs=0.005)
    assert T.dvbt_tasa("64-QAM", 2 / 3, 1 / 32) / 1e6 == pytest.approx(24.13, abs=0.005)
    assert T.dvbt_tasa("QPSK", 1 / 2, 1 / 4) / 1e6 == pytest.approx(4.98, abs=0.005)
    assert T.dvbt_tasa("16-QAM", 3 / 4, 1 / 8, "2k") / 1e6 == pytest.approx(16.59, abs=0.005)


def test_dvbs2_tabla13():
    # EN 302 307-1 V1.4.1, tabla 13 (eficiencia espectral sin pilotos)
    assert T.dvbs2_eficiencia("QPSK", "1/2") == pytest.approx(0.988858, abs=1e-6)
    assert T.dvbs2_eficiencia("8PSK", "2/3") == pytest.approx(1.980636, abs=1e-6)
    assert T.dvbs2_eficiencia("16APSK", "3/4") == pytest.approx(2.966728, abs=1e-6)
    assert T.dvbs2_eficiencia("8PSK", "2/3", pilotos=True) < T.dvbs2_eficiencia("8PSK", "2/3")


def test_dab_y_fm():
    assert T.dab_bruta() == pytest.approx(2.304e6)
    assert T.dab_cu(72, "3-A") == 54 and T.dab_cu(8, "1-A") == 12
    with pytest.raises(ValueError):
        T.dab_cu(70)
    assert T.carson(75e3, 15e3) == 180e3
    assert T.preenfasis_db(1 / (2 * 3.141592653589793 * 50e-6)) == pytest.approx(3.0103, abs=1e-3)


def test_fisica_enlace():
    assert T.distancia_sfn(224e-6) == pytest.approx(67.15e3, rel=1e-3)
    # la pérdida crece 6,02 dB al doblar la distancia
    assert T.perdida_espacio_libre(2e3, 1e9) - T.perdida_espacio_libre(1e3, 1e9) == pytest.approx(6.0206, abs=1e-3)
    assert T.ruido_dbm(1.0, 0.0) == pytest.approx(-173.98, abs=0.01)


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap24-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap24-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p1", E.LIBRO["p1"])["tasa"] == "19,91 Mb/s"
    assert E.resolver("p4", {"kbps": 72, "prot": "3-A"})["servicios"] == "16"


def test_laboratorio_fisica():
    spec = importlib.util.spec_from_file_location("lab24", REPO / "laboratorios" / "24_ofdm.py")
    lab = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lab)
    mer, ber, *_ = lab.simular(25.0, None, 8)
    assert mer == pytest.approx(25.0, abs=0.2)               # con ruido solo, MER = C/N
    dentro, _, *_ = lab.simular(40.0, (0.5, 200), 8)
    fuera, ber_f, *_ = lab.simular(40.0, (0.5, 700), 8)
    assert dentro > 35 and fuera < 20 and ber_f > 0.01
    r = json.loads((REPO / "resultados" / "24_ofdm.json").read_text())
    for p in r["awgn"]:
        if p["ber_teorica"] > 1e-3:
            assert p["ber"] == pytest.approx(p["ber_teorica"], rel=0.15)


def test_ia_y_calculos():
    errores = json.loads((REPO / "ia" / "errores" / "cap24.json").read_text())
    assert 6 <= len(errores) <= 10 and all({"id", "error", "sintoma", "explicacion", "pregunta_tutor"} <= set(e) for e in errores)
    filas = list(csv.reader((REPO / "ia" / "tarjetas" / "cap24.csv").open(encoding="utf-8"), delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap24.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["dvbt_19"] == "19,91 Mb/s" and d["t2_40"] == "40,21 Mb/s"
    for k, v in d.items():
        if k != "lab_numpy":
            assert isinstance(v, str) and not re.search(r"\d\.\d", v), (k, v)
