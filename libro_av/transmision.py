"""Transmisión: capacidad de DVB-T, DVB-T2, DVB-S2 y DAB, balance de
enlace y modulación de FM (capítulo 24).

Parámetros de las normas (investigacion/fuentes-verificadas.md):
- ETSI EN 300 744 V1.6.2 (2015-10), DVB-T: 6048 portadoras de datos
  (modo 8k) o 1512 (2k); Tu = 896 µs o 224 µs en canales de 8 MHz;
  Reed-Solomon (204, 188). Tabla 17: 19,91 Mb/s con 64-QAM, 2/3, 1/4.
- EBU Tech 3348 v4.1.2 (2020), tabla 2.8 (de ETSI TS 102 831):
  DVB-T2 en 8 MHz, 32k, GI 1/128, PP7, configuración recomendada.
- ETSI EN 302 307-1 V1.4.1 (2014-11), DVB-S2: tabla 5a (Kbch de la
  trama normal de 64 800 bits), cabecera PL de 90 símbolos, bloques
  de pilotos de 36 símbolos cada 16 ranuras de 90 símbolos; cabecera
  de banda base de 80 bits.
- ETSI EN 300 401 V2.2.1 (2026-06), DAB: CIF de 864 CU de 64 bits
  cada 24 ms; EEP-A: 12n, 8n, 6n o 4n CU por 8n kb/s.
- ETSI TS 102 563 V2.1.1 (2017-01), DAB+: Reed-Solomon (120, 110).
- UIT-R BS.450-4 (2019), FM: desviación máxima de ±75 kHz y
  preénfasis de 50 µs en Europa; piloto estéreo de 19 kHz.
"""
from __future__ import annotations

import math

C_LUZ = 299_792_458.0          # m/s
K_BOLTZMANN_DB = -228.6        # dBW/(K·Hz), 10·log10(1,380649e-23)

# --- DVB-T (EN 300 744) ----------------------------------------------------
# portadoras de datos y Tu en canales de 8 MHz
DVBT_MODOS = {"8k": (6048, 896e-6), "2k": (1512, 224e-6)}
DVBT_ANCHO_OCUPADO = 7.61e6    # Hz, (K − 1)/Tu en 8 MHz (tabla 1)
BITS = {"QPSK": 2, "16-QAM": 4, "64-QAM": 6, "256-QAM": 8, "8PSK": 3,
        "16APSK": 4, "32APSK": 5}


def dvbt_tasa(modulacion: str, tasa_codigo: float,
              intervalo_guarda: float, modo: str = "8k") -> float:
    """Tasa útil de DVB-T tras el Reed-Solomon, en b/s (canal de 8 MHz).

    R = Nd · b · CR · 188/204 / (Tu · (1 + Δ/Tu)). No depende del modo:
    el 2k tiene la cuarta parte de portadoras y símbolos cuatro veces
    más cortos.
    """
    nd, tu = DVBT_MODOS[modo]
    bits_simbolo = nd * BITS[modulacion] * tasa_codigo * 188 / 204
    return bits_simbolo / (tu * (1 + intervalo_guarda))


def guarda_s(tu: float, fraccion: float) -> float:
    """Duración del intervalo de guarda, en s."""
    return tu * fraccion


def distancia_sfn(guarda: float) -> float:
    """Distancia máxima entre emisores de una red de frecuencia única
    para que el eco llegue dentro de la guarda: d = c · Δ, en m."""
    return C_LUZ * guarda


# --- DVB-T2 (EBU Tech 3348 v4.1.2, tabla 2.8) ----------------------------------
# 8 MHz, FFT 32k, GI 1/128, PP7; configuración recomendada, en b/s.
DVBT2_32K_PP7 = {
    ("QPSK", "1/2"): 7.4442731e6, ("64-QAM", "1/2"): 22.481705e6,
    ("64-QAM", "2/3"): 30.061443e6, ("64-QAM", "3/4"): 33.817724e6,
    ("256-QAM", "1/2"): 30.074863e6, ("256-QAM", "2/3"): 40.214645e6,
    ("256-QAM", "3/4"): 45.239604e6,
}
DVBT2_TU_32K = 3.584e-3        # s, tabla 2.5 de la Tech 3348
DVBT2_CN_256QAM_23 = 19.7      # dB, canal gaussiano (tabla 3.3 de la Tech 3348)
DVBT_CN_64QAM_23 = 16.7        # dB, canal gaussiano (EN 300 744, tabla A.1)


def shannon(ancho: float, cn_db: float) -> float:
    """Capacidad de Shannon de un canal gaussiano, C = B·log2(1 + C/N), b/s."""
    return ancho * math.log2(1 + 10 ** (cn_db / 10))


# --- DVB-S2 (EN 302 307-1) ----------------------------------------------------
KBCH_NORMAL = {"1/4": 16008, "1/3": 21408, "2/5": 25728, "1/2": 32208,
               "3/5": 38688, "2/3": 43040, "3/4": 48408, "4/5": 51648,
               "5/6": 53840, "8/9": 57472, "9/10": 58192}


def dvbs2_eficiencia(modulacion: str, tasa: str, pilotos: bool = False) -> float:
    """Bits útiles por símbolo de DVB-S2 (trama normal de 64 800 bits).

    η = (Kbch − 80) / (símbolos de la trama PL). La trama PL tiene
    64 800/b símbolos de datos, 90 de cabecera y, con pilotos, un
    bloque de 36 cada 16 ranuras de 90 símbolos.
    """
    b = BITS[modulacion]
    datos = 64800 // b
    simbolos = datos + 90
    if pilotos:
        ranuras = datos // 90
        simbolos += 36 * ((ranuras - 1) // 16)
    return (KBCH_NORMAL[tasa] - 80) / simbolos


def dvbs2_tasa(simbolos_s: float, modulacion: str, tasa: str,
               pilotos: bool = False) -> float:
    """Tasa útil de DVB-S2, en b/s."""
    return simbolos_s * dvbs2_eficiencia(modulacion, tasa, pilotos)


def ancho_ocupado(simbolos_s: float, rolloff: float) -> float:
    """Ancho de banda ocupado con filtro de coseno alzado: Rs·(1 + α), Hz."""
    return simbolos_s * (1 + rolloff)


# --- DAB y DAB+ (EN 300 401, TS 102 563) -------------------------------------
DAB_CU = 864                   # unidades de capacidad por CIF
DAB_CIF_S = 0.024              # s
DAB_CU_POR_8K = {"1-A": 12, "2-A": 8, "3-A": 6, "4-A": 4}


def dab_bruta() -> float:
    """Tasa del canal de servicio principal: 864 · 64 bits / 24 ms."""
    return DAB_CU * 64 / DAB_CIF_S


def dab_cu(kbps: int, proteccion: str = "3-A") -> int:
    """CU que ocupa un subcanal de kbps (múltiplo de 8) con protección EEP-A."""
    if kbps % 8:
        raise ValueError("los subcanales EEP-A son múltiplos de 8 kb/s")
    return DAB_CU_POR_8K[proteccion] * kbps // 8


def dabplus_audio(kbps: float) -> float:
    """Tasa disponible para el audio HE-AAC v2 en un subcanal DAB+,
    tras el Reed-Solomon (120, 110): 110/120 del subcanal, en b/s."""
    return kbps * 1e3 * 110 / 120


# --- FM (UIT-R BS.450-4) ------------------------------------------------------
def carson(desviacion: float, f_max: float) -> float:
    """Regla de Carson: ancho que contiene ~98 % de la potencia, Hz."""
    return 2 * (desviacion + f_max)


def preenfasis_db(f: float, tau: float = 50e-6) -> float:
    """Ganancia de la red de preénfasis de constante τ a la frecuencia f, dB."""
    return 10 * math.log10(1 + (2 * math.pi * f * tau) ** 2)


# --- balance de enlace ---------------------------------------------------------
def perdida_espacio_libre(d_m: float, f_hz: float) -> float:
    """Pérdida de espacio libre entre antenas isótropas: 20·log10(4πd/λ), dB."""
    return 20 * math.log10(4 * math.pi * d_m * f_hz / C_LUZ)


def ruido_dbm(ancho: float, figura_ruido_db: float, t_kelvin: float = 290.0) -> float:
    """Potencia de ruido térmico referida a la entrada, kTBF, en dBm."""
    return 10 * math.log10(1.380649e-23 * t_kelvin * ancho * 1e3) + figura_ruido_db


def cn_satelite(pire_dbw: float, perdidas_db: float, g_t_dbk: float, ancho: float) -> float:
    """C/N de un enlace de bajada: PIRE − L + G/T − k − 10·log10(B), dB."""
    return pire_dbw - perdidas_db + g_t_dbk - K_BOLTZMANN_DB - 10 * math.log10(ancho)
