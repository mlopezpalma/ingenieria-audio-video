"""Pruebas del capítulo 16: ST 2110-20/-21, ST 2022-6, ARQ, ejercicios, laboratorio y cálculos."""
import json
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap16 as E
from ejercicios.comun import rng_de
from libro_av import arq as Q
from libro_av import videoip as V

REPO = Path(__file__).resolve().parents[1]


def tiene_srt() -> bool:
    if shutil.which("ffmpeg") is None:
        return False
    r = subprocess.run(["ffmpeg", "-hide_banner", "-protocols"], capture_output=True, text=True)
    return " srt" in r.stdout


def test_pgroups_y_paquetes_de_la_norma():
    assert V.octetos_linea(1920, "4:2:2", 10) == 4800            # 960 pgroups de 5 octetos
    assert V.BPM == 1260 and V.BPM // 5 * 2 == 504                # tabla del anexo de ST 2110-20
    assert V.UDP + V.RTP + V.EXT_SEQ + 2 * V.SRD + V.BPM <= V.LIMITE_UDP
    n, srd = V.paquetes_cuadro(1920, 1080)
    assert n == -(-4800 * 1080 // 1260) and n < srd < n + 1080


def test_tasas_y_comparaciones():
    ip = V.tasa(1920, 1080, 50)
    assert 2.07e9 < ip < 2.3e9 < V.tasa_2022_6(2.97e9)
    assert V.flujos(100e9, ip) == 40


def test_st2110_21():
    n, _ = V.paquetes_cuadro(1920, 1080)
    assert V.trs(50, n) * n == pytest.approx(0.02 * 1080 / 1125)
    assert V.tdrain(50, n) < V.trs(50, n)
    assert V.cmax("N", 50, n) >= 4 and V.cmax("W", 50, n) >= 16
    assert V.vrx_full("W", 50, n) >= 720 and V.vrx_full("N", 50, n) >= 8
    assert V.tro_defecto(50) == pytest.approx(43 / 1125 / 50)


def test_arq_modelo_y_simulacion():
    assert Q.oportunidades(0.04, 0.04) == 0 and Q.oportunidades(0.16, 0.04) == 3
    assert Q.perdida_residual(0.05, 0.04, 0.04) == pytest.approx(0.05)
    s = Q.simular(0.05, 0.08, 0.04, paquetes=40_000)
    assert s["residual"] == pytest.approx(s["aprox"], rel=0.25)
    assert Q.simular(0.05, 0.08, 0.04, paquetes=5000) == Q.simular(0.05, 0.08, 0.04, paquetes=5000)


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap16-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap16-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p3", E.LIBRO["p3"])["k"] == "1"


def test_resultados_guardados():
    a = json.loads((REPO / "resultados" / "16_arq.json").read_text())["arq"]
    assert a["0.05_4"]["residual"] < a["0.05_2"]["residual"] < a["0.05_1"]["residual"]
    b = json.loads((REPO / "resultados" / "16_srt_real.json").read_text())["pruebas"]
    assert b["0.05_4"]["residual"] < b["0.05_1"]["residual"]


@pytest.mark.skipif(not tiene_srt(), reason="sin FFmpeg con SRT")
def test_laboratorio_srt_corto():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("16_srt")
    r = lab.una_prueba(0.0, 0.12, 3.0, 47900)
    assert r["emisor_ok"] and r["originales"] > 20 and r["residual"] == 0


def test_calculos_cap16():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap16.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["linea_1080"] == "4800 B" and d["paq_1080"] == "4115"
    for k, v in d.items():
        assert isinstance(v, str), k
        if k not in ("lab_numpy", "real_ffmpeg", "real_libsrt"):
            assert not re.search(r"\d\.\d", v), (k, v)
