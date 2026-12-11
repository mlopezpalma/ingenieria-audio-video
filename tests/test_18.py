"""Pruebas del capítulo 18: código de tiempo, EDL, conformado, almacenamiento, sincronización y cálculos."""
import json
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap18 as E
from ejercicios.comun import rng_de
from libro_av import medios as M

REPO = Path(__file__).resolve().parents[1]


def test_drop_frame_st12():
    # una hora de 29,97 con cuadros saltados: 107 892 cuadros (≈ 3600 · 30/1,001)
    assert M.tc_a_cuadros("01:00:00;00", 30, True) == 107_892
    assert M.tc_a_cuadros("00:10:00;00", 30, True) == 17_982
    # tras 00:00:59;29 viene 00:01:00;02 (se saltan los números 00 y 01)
    n = M.tc_a_cuadros("00:00:59;29", 30, True)
    assert M.cuadros_a_tc(n + 1, 30, True) == "00:01:00;02"
    for n in (0, 1799, 1800, 17_981, 17_982, 107_891, 250_000):
        assert M.tc_a_cuadros(M.cuadros_a_tc(n, 30, True), 30, True) == n


def test_tc_sin_saltos():
    assert M.tc_a_cuadros("00:00:01:00", 25) == 25
    assert M.cuadros_a_tc(25 * 3600, 25) == "01:00:00:00"
    assert M.deriva_ndf(1) == pytest.approx(3.6, abs=0.01)


def test_edl_ejemplo():
    ev = M.leer_edl((REPO / "datos" / "18_programa.edl").read_text())
    assert len(ev) == 5 and ev[1].fuente == "CAM_B"
    for e in ev:   # cada evento dura lo mismo en la fuente y en la grabación
        assert (M.tc_a_cuadros(e.salida_f, 25) - M.tc_a_cuadros(e.entrada_f, 25)
                == M.tc_a_cuadros(e.salida_g, 25) - M.tc_a_cuadros(e.entrada_g, 25))
    assert M.duracion_edl(ev, 25) == 1217
    assert M.huecos_edl(ev, 25) == []
    c = M.conformado(ev, 25, 25)
    assert c["CAM_A"] == 262 + 425          # los eventos 3 y 5 se solapan con los márgenes


def test_almacenamiento_y_cintas():
    assert M.flujos_simultaneos(1, 1, 8e6, 0) == 1e6
    n, h = M.cintas(36e12, "LTO-9", 2)
    assert n == 4 and h == pytest.approx(25, rel=1e-6)


def test_correlacion():
    x = np.random.default_rng(0).normal(size=4800)
    y = np.concatenate((np.zeros(123), x))[:4800]
    assert M.desfase_correlacion(x, y, 48_000) * 48_000 == pytest.approx(123)
    assert M.desfase_correlacion(y, x, 48_000) * 48_000 == pytest.approx(-123)


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap18-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap18-{eid}"))
        assert E.resolver(eid, a) and E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p1", rng_de(f"a{i}", "cap18-p1")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_calculos_cap18_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap18.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["df_hora"] == "107 892"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_ffmpeg":
            assert not re.search(r"\d\.\d", v), (k, v)


def test_sincro_del_laboratorio():
    L = json.loads((REPO / "resultados" / "18_proxies_sincro.json").read_text())
    assert abs(L["sincro"]["error_muestras"]) < 48     # menos de 1 ms
    F = json.loads((REPO / "resultados" / "18_e7_filtro.json").read_text())
    for v in F.values():   # el error es el retardo de grupo del filtro
        assert abs(v["error_muestras"] - v["retardo_grupo_500hz_muestras"]) < 3


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_laboratorio_corto():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("18_proxies_sincro")
    r = lab.parte_a(0.2)
    shutil.rmtree(lab.CACHE)
    assert r["h264_intra_540"]["bit_rate"] < r["prores_proxy_540"]["bit_rate"] < r["master_hq"]["bit_rate"]


def test_diagnostico_parte5():
    import math
    banco = json.loads((REPO / "ia" / "diagnostico" / "parte5.json").read_text())
    for p in banco["preguntas"]:
        assert p["clave"] in p["opciones"]
        if p["comprobar"]:
            valor = eval(p["comprobar"], {"log10": math.log10})
            texto = p["opciones"][p["clave"]]
            num = float(re.search(r"\d[\d ]*(?:,\d+)?", texto).group(0).replace(" ", "").replace(",", "."))
            assert valor == pytest.approx(num, rel=0.05), p["id"]
    diag = import_module("ia.diagnostico")
    claves = [p["clave"] for p in banco["preguntas"]]
    assert diag.corregir(banco, claves)["itinerario"] == "ampliacion"
    assert diag.corregir(banco, ["x"] * len(claves))["itinerario"] == "refuerzo"
