"""Pruebas del capítulo 15: paquetes AES67 y ST 2110-30, PTP, ejercicios, laboratorio y cálculos."""
import json
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap15 as E
from ejercicios.comun import rng_de
from libro_av import aoip as A
from libro_av import ptp as P

REPO = Path(__file__).resolve().parents[1]


def test_paquetes_de_las_normas():
    assert A.muestras_paquete(48_000, 1e-3) == 48
    assert A.muestras_paquete(48_000, 125e-6) == 6
    assert A.carga(48_000, 1e-3, 8) == 1152
    assert A.udp(48_000, 1e-3, 8) <= A.LIMITE_UDP          # nivel A cabe
    assert A.udp(48_000, 125e-6, 64) <= A.LIMITE_UDP       # nivel C cabe
    for nivel, (fs, t, ch) in A.NIVELES.items():
        assert A.udp(fs, t, ch) <= A.LIMITE_UDP, nivel
    assert A.trama(48_000, 1e-3, 2, cable=True) == 288 + 78
    with pytest.raises(ValueError):
        A.muestras_paquete(44_100, 1e-3 / 3)


def test_tasa_y_eficiencia():
    r = A.tasa_flujo(48_000, 1e-3, 8)
    assert r == pytest.approx((1152 + 78) * 8 * 1000)
    assert A.eficiencia(48_000, 1e-3, 8) > A.eficiencia(48_000, 125e-6, 8)
    # 8 canales a 1 ms y 64 a 125 µs llenan igual el paquete
    assert 8 * A.tasa_flujo(48_000, 1e-3, 8) == pytest.approx(A.tasa_flujo(48_000, 125e-6, 64))


def test_mac_multidifusion():
    assert A.multicast_mac("239.1.2.3") == A.multicast_mac("224.129.2.3") == "01:00:5e:01:02:03"
    with pytest.raises(ValueError):
        A.multicast_mac("192.168.1.1")


def test_sdp_y_rtp():
    s = A.sdp("x", "239.69.1.15", 5004, 2)
    assert "a=rtpmap:97 L24/48000/2" in s and "a=ptime:1" in s and "ts-refclk:ptp=IEEE1588-2008" in s
    p = A.paquete_rtp(1, 48, 7, A.l24([-1, 1]))
    assert p[0] == 0x80 and len(p) == 12 + 6 and p[12:15] == b"\xff\xff\xff"


def test_ptp_offset_y_asimetria():
    th, d1, d2 = 38.8e-6, 20e-6, 20e-6
    t1, t3 = 0.0, 300e-6
    o, d = P.offset_retardo(t1, t1 + d1 + th, t3, t3 - th + d2)
    assert o == pytest.approx(th) and d == pytest.approx(20e-6)
    o, _ = P.offset_retardo(t1, t1 + 21e-6 + th, t3, t3 - th + 19e-6)
    assert o - th == pytest.approx(P.error_asimetria(21e-6, 19e-6))
    assert P.intervalo(-3) == 0.125


def test_ptp_simulado_reproducible_y_ordenado():
    a = P.simular(segundos=40, saltos=4, carga=0.6)[1]
    b = P.simular(segundos=40, saltos=4, carga=0.6)[1]
    assert (a == b).all()
    r = {}
    for k, kw in (("sin", dict(saltos=4, carga=0.6)), ("tc", dict(saltos=4, carga=0.6, reloj_transparente=True))):
        t, th, _ = P.simular(segundos=120, **kw)
        r[k] = P.resumen(th, t, 60)["rms_s"]
    assert r["tc"] < r["sin"] / 50
    t, th, _ = P.simular(segundos=120, reloj_transparente=True, asimetria=2e-6)
    assert P.resumen(th, t, 60)["media_s"] == pytest.approx(-1e-6, abs=5e-8)


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap15-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap15-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    r = E.resolver("p2", E.LIBRO["p2"])
    assert r["desfase"] == "38,80 µs" and r["retardo"] == "13,50 µs"


def test_laboratorio_partes_deterministas():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("15_ptp_aoip")
    b = lab.parte_b()
    assert b["muestras_ok"] and b["bytes_rtp"] == 300
    guardado = json.loads((REPO / "resultados" / "15_ptp_aoip.json").read_text())
    assert guardado["ptp"]["A2"]["rms_s"] > guardado["ptp"]["A1"]["rms_s"] > guardado["ptp"]["A3"]["rms_s"]


def test_calculos_cap15():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap15.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["muestras_1ms"] == "48" and d["cab_total"] == "78 B"
    for k, v in d.items():
        assert isinstance(v, str), k
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
