"""Pruebas del capítulo 14: código de tiempo (ST 12-1), LTC, SDI, ejercicios, diagnóstico y cálculos."""
import json
import math
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pytest

from ejercicios import cap14 as E
from ejercicios.comun import rng_de
from libro_av import codigo_tiempo as C
from libro_av import tasas as T

REPO = Path(__file__).resolve().parents[1]


def test_cuadro_perdido_regla_de_la_norma():
    # al pasar de 00:00:59;29 se salta a 00:01:00;02; en el minuto 10 no se salta
    n = C.a_cuadros(0, 0, 59, 29, 30, True)
    assert C.de_cuadros(n + 1, 30, True) == (0, 1, 0, 2)
    n = C.a_cuadros(0, 9, 59, 29, 30, True)
    assert C.de_cuadros(n + 1, 30, True) == (0, 10, 0, 0)
    assert C.a_cuadros(0, 10, 0, 0, 30, True) == 17982
    assert C.a_cuadros(1, 0, 0, 0, 30, True) == 107892       # 108 números omitidos por hora
    for k in range(0, 2_589_408, 997):          # un día en drop frame
        assert C.a_cuadros(*C.de_cuadros(k, 30, True), base=30, drop=True) == k
    with pytest.raises(ValueError):
        C.a_cuadros(0, 0, 0, 0, 25, True)


def test_palabra_ltc():
    b = C.palabra_ltc(12, 34, 56, 21)
    assert len(b) == 80 and b[64:80] == [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1]
    assert C.leer_palabra(b) == {"h": 12, "m": 34, "s": 56, "f": 21, "drop": False}
    assert b.count(0) % 2 == 0            # corrección de polaridad: número par de ceros
    assert C.palabra_ltc(1, 2, 3, 4, drop=True)[10] == 1


def test_bifase_sin_continua_y_lectura():
    x = C.generar_ltc(C.a_cuadros(10, 0, 0, 0), 20)
    assert abs(x.mean()) < 0.05
    leidas = C.decodificar(-C.subida(x, 48_000))           # polaridad invertida
    assert len(leidas) >= 18 and leidas[1]["f"] == leidas[0]["f"] + 1
    x = C.generar_ltc(C.a_cuadros(0, 0, 59, 25, 30, True), 10, fps=30 / 1.001, base=30, drop=True)
    assert any(d["m"] == 1 and d["f"] == 2 for d in C.decodificar(x))


def test_tasas_sdi_y_muestras_por_cuadro():
    for base, n in E.MUESTRAS_LINEA.items():
        assert n * base in (66_000, 132_000)
    assert T.sdi_trama(2750, 1125, 24) == pytest.approx(1.485e9)
    assert E.resolver("p3", {"fs": 48_000, "fps": "29,97"})["muestras_seq"] == "8008"
    assert E.resolver("p2", {"alto": 2160, "fps": 50, "entrelazado": False})["interfaz"] == "12G-SDI"
    assert E.resolver("p2", {"alto": 1080, "fps": 25, "entrelazado": True})["interfaz"] == "HD-SDI"


def test_ejercicios_reproducibles():
    for eid in E.IDS:
        a = E.datos(eid, rng_de("alumno-1", f"cap14-{eid}"))
        assert a == E.datos(eid, rng_de("alumno-1", f"cap14-{eid}"))
        assert E.enunciado(eid, a) and E.resolver(eid, a)
    for i in range(50):           # los códigos sorteados existen en drop frame
        d = E.datos("p1", rng_de(f"a{i}", "cap14-p1"))
        n = C.a_cuadros(*d["tc"], base=30, drop=True)
        assert C.de_cuadros(n, 30, True) == d["tc"]


def test_diagnostico_parte4():
    banco = json.loads((REPO / "ia" / "diagnostico" / "parte4.json").read_text())
    assert 8 <= len(banco["preguntas"]) <= 12
    for p in banco["preguntas"]:
        assert p["clave"] in p["opciones"]
        if p["comprobar"]:
            valor = eval(p["comprobar"], {"log10": math.log10})
            texto = p["opciones"][p["clave"]]
            num = float(re.search(r"\d[\d ]*(?:,\d+)?", texto).group(0).replace(" ", "").replace(",", "."))
            assert valor == pytest.approx(num, rel=0.01), p["id"]
    diag = import_module("ia.diagnostico")
    assert diag.corregir(banco, [p["clave"] for p in banco["preguntas"]])["itinerario"] == "ampliacion"


def test_laboratorio_corto_y_guardado():
    sys.path.insert(0, str(REPO / "laboratorios"))
    lab = import_module("14_ltc")
    r = lab.barrido_ruido(20)
    assert r["20"]["fraccion"] == 1.0
    g = json.loads((REPO / "resultados" / "14_ltc.json").read_text())
    assert g["ruido_filtrado"]["10"]["fraccion"] >= g["ruido"]["10"]["fraccion"]
    assert g["drop_frame"]["leidas"][10] == "00:01:00;02"


def test_calculos_cap14():
    r = subprocess.run([sys.executable, "-I", str(REPO / "calculos" / "cap14.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["aes3_48"] == "3,072 Mb/s" and d["apc_2997_n"] == "8008" and d["df_hora"] == "108"
    for k, v in d.items():
        assert isinstance(v, str), k
        if k != "lab_numpy":
            assert not re.search(r"\d\.\d", v), (k, v)
