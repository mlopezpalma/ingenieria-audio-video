"""Pruebas del capítulo 1: tasas de las normas, formato, ejercicios paramétricos, diagnóstico y cálculos."""
import json
import math
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap01 as E
from ejercicios.comun import rng_de
from libro_av import tasas as T
from libro_av.formato import bytes_, es, tasa

REPO = Path(__file__).resolve().parents[1]


def test_tasas_de_las_normas():
    assert T.sdi_trama(2640, 1125, 25) == pytest.approx(1.485e9)      # HD-SDI, ST 292-1
    assert T.sdi_trama(2200, 1125, 30) == pytest.approx(1.485e9)
    assert T.sdi_trama(2640, 1125, 50) == pytest.approx(2.97e9)       # 3G-SDI, ST 424
    assert 4 * T.sdi_trama(2640, 1125, 50) == pytest.approx(11.88e9)  # 12G-SDI, ST 2082-1
    assert T.aes3(48_000) == 3_072_000
    assert T.madi(48_000, 64) < 100e6 < T.MADI_LINEA
    assert T.pcm(48_000, 24, 2) == 2_304_000
    assert T.video_activo(1920, 1080, 50, 10, "4:2:2") == pytest.approx(2.0736e9)


def test_v210_coincide_con_ffmpeg():
    # 1920 px → 40 bloques de 48 px de 128 bytes por línea: 5120 bytes (lo que mide ffprobe en el laboratorio)
    assert T.v210_bytes_cuadro(1920, 1080) == 5120 * 1080
    lab = json.loads((REPO / "resultados" / "01_cadena.json").read_text())
    assert lab["master"]["video"]["bit_rate"] == T.v210_bytes_cuadro(1920, 1080) * 8 * 50


def test_formato_espanol():
    assert es(2304, 0) == "2304"
    assert es(12345.678, 2) == "12 345,68"
    assert es(-0.5, 1) == "−0,5"
    assert tasa(2.97e9) == "2,97 Gb/s"
    assert bytes_(933.12e9, 0) == "933 GB"


def test_ejercicios_reproducibles_y_distintos():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap01-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap01-{eid}"))
        E.resolver(eid, a)
        assert E.enunciado(eid, a)
    distintos = {json.dumps(E.datos("p2", rng_de(f"a{i}", "cap01-p2")), sort_keys=True) for i in range(40)}
    assert len(distintos) > 10


def test_ejercicio_madi_cuenta_subtramas():
    r = E.resolver("p1", {"canales": 65, "fs": 48_000, "bits": 16, "horas": 1.0})
    assert r["enlaces"] == "2"


def test_latencia_libro():
    r = E.resolver("p4", E.LIBRO["p4"])
    assert r["total"] == "25,1 s"   # 2/50 + 0,8 + 0,3 + 6·4


def test_diagnostico_clave_coherente():
    banco = json.loads((REPO / "ia" / "diagnostico" / "parte1.json").read_text())
    for p in banco["preguntas"]:
        assert p["clave"] in p["opciones"]
        if p["comprobar"]:
            valor = eval(p["comprobar"], {"log10": math.log10, "pi": math.pi, "len": len, "__import__": __import__})
            texto = p["opciones"][p["clave"]]
            num = float(re.search(r"[\d ]+(?:,\d+)?", texto).group(0).replace(" ", "").replace(",", "."))
            escala = 1e3 if "kHz" in texto or ("kHz" not in texto and valor > 1000 and num < 1000) else 1
            assert valor == pytest.approx(num * escala, rel=0.05), p["id"]
    diag = import_module("ia.diagnostico")
    claves = [p["clave"] for p in banco["preguntas"]]
    assert diag.corregir(banco, claves)["itinerario"] == "ampliacion"
    assert diag.corregir(banco, ["x"] * len(claves))["itinerario"] == "refuerzo"


def test_calculos_cap01_json_formateado():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap01.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["sdi_3g"] == "2,97 Gb/s" and d["aes3_48"] == "3,072 Mb/s"
    for k, v in d.items():
        assert isinstance(v, str), (k, v)
        if k != "lab_ffmpeg":   # un número de versión lleva puntos
            assert not re.search(r"\d\.\d", v), (k, v)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_laboratorio_corto():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("01_cadena_ffmpeg")
    r = lab.ejecutar(segundos=0.2)
    assert r["master"]["video"]["codec"] == "v210"
    assert r["h264"]["video"]["bit_rate"] < r["prores_hq"]["video"]["bit_rate"] < r["master"]["video"]["bit_rate"]
    assert r["psnr_prores"]["y"] > r["psnr_h264"]["y"] > 30
