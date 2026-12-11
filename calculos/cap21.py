"""Capítulo 21 — cifras de «Gráficos, subtítulos y accesibilidad».

Cuentas con libro_av.accesibilidad (Ley 13/2022, WCAG 2.2, EBU R 95 y los límites de lectura de referencia),
resultados del laboratorio (resultados/21_subtitulos.json) y soluciones de la versión impresa de los ejercicios
paramétricos (ejercicios/cap21.py). Imprime un único JSON.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap21 as E  # noqa: E402
from libro_av import accesibilidad as A  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- obligaciones (Ley 13/2022) ---------------------------------------------------
r["publico_168"] = con(0.90 * 168, "h", 1)
r["privado_168"] = con(0.80 * 168, "h", 1)
r["publico_ls_frac"] = pc(15 / 168, 1)

# --- zonas seguras y contraste ---------------------------------------------------------
g = A.zona_segura(3840, 2160, 0.05)
r["uhd_graf_x"] = es(g[0], 0)
r["uhd_graf_y"] = es(g[1], 0)
r["contraste_max"] = es(A.contraste((255, 255, 255), (0, 0, 0)), 0) + ":1"
r["l_gris"] = es(A.luminancia_relativa((128, 128, 128)), 3)
r["l_gris_lineal"] = es(128 / 255, 3)

# --- laboratorio -------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "21_subtitulos.json").read_text())
fr = L["fallos_por_regla"]
r["lab_n"] = es(L["subtitulos"], 0)
r["lab_con_fallos"] = es(L["subtitulos_con_fallos"], 0)
r["lab_velocidad"] = es(fr.get("velocidad", 0), 0)
r["lab_longitud"] = es(fr.get("longitud", 0), 0)
r["lab_lineas"] = es(fr.get("lineas", 0), 0)
r["lab_corto"] = es(fr.get("corto", 0), 0)
r["lab_largo"] = es(fr.get("largo", 0), 0)
r["lab_hueco"] = es(fr.get("hueco", 0), 0)
r["lab_cps_max"] = con(max(L["cps"]), "caracteres/s", 1)
r["lab_cps_medio"] = con(L["cps_medio"], "caracteres/s", 1)
r["lab_cps_min"] = con(min(L["cps"]), "caracteres/s", 1)
r["lab_imsc_p"] = es(L["imsc_parrafos"], 0)
r["lab_vtt_bytes"] = es(L["vtt_bytes"], 0) + " bytes"
for k, v in L["contraste"].items():
    r[f"lab_c_{k}"] = es(v, 2) + ":1"
r["lab_opacidad"] = pc(L["opacidad_caja"], 0)
r["lab_palabras_s"] = es(L["palabras_s"], 1)
r["lab_n_huecos"] = es(len(L["huecos"]), 0)
r["lab_n_pausas"] = es(len(L["pausas_colocadas"]), 0)
for i, h in enumerate(L["huecos"], 1):
    r[f"lab_h{i}"] = f"{es(h['inicio'], 1)}–{es(h['fin'], 1)} s"
    r[f"lab_h{i}_d"] = con(h["duracion"], "s", 1)
    r[f"lab_h{i}_p"] = es(h["palabras"], 0)
r["lab_palabras_total"] = es(sum(h["palabras"] for h in L["huecos"]), 0)
corta = min(b - a for a, b in L["pausas_colocadas"])
r["lab_pausa_corta"] = con(corta, "s", 1)

# --- ejercicios paramétricos (versión impresa) ------------------------------------------
for eid, ej in (("p4", "e1"), ("p2", "e2"), ("p3", "e4"), ("p1", "e5")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 21.6: caja semitransparente
r["e6_blanco"] = pc(A.opacidad_minima((255, 255, 255), (0, 0, 0), (255, 255, 255)), 0)
r["e6_amarillo"] = pc(A.opacidad_minima((255, 255, 0), (0, 0, 0), (255, 255, 255)), 0)
r["e6_grande"] = pc(A.opacidad_minima((255, 255, 255), (0, 0, 0), (255, 255, 255), razon=3.0), 0)
# 21.7: el laboratorio con 12 caracteres/s (público infantil, supuesto)
subs = A.leer_srt((REPO / "laboratorios" / "datos" / "21_ejemplo.srt").read_text(encoding="utf-8"))
f12 = [f for f in A.validar(subs, cps_max=12, hueco_min=2 / 25) if f["regla"] == "velocidad"]
r["e7_vel12"] = es(len(f12), 0)
r["e7_vel15"] = r["lab_velocidad"]
r["e7_min_sub5"] = con(A.duracion_minima(subs[4].caracteres, 12), "s", 2)
r["e7_dispone_sub5"] = con(subs[4].duracion, "s", 1)
r["e7_car_sub5"] = es(subs[4].caracteres, 0)
# 21.8: subtitulado en directo (supuestos del enunciado)
r["e8_cuadros"] = es(4.0 * 25, 0)
r["e8_margen"] = con(5.0 - 4.0, "s", 0)
r["e8_palabras"] = es(4.0 * 3.0, 0)
# 21.9: palabras de audiodescripción a 3 palabras/s
r["e9_palabras3"] = es(sum(A.palabras_que_caben(h["duracion"], 3.0) for h in L["huecos"]), 0)
# 21.10: ventana de lengua de signos (supuesto: 480 × 540 en 1080)
r["e10_ventana"] = pc(480 * 540 / (1920 * 1080), 1)
r["e10_privado_sub"] = r["e5_subtitulado"]
# 21.11: altura de la letra de los subtítulos (supuesto: 1/15 de la altura de la imagen)
r["e11_1080"] = con(1080 / 15, "píxeles", 0)
r["e11_2160"] = con(2160 / 15, "píxeles", 0)
r["e11_ocupa"] = pc(2 * 1.2 * (1 / 15) / 0.9, 0)
# 21.12: tamaño de los formatos del ejemplo del laboratorio
r["e12_vtt"] = r["lab_vtt_bytes"]
r["e12_ttml"] = es(len(A.a_imsc(subs).encode()), 0) + " bytes"

print(json.dumps(r, ensure_ascii=False, indent=1))
