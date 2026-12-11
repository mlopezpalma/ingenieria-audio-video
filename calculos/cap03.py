"""Capítulo 3 — cifras de «Audio digital».

Cuentas con libro_av.audio_digital y libro_av.tasas, resultados del
laboratorio (resultados/03_dither.json y 03_dither_8b_30dBFS.json) y
soluciones de los ejercicios paramétricos (ejercicios/cap03.py).
Imprime un JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap03 as E  # noqa: E402
from libro_av import audio_digital as D  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def db(x, dec=1, u="dB"):
    return con(float(x), u, dec)


# --- muestreo ---------------------------------------------------------------
r["alias_30_48"] = con(D.alias(30_000, 48_000) / 1000, "kHz", 0)
r["alias_30_441"] = con(D.alias(30_000, 44_100) / 1000, "kHz", 1)
r["alias_47_48"] = con(D.alias(47_000, 48_000) / 1000, "kHz", 0)
r["transicion_48"] = con((48_000 / 2 - 20_000) / 1000, "kHz", 0)
r["transicion_441"] = con((44_100 / 2 - 20_000) / 1000, "kHz", 2)
r["octava_441"] = con(math.log2(44_100 / 2 / 20_000) * 12, "semitonos", 1)
r["zoh_20_48"] = db(D.caida_retencion(20_000, 48_000), 2)
r["zoh_nyq"] = db(D.caida_retencion(24_000, 48_000), 2)
r["zoh_20_96"] = db(D.caida_retencion(20_000, 96_000), 2)
r["zoh_20_441"] = db(D.caida_retencion(20_000, 44_100), 2)

# --- cuantificación -----------------------------------------------------------
for n in (8, 16, 20, 24):
    r[f"snr_{n}"] = db(D.snr_ideal(n), 1)
r["niveles_16"] = es(2 ** 16, 0)
r["niveles_24"] = es(2 ** 24, 0)
r["db_por_bit"] = db(20 * math.log10(2), 2)
r["db_15"] = db(10 * math.log10(1.5), 2)
r["lsb_24_dbfs"] = db(20 * math.log10(2 / 2 ** 24), 1, "dBFS")
r["rpdf_pen"] = db(10 * math.log10(2), 2)
r["tpdf_pen"] = db(10 * math.log10(3), 2)
r["tpdf_16"] = db(D.ruido_cuantificacion_dbfs(16, "tpdf"), 1, "dBFS")
r["sin_16"] = db(D.ruido_cuantificacion_dbfs(16), 1, "dBFS")
r["float_mant"] = db(D.snr_ideal(24), 0)
r["float_rango"] = db(20 * math.log10(2.0 ** 254), 0)

# --- jitter -------------------------------------------------------------------
r["jit_1ns_20k"] = db(D.snr_jitter(20_000, 1e-9), 1)
r["jit_1ns_1k"] = db(D.snr_jitter(1_000, 1e-9), 1)
r["jit_max_16"] = con(1e12 * D.jitter_maximo(20_000, D.snr_ideal(16)), "ps", 0)
r["jit_max_24"] = con(1e12 * D.jitter_maximo(20_000, D.snr_ideal(24)), "ps", 2)
r["jit_luz"] = con(3e8 * D.jitter_maximo(20_000, D.snr_ideal(24)) * 1000,
                   "mm", 2)

# --- conversores ----------------------------------------------------------------
r["sobre_64"] = db(D.ganancia_sobremuestreo(64), 1)
r["sobre_bits_64"] = es(D.ganancia_sobremuestreo(64) / (20 * math.log10(2)), 1)
r["sobre_256"] = db(D.ganancia_sobremuestreo(256), 1)
r["sobre_dobla"] = db(D.ganancia_sobremuestreo(2), 2)

# --- formatos --------------------------------------------------------------------
pcm2 = T.pcm(48_000, 24, 2)
r["pcm_2"] = con(pcm2 / 1e6, "Mb/s", 3)
r["wav_2_h"] = con(D.duracion_max_wav(48_000, 24, 2) / 3600, "h", 1)
r["wav_64_min"] = con(D.duracion_max_wav(48_000, 24, 64) / 60, "min", 1)
r["wav_limite"] = bytes_(2 ** 32, 2)
r["hora_64"] = bytes_(T.almacenamiento(T.pcm(48_000, 24, 64), 3600), 1)

# --- ejemplos ----------------------------------------------------------------------
# 3.1: un emisor de ultrasonidos de 40 kHz en el plató
r["ej1_48"] = con(D.alias(40_000, 48_000) / 1000, "kHz", 0)
r["ej1_441"] = con(D.alias(40_000, 44_100) / 1000, "kHz", 1)
r["ej1_96"] = con(D.alias(40_000, 96_000) / 1000, "kHz", 0)
# 3.2: 120 dB de margen dinámico con 20 dB de reserva
bits = (120 - 10 * math.log10(1.5)) / (20 * math.log10(2))
r["ej2_bits"] = es(bits, 1)
r["ej2_bits_entero"] = es(math.ceil(bits), 0)
r["ej2_16_pico20"] = db(D.snr_ideal(16) - 20, 1)
r["ej2_24_pico20"] = db(D.snr_ideal(24) - 20, 1)
# 3.3: ruido térmico de una fuente de 200 Ω frente al bit menos significativo
vt = D.ruido_termico(200, 20_000)
r["ej3_vt"] = con(vt * 1e9, "nV", 0)
r["ej3_dbu"] = db(D.dbu(vt), 1, "dBu")
r["ej3_pre"] = db(D.dbu(vt) + 60, 1, "dBu")
r["ej3_conv"] = db(24 - D.snr_ideal(24), 1, "dBu")
r["ej3_margen"] = db(D.dbu(vt) + 60 - (24 - D.snr_ideal(24)), 1)
r["ej3_bits_ef"] = es((24 - (D.dbu(vt) + 60) - 10 * math.log10(1.5))
                      / (20 * math.log10(2)), 1)

# --- laboratorio ---------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "03_dither.json").read_text())
r["lab_numpy"] = L["numpy"]
r["lab_f0"] = con(L["f0_hz"], "Hz", 2)
r["lab_n"] = es(L["n"], 0)
r["lab_dur"] = con(L["n"] / L["fs"], "s", 2)
for k, m in L["casos"].items():
    r[f"lab_{k}_error"] = db(m["error_dbfs"], 1, "dBFS")
    r[f"lab_{k}_arm"] = db(m["armonico_max_dbc"], 1, "dBc")
    r[f"lab_{k}_mod"] = db(m["modulacion_db"], 1)
    r[f"lab_{k}_sinad"] = db(m["sinad_db"], 1)
    r[f"lab_{k}_tono"] = db(m["tono_dbfs"], 2, "dBFS")
c = L["casos"]
r["lab_tpdf_pen"] = db(c["tpdf"]["error_dbfs"] - c["ninguno"]["error_dbfs"], 1)
r["lab_rpdf_pen"] = db(c["rpdf"]["error_dbfs"] - c["ninguno"]["error_dbfs"], 1)
bin_tpdf = c["tpdf"]["error_dbfs"] - 10 * math.log10(L["n"] / 2)
r["lab_bin_tpdf"] = db(bin_tpdf, 1, "dBFS")
r["lab_bin_dbc"] = db(bin_tpdf - c["tpdf"]["tono_dbfs"], 1, "dBc")
r["lab_ganancia_bin"] = db(10 * math.log10(L["n"] / 2), 1)
F = L["fondo_escala"]
r["lab_fe_sinad"] = db(F["sinad_db"], 1)
r["lab_fe_teo"] = db(D.snr_ideal(16) - 1, 1)
J = L["jitter"]
r["lab_jit_f"] = con(J["f_hz"], "Hz", 0)
r["lab_jit_med"] = db(J["snr_medida_db"], 1)
r["lab_jit_teo"] = db(J["snr_teorica_db"], 1)
A_ = L["aliasing"]
r["lab_alias_pico"] = con(A_["pico_hz"] / 1000, "kHz", 2)

# --- ejercicios ------------------------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e3"), ("p3", "e4")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 3.2: SNR ideal y margen dinámico
for n in (16, 20, 24):
    r[f"e2_snr_{n}"] = db(D.snr_ideal(n), 1)
r["e2_pico_m6"] = db(D.snr_ideal(16) - 6, 1)
# 3.5: caída de la retención de orden cero a 20 kHz
for fs in (44_100, 48_000, 96_000, 192_000):
    r[f"e5_zoh_{fs // 100}"] = db(D.caida_retencion(20_000, fs), 2)
# 3.6: el laboratorio a 8 bits y −30 dBFS
L8 = json.loads((REPO / "resultados" / "03_dither_8b_30dBFS.json").read_text())
for k, m in L8["casos"].items():
    r[f"e6_{k}_error"] = db(m["error_dbfs"], 1, "dBFS")
    r[f"e6_{k}_arm"] = db(m["armonico_max_dbc"], 1, "dBc")
    r[f"e6_{k}_mod"] = db(m["modulacion_db"], 1)
r["e6_teo_8"] = db(D.ruido_cuantificacion_dbfs(8), 1, "dBFS")
r["e6_teo_8_tpdf"] = db(D.ruido_cuantificacion_dbfs(8, "tpdf"), 1, "dBFS")
r["e6_amp_lsb"] = es(10 ** (-30 / 20) * 2 ** 7, 1)
r["lab_amp_lsb"] = es(10 ** (-80 / 20) * 2 ** 15, 1)
# 3.7: ruido de 16 bits con TPDF y su distancia al de 24 bits
r["e7_tpdf_16"] = r["tpdf_16"]
r["e7_tpdf_24"] = db(D.ruido_cuantificacion_dbfs(24, "tpdf"), 1, "dBFS")
r["e7_bits_perdidos"] = es(10 * math.log10(3) / (20 * math.log10(2)), 2)
# 3.8: sobremuestreo de un cuantificador de 16 bits
r["e8_snr_64"] = db(D.snr_ideal(16) + D.ganancia_sobremuestreo(64), 1)
r["e8_osr_24"] = es(10 ** ((D.snr_ideal(24) - D.snr_ideal(16)) / 10), 0)
r["e8_fs_24"] = con(48_000 * 10 ** ((D.snr_ideal(24) - D.snr_ideal(16)) / 10)
                    / 1e9, "GHz", 1)
# 3.9: grabación de voz con picos a −6 dBFS y ruido de fondo de sala
r["e9_16"] = db(D.snr_ideal(16) - 6, 1)
r["e9_24"] = db(D.snr_ideal(24) - 6, 1)
r["e9_sala"] = db(70 - 30, 0)
# 3.10: grabación de un concierto
tasa10 = T.pcm(96_000, 32, 64)
r["e10_tasa"] = con(tasa10 / 1e6, "Mb/s", 1)
r["e10_bytes_s"] = con(tasa10 / 8 / 1e6, "MB/s", 1)
r["e10_total"] = bytes_(T.almacenamiento(tasa10, 3 * 3600), 1)
r["e10_wav"] = con(D.duracion_max_wav(96_000, 32, 64) / 60, "min", 2)
r["e10_mono"] = bytes_(T.almacenamiento(T.pcm(96_000, 32, 1), 3 * 3600), 2)
r["e10_madi"] = es(math.ceil(64 / 32), 0)
r["e10_madi_tasa"] = con(T.madi(96_000, 32) / 1e6, "Mb/s", 3)
# 3.11: jitter de un reloj recuperado
r["e11_snr"] = db(D.snr_jitter(20_000, 200e-12), 1)
r["e11_bits"] = es((D.snr_jitter(20_000, 200e-12) - 10 * math.log10(1.5))
                   / (20 * math.log10(2)), 1)
r["e11_snr_10k_m20"] = db(D.snr_jitter(10_000, 200e-12) + 20, 1)
r["e11_ui"] = con(1e9 / T.aes3(48_000), "ns", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
