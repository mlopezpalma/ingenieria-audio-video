"""Capítulo 24 — cifras de «Transmisión».

Cuentas con libro_av.transmision (parámetros de EN 300 744, EBU Tech 3348, EN 302 307-1, EN 300 401,
TS 102 563 y UIT-R BS.450-4), resultados del laboratorio (resultados/24_ofdm.json) y soluciones de la
versión impresa de los ejercicios paramétricos (ejercicios/cap24.py). Imprime un único JSON.
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap24 as E  # noqa: E402
from libro_av import transmision as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- DVB-T --------------------------------------------------------------------
t19 = T.dvbt_tasa("64-QAM", 2 / 3, 1 / 4)
t24 = T.dvbt_tasa("64-QAM", 2 / 3, 1 / 32)
r["dvbt_19"] = tasa(t19, 2)
r["dvbt_24"] = tasa(t24, 2)
r["dvbt_qpsk"] = tasa(T.dvbt_tasa("QPSK", 1 / 2, 1 / 4), 2)
r["dvbt_bruta"] = tasa(6048 * 6 / 896e-6, 2)                 # sin guarda ni códigos
r["dvbt_rs"] = pc(188 / 204, 1)
r["dvbt_rs_extra"] = pc(204 / 188 - 1, 1)
r["df_8k"] = con(1 / 896e-6, "Hz", 0)
r["df_2k"] = con(1 / 224e-6, "Hz", 0)
r["df_32k"] = con(1 / T.DVBT2_TU_32K, "Hz", 0)
r["simbolo_8k"] = con(896 * 1.25, "µs", 0)
g8 = T.guarda_s(896e-6, 1 / 4)
r["eco_10us"] = con(T.C_LUZ * 10e-6 / 1e3, "km", 1)
r["gi_8k"] = con(g8 * 1e6, "µs", 0)
r["sfn_8k"] = con(T.distancia_sfn(g8) / 1e3, "km", 1)
r["guarda_perdida"] = pc(1 - 1 / 1.25, 0)
# --- DVB-T2 -------------------------------------------------------------------
t2 = T.DVBT2_32K_PP7[("256-QAM", "2/3")]
r["t2_40"] = tasa(t2, 2)
r["t2_vs_t"] = pc(t2 / t19 - 1, 0)
r["t2_64qam"] = tasa(T.DVBT2_32K_PP7[("64-QAM", "2/3")], 2)
g128 = T.guarda_s(T.DVBT2_TU_32K, 1 / 128)
g19 = T.guarda_s(T.DVBT2_TU_32K, 19 / 256)
r["gi_32k_128"] = con(g128 * 1e6, "µs", 0)
r["sfn_32k_128"] = con(T.distancia_sfn(g128) / 1e3, "km", 1)
r["gi_32k_19"] = con(g19 * 1e6, "µs", 0)
r["sfn_32k_19"] = con(T.distancia_sfn(g19) / 1e3, "km", 1)
sh_t, sh_t2 = T.shannon(T.DVBT_ANCHO_OCUPADO, T.DVBT_CN_64QAM_23), T.shannon(T.DVBT_ANCHO_OCUPADO, T.DVBT2_CN_256QAM_23)
r["shannon_t"] = tasa(sh_t, 1)
r["shannon_t2"] = tasa(sh_t2, 1)
r["frac_t"] = pc(t19 / sh_t, 0)
r["frac_t2"] = pc(t2 / sh_t2, 0)
r["efic_t"] = con(t19 / 8e6, "b/s/Hz", 2)
r["efic_t2"] = con(t2 / 8e6, "b/s/Hz", 2)
# ejemplo 24.1: reparto de un múltiplex de 40,21 Mb/s (supuesto de modo)
r["ej1_mitad"] = tasa(t2 / 2, 2)
r["ej1_cuarto"] = tasa(t2 / 4, 2)
r["ej1_uhd18"] = es(math.floor(t2 / 18e6), 0)
r["ej1_sobra18"] = tasa(t2 - 2 * 18e6, 2)
r["ej1_dvbt_hd"] = es(math.floor(t19 / 5e6), 0)
# --- FM -------------------------------------------------------------------------
r["carson_mono"] = con(T.carson(75e3, 15e3) / 1e3, "kHz", 0)
r["carson_estereo"] = con(T.carson(75e3, 53e3) / 1e3, "kHz", 0)
r["preenf_fc"] = con(1 / (2 * math.pi * 50e-6) / 1e3, "kHz", 2)
r["preenf_15k"] = con(T.preenfasis_db(15e3), "dB", 1)
r["preenf_1k"] = con(T.preenfasis_db(1e3), "dB", 2)
# --- DAB ------------------------------------------------------------------------
r["dab_bruta"] = tasa(T.dab_bruta(), 3)
r["dab_neta_3a"] = tasa(T.DAB_CU // 6 * 8e3, 3)
r["dab_neta_2a"] = tasa(T.DAB_CU // 8 * 8e3, 0)
r["dab_rs"] = pc(110 / 120, 1)
r["dab_bits_cu"] = con(64 / 0.024 / 1e3, "kb/s", 3)
# --- DVB-S2 ---------------------------------------------------------------------
eta = T.dvbs2_eficiencia("8PSK", "2/3")
r["s2_eta"] = con(eta, "b/símbolo", 3)
r["s2_eta_qpsk12"] = con(T.dvbs2_eficiencia("QPSK", "1/2"), "b/símbolo", 3)
r["s2_pilotos"] = pc(1 - T.dvbs2_eficiencia("8PSK", "2/3", True) / eta, 1)
r["s2_tasa"] = tasa(27.5e6 * eta, 2)
r["s2_ancho"] = con(T.ancho_ocupado(27.5e6, 0.20) / 1e6, "MHz", 1)
# --- balance de enlace terrestre ----------------------------------------------------
n_rx = T.ruido_dbm(T.DVBT_ANCHO_OCUPADO, 6.0)
r["ruido_kt"] = con(10 * math.log10(1.380649e-23 * 290 * 1e3), "dBm/Hz", 1)
r["ruido_rx"] = con(n_rx, "dBm", 1)
r["senal_min_t2"] = con(n_rx + T.DVBT2_CN_256QAM_23, "dBm", 1)
r["senal_min_t"] = con(n_rx + T.DVBT_CN_64QAM_23, "dBm", 1)
fspl40 = T.perdida_espacio_libre(40e3, 600e6)
prx = 10 * math.log10(10e3 * 1e3) + 2.15 - fspl40 + 10 - 3
r["e9_pra_dbm"] = con(10 * math.log10(10e3 * 1e3), "dBm", 0)
r["e9_fspl"] = con(fspl40, "dB", 1)
r["e9_prx"] = con(prx, "dBm", 1)
r["e9_cn_libre"] = con(prx - n_rx, "dB", 1)
r["e9_cn_real"] = con(prx - 30 - n_rx, "dB", 1)
r["e9_margen"] = con(prx - 30 - n_rx - T.DVBT2_CN_256QAM_23, "dB", 1)

# --- laboratorio ---------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "24_ofdm.json").read_text())
aw = {d["cn_db"]: d for d in L["awgn"]}
r["lab_bits"] = es(L["bits_por_punto"] / 1e6, 2) + " millones"
r["lab_simbolos"] = es(L["simbolos"], 0)
r["lab_numpy"] = L["numpy"]
r["lab_mer20"] = con(aw[20]["mer_db"], "dB", 1)
for cn in (16, 20, 24):
    r[f"lab_ber{cn}"] = es(aw[cn]["ber"] * 100, 2) + " %"
    r[f"lab_bert{cn}"] = es(aw[cn]["ber_teorica"] * 100, 2) + " %"
r["lab_ber24_e"] = es(aw[24]["ber"] * 1e4, 1) + " · 10⁻⁴"
umbral = next(c for c in sorted(aw) if aw[c]["ber"] < 2e-4)
r["lab_cn_umbral"] = con(umbral, "dB", 0)
ec = L["ecos"]
r["lab_gi_us"] = con(224 * L["guarda"], "µs", 0)
r["lab_eco_dentro_us"] = con(ec["dentro"]["retardo_us"], "µs", 0)
r["lab_eco_fuera_us"] = con(ec["fuera"]["retardo_us"], "µs", 0)
r["lab_eco_dentro_km"] = con(ec["dentro"]["retardo_us"] * 1e-6 * T.C_LUZ / 1e3, "km", 1)
r["lab_eco_fuera_km"] = con(ec["fuera"]["retardo_us"] * 1e-6 * T.C_LUZ / 1e3, "km", 1)
r["lab_mer_sin"] = con(ec["sin_eco"]["mer_db"], "dB", 1)
r["lab_mer_dentro"] = con(ec["dentro"]["mer_db"], "dB", 1)
r["lab_mer_fuera"] = con(ec["fuera"]["mer_db"], "dB", 1)
r["lab_ber_fuera"] = es(ec["fuera"]["ber"] * 100, 1) + " %"
r["lab_eco_db"] = con(20 * math.log10(L["eco_amplitud"]), "dB", 0)

# --- ejercicios -----------------------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e2"), ("p3", "e3"), ("p4", "e4")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 24.5: FM
r["e5_mono"] = r["carson_mono"]
r["e5_estereo"] = r["carson_estereo"]
r["e5_preenf_10k"] = con(T.preenfasis_db(10e3), "dB", 1)
r["e5_preenf_75_15k"] = con(T.preenfasis_db(15e3, 75e-6), "dB", 1)
# 24.6: Shannon
r["e6_shannon"] = r["shannon_t2"]
r["e6_frac"] = r["frac_t2"]
r["e6_cn_min"] = con(10 * math.log10(2 ** (t2 / T.DVBT_ANCHO_OCUPADO) - 1), "dB", 1)
# 24.7: separación de portadoras
r["e7_df_8k"] = r["df_8k"]
r["e7_df_32k"] = r["df_32k"]
r["e7_doppler"] = con(200 / 3.6 * 600e6 / T.C_LUZ, "Hz", 0)
r["e7_doppler_frac_8k"] = pc(200 / 3.6 * 600e6 / T.C_LUZ * 896e-6, 0)
r["e7_doppler_frac_32k"] = pc(200 / 3.6 * 600e6 / T.C_LUZ * T.DVBT2_TU_32K, 0)
# 24.8: laboratorio con guarda 1/8 y eco de 40 µs
spec = importlib.util.spec_from_file_location("lab24", REPO / "laboratorios" / "24_ofdm.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
ret = round(40e-6 / lab.T_MUESTRA)
for g, nombre in ((1 / 4, "g4"), (1 / 8, "g8")):
    mer, ber, *_ = lab.simular(35.0, (0.5, ret), 60, guarda=g)
    r[f"e8_mer_{nombre}"] = con(mer, "dB", 1)
    r[f"e8_ber_{nombre}"] = es(ber * 100, 2) + " %"
r["e8_gi8"] = con(224 / 8, "µs", 0)
r["e8_tasa_g8"] = tasa(T.dvbt_tasa("64-QAM", 2 / 3, 1 / 8), 2)
r["e8_ganancia"] = pc(T.dvbt_tasa("64-QAM", 2 / 3, 1 / 8) / t19 - 1, 1)
# 24.10: umbral del laboratorio frente a DVB-T codificado
r["e10_umbral"] = r["lab_cn_umbral"]
r["e10_dvbt"] = con(T.DVBT_CN_64QAM_23, "dB", 1)
# 24.11: múltiplex UHD
r["e11_uhd"] = es(math.floor(t2 / 18e6), 0)
r["e11_hd_extra"] = es(math.floor((t2 - math.floor(t2 / 18e6) * 18e6) / 6e6), 0)
r["e11_cuatro"] = tasa(t2 / 4, 2)
r["e11_dvbt_uhd"] = es(math.floor(t19 / 18e6), 0)
# 24.12: red de frecuencia única de 60 km con 32k
gis = {"1/128": 1 / 128, "1/32": 1 / 32, "1/16": 1 / 16, "19/256": 19 / 256, "1/8": 1 / 8, "19/128": 19 / 128}
ok = min((v for v in gis.values() if T.distancia_sfn(T.guarda_s(T.DVBT2_TU_32K, v)) >= 60e3))
r["e12_gi"] = next(k for k, v in gis.items() if v == ok)
r["e12_gi_us"] = con(T.guarda_s(T.DVBT2_TU_32K, ok) * 1e6, "µs", 0)
r["e12_dist"] = con(T.distancia_sfn(T.guarda_s(T.DVBT2_TU_32K, ok)) / 1e3, "km", 1)
r["e12_perdida"] = pc(1 - (1 + 1 / 128) / (1 + ok), 1)
r["e12_tasa"] = tasa(t2 * (1 + 1 / 128) / (1 + ok), 1)
r["e12_necesaria_us"] = con(60e3 / T.C_LUZ * 1e6, "µs", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
