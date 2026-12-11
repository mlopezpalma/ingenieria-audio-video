"""Pruebas del capítulo 21: contraste WCAG, zonas seguras, subtítulos, huecos, ejercicios y cálculos."""
import csv
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap21 as E
from ejercicios.comun import rng_de
from libro_av import accesibilidad as A

REPO = Path(__file__).resolve().parents[1]


def test_contraste_wcag():
    assert A.contraste((255, 255, 255), (0, 0, 0)) == pytest.approx(21.0)
    assert A.contraste((0, 0, 0), (255, 255, 255)) == pytest.approx(21.0)   # simétrico
    assert A.luminancia_relativa((128, 128, 128)) == pytest.approx(0.2158, abs=1e-3)
    assert A.contraste((119, 119, 119), (255, 255, 255)) == pytest.approx(4.48, abs=0.02)


def test_zonas_r95():
    # EBU R 95 v1.1: 3,5 % de 1920 son 67 píxeles (la corrección de 2016)
    assert A.zona_segura(1920, 1080, 0.035)[0] == 67
    assert A.zona_segura(1920, 1080, 0.05) == (96, 54, 1728, 972)


def test_srt_y_conversiones():
    texto = "1\n00:00:01,000 --> 00:00:03,000\nHola,\nmundo.\n\n2\n00:00:03,100 --> 00:00:04,000\nAdiós.\n"
    subs = A.leer_srt(texto)
    assert len(subs) == 2 and subs[0].caracteres == 11 and subs[0].cps == pytest.approx(5.5)
    assert A.a_webvtt(subs).startswith("WEBVTT\n\n00:00:01.000 --> 00:00:03.000")
    raiz = ET.fromstring(A.a_imsc(subs).encode())
    assert len(raiz.findall(".//{http://www.w3.org/ns/ttml}p")) == 2
    reglas = {f["regla"] for f in A.validar(subs)}
    assert "corto" in reglas and "velocidad" not in reglas


def test_huecos():
    fs = 1000
    x = np.ones(10 * fs) * 0.1
    x[3 * fs:6 * fs] = 0
    assert A.huecos(x, fs, min_s=2.0) == [(3.0, 6.0)]
    assert A.palabras_que_caben(3.0, 2.0) == 4


def test_ejercicios():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap21-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap21-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p1", {"tipo": "publico_abierto", "horas": 100})["subtitulado"] == "90,0 h"
    assert E.resolver("p2", E.LIBRO["p2"])["cumple_cps"] == "no"


def test_ia_y_calculos():
    errores = json.loads((REPO / "ia" / "errores" / "cap21.json").read_text())
    assert 6 <= len(errores) <= 10
    filas = list(csv.reader((REPO / "ia" / "tarjetas" / "cap21.csv").open(encoding="utf-8"), delimiter=";"))
    assert filas[0] == ["anverso", "reverso"] and 8 <= len(filas) - 1 <= 15
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap21.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["publico_168"] == "151,2 h"
    for k, v in d.items():
        assert isinstance(v, str) and not re.search(r"\d\.\d", v), (k, v)
