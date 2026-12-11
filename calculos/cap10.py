"""Capítulo 10 — cifras de «Mesas y flujo de señal».

Cuentas con libro_av.mesa (niveles, ruido, buses y leyes panorámicas), resultados del laboratorio
(resultados/10_ganancia.json y 10_e6_ganancias.json, que escribe laboratorios/10_ganancia.py)
y soluciones de los ejercicios paramétricos (ejercicios/cap10.py).
Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap10 as E  # noqa: E402
from libro_av import mesa as M  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "10_ganancia.json").read_text())
P6 = json.loads((REPO / "resultados" / "10_e6_ganancias.json").read_text())
r = {}
db = lambda x, d=1: con(x, "dB", d)          # noqa: E731
dbu = lambda x, d=1: con(x, "dBu", d)        # noqa: E731
dbfs = lambda x, d=1: con(x, "dBFS", d)      # noqa: E731

# --- teoría ------------------------------------------------------------------
r["v0dbu"] = con(M.V_DBU, "V", 4)
r["v4dbu"] = con(M.v_dbu(4), "V", 3)
r["dbv_dbu"] = db(M.dbu(1.0), 2)
r["v18dbu"] = con(M.v_dbu(18), "V", 2)
r["v24dbu"] = con(M.v_dbu(24), "V", 2)
r["m10v"] = con(10 ** (-10 / 20), "V", 3)
r["m10v_dbu"] = dbu(M.dbu(10 ** (-10 / 20)))
r["dif_4_m10"] = db(4 - M.dbu(10 ** (-10 / 20)))
r["mic_din_94"] = dbu(M.dbu(M.v_micro(0.002, 94)))
r["mic_con_94"] = dbu(M.dbu(M.v_micro(0.02, 94)))
r["termico"] = dbu(M.ruido_termico_dbu())
r["figura_ruido"] = db(-128 - M.ruido_termico_dbu())
r["bus16"] = db(M.suma_bus(16, False))
r["coh2"] = db(M.suma_bus(2, True), 2)
r["inc2"] = db(M.suma_bus(2, False), 2)
for ley in ("-3", "-4.5", "-6"):
    l_, r_ = M.ley_panoramica(0.0, ley)
    k = ley.replace("-", "").replace(".", "")
    r[f"pan_{k}"] = db(20 * math.log10(l_), 1)
    r[f"pan_{k}_mono"] = db(20 * math.log10(l_ + r_), 1)
    r[f"pan_{k}_pot"] = db(10 * math.log10(l_ ** 2 + r_ ** 2), 1)
r["geo_km"] = con(M.altura_geo() / 1000, "km", 0)
r["geo_salto"] = con(1000 * M.retardo_satelite(1), "ms", 0)
r["geo_eco"] = con(1000 * M.retardo_satelite(2), "ms", 0)
r["cruces_32"] = es(32 * 32, 0)
r["cruces_128"] = es(128 * 128, 0)

# --- laboratorio y ejemplo 10.1 --------------------------------------------------
s = L["supuestos"]
r["lab_numpy"] = L["numpy"]
r["lab_micro"] = dbu(L["nivel_micro_dbu"])
r["lab_ruido_conv"] = dbu(s["dbu_0dbfs"] - s["margen_conv_db"], 0)
for g, c in L["casos"].items():
    m, d = c["medido"], c["diagrama"]
    r[f"lab_{g}_tono"] = dbfs(m["tono_dbfs"])
    r[f"lab_{g}_ruido"] = dbfs(m["ruido_dbfs"])
    r[f"lab_{g}_snr"] = db(m["snr_db"])
    r[f"lab_{g}_thd"] = pc(m["thd_pc"] / 100, 1)
    r[f"lab_{g}_snr_teo"] = db(d[-1]["snr"])
    r[f"lab_{g}_snr_previo"] = db(d[0]["snr"])
    r[f"lab_{g}_snr_ad"] = db(d[1]["snr"])
    r[f"lab_{g}_salida_previo"] = dbu(d[0]["senal"])
    r[f"lab_{g}_margen"] = db(d[1]["margen"])
    r[f"lab_{g}_ruido_previo"] = dbu(d[0]["ruido"])
r["lab_dif_max"] = db(max(abs(c["medido"]["snr_db"] - c["diagrama"][-1]["snr"])
                          for g, c in L["casos"].items() if c["medido"]["thd_pc"] < 1), 1)
r["lab_dif_30_50"] = db(L["casos"]["50"]["medido"]["snr_db"] - L["casos"]["30"]["medido"]["snr_db"])
r["rd24"] = db(6.02 * 24 + 1.76, 0)
r["lab_bus_pierde"] = db(L["casos"]["50"]["diagrama"][1]["snr"] - L["casos"]["50"]["diagrama"][2]["snr"])
for g, c in P6["casos"].items():
    r[f"e6_{g}_snr"] = db(c["medido"]["snr_db"])
    r[f"e6_{g}_margen"] = db(c["diagrama"][1]["margen"])
    r[f"e6_{g}_tono"] = dbfs(c["medido"]["tono_dbfs"])
    r[f"e6_{g}_thd"] = pc(c["medido"]["thd_pc"] / 100, 1)

# --- ejemplo 10.2: el bus de mezcla ------------------------------------------------
r["ej2_coh"] = dbfs(-18 + M.suma_bus(32, True))
r["ej2_inc"] = dbfs(-18 + M.suma_bus(32, False))
r["ej2_bajar"] = db(-18 + M.suma_bus(32, False) + 10)

# --- ejercicios paramétricos ----------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e7")):
    for k, val in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = val
# 10.2: niveles de micrófonos
r["e2_din_120"] = dbu(M.dbu(M.v_micro(0.002, 120)))
r["e2_con_120"] = dbu(M.dbu(M.v_micro(0.02, 120)))
r["e2_con_94"] = r["mic_con_94"]
r["e2_din_94"] = r["mic_din_94"]
# 10.4: ruido térmico con otra resistencia y otro ancho de banda
r["e4_200"] = dbu(M.ruido_termico_dbu(200))
r["e4_10k"] = dbu(M.ruido_termico_dbu(150, 10_000))
# 10.8: matrices
r["e8_cruces"] = es(24 * 16, 0)
# 10.9: latencia de una cadena digital (supuestos del enunciado)
lat = 0.5 + 0.25 + 1.0 + 1.0 + 0.5
r["e9_lat"] = con(lat, "ms", 2)
r["e9_m"] = con(343 * lat / 1000, "m", 2)
r["e9_cuadros"] = es(lat / 20, 2)

print(json.dumps(r, ensure_ascii=False, indent=1))
