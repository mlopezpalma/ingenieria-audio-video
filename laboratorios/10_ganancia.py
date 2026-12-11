"""Laboratorio 10 — la estructura de ganancia de un canal, simulada.

Un micrófono dinámico (2 mV/Pa, supuesto) recoge una voz con picos
que equivalen a un tono de 1 kHz de 100 dB SPL (supuesto). La señal
pasa por un previo (ruido equivalente de entrada −128 dBu en 20 kHz
y recorte a +24 dBu, supuestos), un conversor A/D (0 dBFS = +18 dBu
y 114 dB de margen dinámico, supuestos), un bus que suma el ruido de
otros 15 canales iguales y un conversor D/A como el A/D. Se simula
con NumPy para tres ganancias del previo (30, 50 y 66 dB) y se mide
a la salida el nivel del tono, el ruido en 20 kHz, la relación señal
a ruido y la distorsión. Se compara con el diagrama de niveles
calculado con libro_av.mesa.cadena.

Uso: python laboratorios/10_ganancia.py [--ganancias 30,50,66]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from libro_av import mesa as M  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FS, N = 48_000, 48_000
SUP = {"sens_v_pa": 0.002, "spl_db": 100.0, "ein_dbu": -128.0,
       "recorte_previo_dbu": 24.0, "dbu_0dbfs": 18.0,
       "margen_conv_db": 114.0, "canales_bus": 16, "bits": 24}


def etapas(g):
    """Etapas del canal. El ruido del bus es el de los otros canales,
    que se calcula en diagrama()."""
    s = SUP
    ruido_conv = s["dbu_0dbfs"] - s["margen_conv_db"]
    return [
        {"nombre": "previo", "ganancia": g, "ruido": s["ein_dbu"],
         "recorte": s["recorte_previo_dbu"]},
        {"nombre": "A/D", "ganancia": 0.0, "ruido": ruido_conv,
         "recorte": s["dbu_0dbfs"]},
        {"nombre": "bus", "ganancia": 0.0, "ruido": 0.0,
         "recorte": s["dbu_0dbfs"]},
        {"nombre": "D/A", "ganancia": 0.0, "ruido": ruido_conv,
         "recorte": s["dbu_0dbfs"]}]


def diagrama(g, nivel):
    """Diagrama de niveles; el bus suma el ruido de 15 canales más."""
    e = etapas(g)
    canal = M.cadena(e[:2], nivel)[-1]["ruido"]
    e[2]["ruido"] = canal + 10 * math.log10(SUP["canales_bus"] - 1)
    return M.cadena(e, nivel)


def ruido(rng, dbu_20k):
    """Ruido blanco con ese nivel en 20 kHz (V eficaces)."""
    sigma = M.v_dbu(dbu_20k) * math.sqrt((FS / 2) / 20_000)
    return rng.standard_normal(N) * sigma


def simular(g, rng):
    s = SUP
    t = np.arange(N) / FS
    v = M.v_micro(s["sens_v_pa"], s["spl_db"]) * math.sqrt(2) * \
        np.sin(2 * np.pi * 1000 * t)
    lin = 10 ** (g / 20)
    fe = M.v_dbu(s["dbu_0dbfs"]) * math.sqrt(2)     # V de pico a 0 dBFS
    rp = M.v_dbu(s["recorte_previo_dbu"]) * math.sqrt(2)
    nconv = s["dbu_0dbfs"] - s["margen_conv_db"]
    q = 2.0 ** (1 - s["bits"])

    def canal(senal, rg):
        x = np.clip((senal + ruido(rg, s["ein_dbu"])) * lin, -rp, rp)
        x = np.clip((x + ruido(rg, nconv)) / fe, -1, 1)
        return np.round(x / q) * q                   # 24 bits
    rs = [np.random.default_rng(rng.integers(1 << 32))
          for _ in range(s["canales_bus"])]
    bus = canal(v, rs[0]) + sum(canal(0 * v, r) for r in rs[1:])
    sal = bus + ruido(rng, nconv) / fe               # D/A
    return sal


def medir(y):
    """Nivel del tono, ruido en 20 kHz y THD (armónicos 2 a 10)."""
    w = np.hanning(len(y))
    esp = np.abs(np.fft.rfft(y * w)) * 2 / w.sum()   # amplitud de pico
    f = np.fft.rfftfreq(len(y), 1 / FS)
    k = int(round(1000 * len(y) / FS))
    tono = math.sqrt(sum(esp[k + d] ** 2 for d in (-1, 0, 1)) / 1.5)
    arm = [math.sqrt(sum(esp[n * k + d] ** 2 for d in (-1, 0, 1)) / 1.5)
           for n in range(2, 11)]
    banda = (f > 20) & (f < 20_000)
    mask = np.ones_like(esp, bool)
    for n in range(1, 21):
        mask[max(0, n * k - 3): n * k + 4] = False
    pot_bin = (esp[banda & mask] ** 2 / 2).mean()   # potencia por bin
    nruido = pot_bin * banda.sum() / 1.5            # ventana de Hann
    return {"tono_dbfs": 20 * math.log10(tono),
            "ruido_dbfs": 10 * math.log10(nruido) + 3.01,
            "thd_pc": 100 * math.sqrt(sum(a * a for a in arm)) / tono}


def ejecutar(ganancias=(30.0, 50.0, 66.0), semilla=10):
    rng = np.random.default_rng(semilla)
    nivel = M.dbu(M.v_micro(SUP["sens_v_pa"], SUP["spl_db"]))
    out = {"numpy": np.__version__, "supuestos": SUP,
           "nivel_micro_dbu": nivel, "casos": {}}
    for g in ganancias:
        m = medir(simular(g, rng))
        d = diagrama(g, nivel)
        out["casos"][str(int(g))] = {
            "medido": {**m, "snr_db": m["tono_dbfs"] - m["ruido_dbfs"]},
            "diagrama": d}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ganancias", default="30,50,66")
    a = ap.parse_args()
    gs = tuple(float(x) for x in a.ganancias.split(","))
    r = ejecutar(gs)
    nombre = "10_ganancia.json" if gs == (30.0, 50.0, 66.0) \
        else "10_e6_ganancias.json"
    (REPO / "resultados" / nombre).write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    for g, c in r["casos"].items():
        print(g, {k: round(v, 2) for k, v in c["medido"].items()},
              [(e["etapa"], round(e["senal"], 1), round(e["ruido"], 1),
                round(e["margen"], 1), round(e["snr"], 1))
               for e in c["diagrama"]])
