"""Capítulo 6 — cifras de «Micrófonos».

Cuentas con libro_av.microfonos, resultados del laboratorio (resultados/06_polar_barrido.json, que escribe
laboratorios/06_polar_barrido.py) y soluciones de la versión impresa de los ejercicios paramétricos
(ejercicios/cap06.py). Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap06 as E  # noqa: E402
from libro_av import microfonos as M  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def db(x, dec=1):
    return con(x, "dB", dec)


# --- diagramas polares de primer orden (tabla 6.1) ---------------------------
SLUG = {"omnidireccional": "omni", "subcardioide": "sub", "cardioide": "card",
        "supercardioide": "super", "hipercardioide": "hiper", "figura de ocho": "ocho"}
for nombre, a in M.PATRONES.items():
    s = SLUG[nombre]
    nulo = M.angulo_nulo(a)
    r[f"pat_{s}_a"] = es(a, 3 if a not in (0, 0.5, 0.7, 1) else 1)
    r[f"pat_{s}_90"] = "nulo" if nulo == 90 else db(float(M.polar_db(90, a, -99)))
    r[f"pat_{s}_180"] = "nulo" if nulo == 180 else db(float(M.polar_db(180, a, -99)))
    r[f"pat_{s}_nulo"] = "—" if nulo is None else es(nulo, 0) + "°"
    r[f"pat_{s}_di"] = db(M.indice_directividad(a))
    r[f"pat_{s}_dist"] = es(M.factor_distancia(a), 2)
    r[f"pat_{s}_ree"] = con(-M.indice_directividad(a), "dB", 1)
r["card_60"] = db(float(M.polar_db(60, 0.5)))

# --- sensibilidad y niveles (ejemplo 6.1 = p1 del libro) ----------------------
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"e1_{k}"] = v
r["pa_94"] = con(M.spl_a_pa(94), "Pa", 2)
r["condensador_mv"] = con(1000 * M.tension_salida(20, 94), "mV", 0)
r["condensador_db"] = db(M.sensibilidad_db(20))
r["rango_ej"] = db(132 - 12, 0)       # supuesto del texto: 132 dB SPL máx., 12 dB(A) de ruido propio
r["rango_bits"] = es((132 - 12) / 6.02, 0)

# --- efecto de proximidad (ejemplo 6.2) ----------------------------------------
r["prox_card_5cm_100"] = db(M.proximidad_db(100, 0.05, 0.5))
r["prox_card_30cm_100"] = db(M.proximidad_db(100, 0.30, 0.5))
r["prox_card_1m_100"] = db(M.proximidad_db(100, 1.0, 0.5))
r["prox_ocho_5cm_100"] = db(M.proximidad_db(100, 0.05, 0.0))
r["prox_card_5cm_1k"] = db(M.proximidad_db(1000, 0.05, 0.5))
r["prox_kr1_5cm"] = con(M.C_AIRE / (2 * math.pi * 0.05), "Hz", 0)

# --- estéreo (ejemplo 6.3) ---------------------------------------------------
for ang in (15, 30, 45, 90):
    r[f"xy_{ang}"] = db(M.xy_diferencia_nivel(ang, 0.5, 90))
    r[f"ortf_dl_{ang}"] = db(M.xy_diferencia_nivel(ang, 0.5, 110))
    r[f"ortf_dt_{ang}"] = con(1e3 * M.diferencia_tiempo(ang, 0.17), "ms", 2)
r["ortf_f_media"] = con(1 / (2 * M.diferencia_tiempo(90, 0.17)), "Hz", 0)
r["ab_dt_90"] = con(1e3 * M.diferencia_tiempo(90, 0.60), "ms", 2)

# --- inalámbricos -------------------------------------------------------------
r["fspl_50m_600"] = db(M.perdidas_espacio_libre(50, 600))
r["fspl_100m_600"] = db(M.perdidas_espacio_libre(100, 600))
r["lambda_600"] = con(100 * M.C_LUZ / 600e6, "cm", 0)
r["lambda4_600"] = con(100 * M.C_LUZ / 600e6 / 4, "cm", 1)
iguales = [606.0 + i for i in range(8)]
r["iguales_conflictos"] = es(len(M.conflictos(iguales, 0.1)), 0)
plan = M.plan_compatible(606.0, 614.0, 8)
r["plan_n"] = es(len(plan), 0)
r["plan_lista"] = "; ".join(E.mhz(f) for f in plan)
r["plan_conflictos"] = es(len(M.conflictos(plan, 0.1)), 0)
r["plan_productos"] = es(len(M.intermodulacion(plan)), 0)

# --- peine y regla 3:1 ---------------------------------------------------------
r["regla31_db"] = db(M.diferencia_nivel_distancias(1, 3))
r["peine_igual_max"] = db(20 * math.log10(2))
r["peine_31_min"] = db(M.peine_profundidad(M.diferencia_nivel_distancias(1, 3))[1])
r["nom_2"] = db(M.nom_db(2))
r["nom_4"] = db(M.nom_db(4))
r["nom_8"] = db(M.nom_db(8))

# --- laboratorio --------------------------------------------------------------
L = json.loads((REPO / "resultados" / "06_polar_barrido.json").read_text())
ang = L["angulos"]
i90, i180 = ang.index(90), ang.index(180)
cv, sv, v1, p2 = L["con_ventana"], L["sin_ventana"], L["ventana_1ms"], L["pared_2ms"]
r["lab_numpy"] = L["numpy"]
r["lab_di_modelo"] = db(L["modelo_di_cardioide"], 2)
r["lab_radio"] = con(1000 * L["radio_capsula_m"], "mm", 0)
r["lab_paso"] = es(ang[1] - ang[0], 0) + "°"
r["lab_n_ang"] = es(len(ang), 0)
for fc in ("500", "1000", "4000", "8000", "16000"):
    r[f"lab_di_{fc}"] = db(cv["di_db"][fc], 2)
    r[f"lab_sin_di_{fc}"] = db(sv["di_db"][fc], 2)
    r[f"lab_90_{fc}"] = db(cv["polar_db"][fc][i90])
    r[f"lab_180_{fc}"] = db(cv["polar_db"][fc][i180], 0)
    r[f"lab_sin_180_{fc}"] = db(sv["polar_db"][fc][i180])
    r[f"lab_sin_90_{fc}"] = db(sv["polar_db"][fc][i90])
    r[f"lab_v1_di_{fc}"] = db(v1["di_db"][fc], 2)
    r[f"lab_p2_di_{fc}"] = db(p2["di_db"][fc], 2)
    r[f"lab_p2_180_{fc}"] = db(p2["polar_db"][fc][i180])
r["lab_teo_90"] = db(float(M.polar_db(90, 0.5)))
r["lab_ka1"] = con(M.C_AIRE / (2 * math.pi * L["radio_capsula_m"]), "Hz", 0)
r["lab_ka_16k"] = es(2 * math.pi * 16000 / M.C_AIRE * L["radio_capsula_m"], 2)
r["lab_gate_3ms"] = con(1 / 0.003, "Hz", 0)
r["lab_gate_1ms"] = con(1 / 0.001, "Hz", 0)
r["lab_refl_m"] = con(M.C_AIRE * L["reflexion"][0], "m", 2)
r["lab_refl_m_2ms"] = con(M.C_AIRE * 0.002, "m", 2)

# --- ejercicios con datos fijos (los paramétricos salen de ejercicios/cap06.py) --
for eid, ej in (("p2", "e5"), ("p3", "e8"), ("p4", "e9")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 6.3: ORTF a 90° y 30° (ya arriba) y AB a 60 cm
# 6.6: par MS con M cardioide y S con ganancia 1 y 0,5
import numpy as np  # noqa: E402
th = np.arange(-180, 180.5, 0.5)
for g, s in ((1.0, "g1"), (0.5, "g05")):
    lft, _ = M.ms_a_lr(th, 0.5, g)
    for a_ in (0, 90, -90):
        val = float(M.ms_a_lr(a_, 0.5, g)[0])
        r[f"e6_{s}_L{a_ if a_ >= 0 else 'm90'}"] = es(val, 2)
    r[f"e6_{s}_max"] = es(float(th[np.argmax(lft)]), 0) + "°"
    lm90 = abs(float(M.ms_a_lr(-90, 0.5, g)[0]))
    r[f"e6_{s}_trasero"] = ("nulo" if lm90 < 1e-9 else
                            db(20 * math.log10(lm90 / float(np.max(lft)))))
# 6.10: mesa redonda con cuatro hipercardioides
fuga = M.diferencia_nivel_distancias(1.0, 0.3) + float(M.polar_db(60, 0.25))
r["e10_dist"] = db(M.diferencia_nivel_distancias(0.3, 1.0))
r["e10_polar60"] = db(float(M.polar_db(60, 0.25)))
r["e10_fuga"] = db(fuga)
r["e10_nom"] = db(M.nom_db(4))
r["e10_fuga_card"] = db(M.diferencia_nivel_distancias(1.0, 0.3) + float(M.polar_db(60, 0.5)))

print(json.dumps(r, ensure_ascii=False, indent=1))
