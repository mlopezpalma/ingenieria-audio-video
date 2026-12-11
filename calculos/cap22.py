"""Capítulo 22 — cifras de «Producción en directo».

Cuentas con libro_av.directo y libro_av.tasas, resultados del laboratorio (resultados/22_mezclador_virtual.json)
y soluciones de la versión impresa de los ejercicios paramétricos (ejercicios/cap22.py). Imprime un único JSON.
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap22 as E  # noqa: E402
from libro_av import directo as D  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
C_LUZ = 299_792_458.0
r = {}

# --- teoría ----------------------------------------------------------------------
r["cuadro_50"] = con(1000 / 50, "ms", 0)
r["cuadro_25"] = con(1000 / 25, "ms", 0)
r["fibra_us_km"] = con(D.retardo_fibra(1) * 1e6, "µs/km", 2)
r["fibra_600"] = con(D.retardo_fibra(600) * 1e3, "ms", 2)
r["fibra_600_cuadros"] = es(D.retardo_fibra(600) * 50, 2)
r["geo_salto"] = con(2 * 38_000e3 / C_LUZ * 1e3, "ms", 0)
r["geo_cuadros"] = es(2 * 38_000e3 / C_LUZ * 50, 1)
r["lento_3x"] = es(D.factor_lento(150, 50), 0)
r["pasos_150"] = es(math.log2(150 / 50), 2)
r["exp_50"] = con(1000 / (2 * 50), "ms", 0)
r["exp_150"] = con(1000 / (2 * 150), "ms", 2)
act = T.video_activo(1920, 1080, 50, 10, "4:2:2")
r["activo_1080p50"] = tasa(act, 2)
r["xs10"] = tasa(act / 10, 1)

# --- laboratorio -------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "22_mezclador_virtual.json").read_text())
k, c = L["claves"], L["croma"]
r["lab_numpy"] = L["numpy"]
r["lab_ancho"] = es(L["imagen"][0], 0)
r["lab_alto"] = es(L["imagen"][1], 0)
r["lab_px_borde"] = es(k["pixeles_borde"], 0)
r["lab_oscuro_borde"] = con(k["premult_como_recto"]["borde"]["medio"], "códigos", 0)
r["lab_oscuro_borde_max"] = con(k["premult_como_recto"]["borde"]["max_abs"], "códigos", 0)
r["lab_oscuro_int"] = con(k["premult_como_recto"]["interior"]["medio"], "códigos", 0)
r["lab_claro_borde"] = con(k["recto_como_premult"]["borde"]["medio"], "códigos", 0)
r["lab_claro_borde_max"] = con(k["recto_como_premult"]["borde"]["max_abs"], "códigos", 0)
r["lab_claro_int"] = con(k["recto_como_premult"]["interior"]["medio"], "códigos", 0)
r["lab_dist"] = es(c["distancia_figura"], 3)
r["lab_verde_cb"] = es(c["verde_cb"], 3)
r["lab_verde_cr"] = es(c["verde_cr"], 3)
for n in ("estrecha", "ancha", "a_medida"):
    r[f"lab_{n}_r1"] = es(c[n]["r_dentro"], 2)
    r[f"lab_{n}_r2"] = es(c[n]["r_fuera"], 2 if n != "a_medida" else 3)
    for z in ("borde", "interior", "fondo"):
        r[f"lab_{n}_{z}"] = es(c[n][f"err_{z}"], 3)

# --- ejercicios paramétricos (versión impresa) ----------------------------------------
for eid, ej in (("p1", "e5"), ("p2", "e4"), ("p3", "e6"), ("p4", "e1")):
    for kk, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{kk}"] = v
r["e4_fnum"] = "f/" + es(4 / math.sqrt(3), 1)
r["e5_fibra_total"] = con(2 * D.retardo_fibra(600) * 1e3, "ms", 1)
r["lab_oscuro_frac"] = pc(abs(k["premult_como_recto"]["borde"]["medio"]) / 876, 0)
r["lab_reduccion"] = pc(c["a_medida"]["err_borde"] / c["estrecha"]["err_borde"], 0)
# ejemplo 22.3 / ejercicio 6 sin comprimir, para comparar
sin = act * 1.05 * 12
r["e6_sin_total"] = tasa(sin, 1)
r["e6_sin_enlaces"] = es(math.ceil(sin / 9e9), 0)
# 22.2: transiciones
r["e2_fundido_cuadros"] = es(50 * 1.0, 0)
r["e2_px_cuadro"] = con(1920 / (0.8 * 50), "píxeles", 0)
r["e2_fundido_mitad"] = es(0.5 * 0.9 + 0.5 * 0.1, 2)
# 22.3: sincronizador de cuadro
r["e3_max"] = r["cuadro_50"]
r["e3_medio"] = con(1000 / 50 / 2, "ms", 0)
# 22.7: croma con más reflejo verde
spec = importlib.util.spec_from_file_location("lab22", REPO / "laboratorios" / "22_mezclador_virtual.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
img, alfa, verde = lab.plato_croma(np.random.default_rng(22), spill=0.15)
ycc = D.rgb_a_ycbcr709(img)
g = D.rgb_a_ycbcr709(verde)
fig = ycc[alfa >= 0.999].mean(axis=0)
dist = float(np.hypot(fig[1] - g[1], fig[2] - g[2]))
zona_b = (alfa > 0.02) & (alfa < 0.98)
a_vieja = D.clave_croma(ycc, g[1], g[2], 0.03, c["a_medida"]["r_fuera"])
a_nueva = D.clave_croma(ycc, g[1], g[2], 0.03, dist)
r["e7_dist"] = es(dist, 3)
r["e7_err_int_vieja"] = es(float(np.abs(a_vieja - alfa)[alfa >= 0.98].mean()), 3)
r["e7_err_borde_vieja"] = es(float(np.abs(a_vieja - alfa)[zona_b].mean()), 3)
r["e7_err_int_nueva"] = es(float(np.abs(a_nueva - alfa)[alfa >= 0.98].mean()), 3)
r["e7_err_borde_nueva"] = es(float(np.abs(a_nueva - alfa)[zona_b].mean()), 3)
# 22.8: error en el interior de una caja al 90 %
r["e8_formula"] = con(876 * 0.92 * 0.9 * (0.9 - 1), "códigos", 1)
r["e8_alfa_efectiva"] = es(0.9 ** 2, 2)
# 22.9: contribución por satélite frente a fibra
r["e9_geo"] = r["geo_salto"]
r["e9_fibra"] = r["fibra_600"]
r["e9_conversacion"] = con(2 * 2 * 38_000e3 / C_LUZ * 1e3, "ms", 0)
# 22.10: diseño REMI (12 cámaras JPEG XS 10:1, 4 retornos, ST 2022-7)
xs = act / 10 * 1.05
r["e10_flujos"] = es(12 + 4, 0)
r["e10_total"] = tasa(16 * xs, 2)
r["e10_10g"] = es(math.ceil(16 * xs / 9e9), 0)
r["e10_10g_2022"] = es(2 * math.ceil(16 * xs / 9e9), 0)
r["e10_retorno"] = r["e5_vuelta"]
# 22.11: producción en la nube con flujos comprimidos (supuestos del enunciado)
rtt = 0.040
nube = {"codificación H.264 de baja latencia": 0.100, "SRT (4 × RTT)": 4 * rtt, "decodificación y mezcla": 0.060,
        "codificación del programa": 0.100, "SRT de vuelta (4 × RTT)": 4 * rtt}
pres = D.presupuesto(nube)
r["e11_total"] = con(pres["total"] * 1e3, "ms", 0)
r["e11_cuadros"] = es(pres["total"] * 50, 0)
r["e11_srt"] = pc(pres["fraccion"]["SRT (4 × RTT)"] * 2, 0)
# 22.12: servidor de repetición de 8 canales para un partido de 3 h
r["e12_almacen"] = r["e4_almacen"]
r["e12_horas_20tb"] = con(20e12 * 8 / (8 * 600e6) / 3600, "h", 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
