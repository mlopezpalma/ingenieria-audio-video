"""Pruebas del capítulo 27: control de calidad, ejercicios, cálculos
y laboratorio (se salta sin FFmpeg)."""
import json
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap27 as E
from ejercicios.comun import rng_de
from libro_av import qc

REPO = Path(__file__).resolve().parents[1]
ESP = json.loads((REPO / "laboratorios" / "27_especificacion.json")
                 .read_text())


def medidas(**cambios):
    m = {"formato": "mov,mp4,m4a,3gp,3g2,mj2",
         "video": {"codec": "prores", "perfil": "HQ", "ancho": 1920,
                   "alto": 1080, "fps": "25/1", "pix_fmt": "yuv422p10le"},
         "audio": {"codec": "pcm_s24le", "fs": 48000, "canales": 2},
         "sonoridad": {"I": -23.0, "TP": -3.0, "I_python": -23.05},
         "negro_inicial_s": 0.0}
    for k, v in cambios.items():
        m[k] = v
    return m


def test_entrega_buena_se_acepta():
    p = qc.comprobar(medidas(), ESP)
    assert all(x.ok for x in p)
    assert "ACEPTADA" in qc.informe("x", p)


def test_tolerancias_de_r128():
    s = {"I": -22.4, "TP": -3.0, "I_python": -22.4}
    assert not next(x for x in qc.comprobar(medidas(sonoridad=s), ESP)
                    if x.id == "L1").ok
    s = {"I": -23.15, "TP": -0.9, "I_python": -23.15}
    p = {x.id: x.ok for x in qc.comprobar(medidas(sonoridad=s), ESP)}
    assert p["L1"] and not p["L2"]


def test_cadencia_ntsc():
    assert qc.cadencia("30000/1001") == pytest.approx(29.97, abs=1e-2)
    v = medidas()["video"] | {"fps": "30000/1001"}
    assert "RECHAZADA" in qc.informe("x", qc.comprobar(
        medidas(video=v), ESP))


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("x", f"cap27-{eid}"))
        assert a == E.datos(eid, rng_de("x", f"cap27-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p1", E.LIBRO["p1"])["v"] == "56,0 m³"


def test_calculos_cap27():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos" / "cap27.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    for k, v in d.items():
        if k != "lab_ffmpeg":
            assert not re.search(r"\d\.\d", v), (k, v)
    q = json.loads((REPO / "resultados" / "27_control_calidad.json")
                   .read_text())
    assert q["v1"]["fallos"] and not q["v2"]["fallos"]


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_laboratorio(monkeypatch):
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("27_control_calidad")
    monkeypatch.setattr(lab, "SEG", 1)
    r = lab.ejecutar()
    assert {"V4", "A1", "L1"} <= set(r["v1"]["fallos"])
