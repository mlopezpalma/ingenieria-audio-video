"""Pruebas del capítulo 25 (Streaming): latencia, CDN, reproductor
ABR, ejercicios paramétricos, cálculos y laboratorio corto."""
import json
import re
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap25 as E
from ejercicios.comun import rng_de
from libro_av import streaming as S

REPO = Path(__file__).resolve().parents[1]


def test_latencia_y_cdn():
    assert S.latencia_segmentos(6, 3, 1.0, 0.3) == pytest.approx(25.3)
    assert S.latencia_partes(0.5, 3, 1.0, 0.5) == pytest.approx(3.5)
    tot, org = S.trafico_cdn(1000, 4e6, 0.95)
    assert tot == 4e9 and org == pytest.approx(2e8)
    assert S.peticiones_por_s(600, 6) == 200


def test_escalera_apple():
    kbs = [k for _, _, k in S.ESCALERA_APPLE]
    assert kbs == sorted(kbs) and kbs[0] == 145 and kbs[-1] == 7800


def test_traza_reproducible_y_media():
    a = S.traza_red(2000, 3e6, 25)
    assert (a == S.traza_red(2000, 3e6, 25)).all()
    assert a.mean() == pytest.approx(3e6, rel=0.15)


def test_bufer_se_vacia_si_la_red_no_llega():
    # una sola calidad de 2 Mb/s y red constante de 1 Mb/s: parones
    tam = [[4e6] * 30]
    s = S.simular(tam, 2.0, [1e6] * 500, S.abr_tasa())
    assert s.parones_s > 0 and s.cambios == 0
    s = S.simular(tam, 2.0, [3e6] * 500, S.abr_tasa())
    assert s.parones_s == 0


def test_bba_extremos():
    f = S.abr_bufer(6, 14)
    assert f([], 0.0, [1, 2, 3, 4]) == 0
    assert f([], 30.0, [1, 2, 3, 4]) == 3


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("x", f"cap25-{eid}"))
        assert a == E.datos(eid, rng_de("x", f"cap25-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    assert E.resolver("p3", E.LIBRO["p3"])["paron"] == "30,0 s"


def test_calculos_cap25():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos" / "cap25.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    for k, v in d.items():
        assert isinstance(v, str)
        if k != "lab_ffmpeg":
            assert not re.search(r"\d\.\d", v), (k, v)
    lab = json.loads((REPO / "resultados" / "25_escalera_hls.json")
                     .read_text())
    psnr = [c["psnr_y"] for c in lab["calidades"]]
    assert psnr == sorted(psnr)          # más tasa, más calidad


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin FFmpeg")
def test_laboratorio_corto():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("25_escalera_hls")
    r = lab.ejecutar(segundos=2.0)
    c = r["calidades"]
    assert len(c) == 4 and all(len(x["duraciones_s"]) == 1 for x in c)
    assert c[0]["tasa_media_bps"] < c[-1]["tasa_media_bps"]
