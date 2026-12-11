"""Gráficos, subtítulos y accesibilidad (capítulo 21).

Fuentes (investigacion/fuentes-verificadas.md):
- Subtítulos: SubRip (SRT, formato de facto, sin norma), WebVTT (W3C,
  borrador de candidata a recomendación), IMSC 1.2 (W3C, 2020) y
  EBU-TT-D (EBU Tech 3380). Los límites de lectura por defecto (15
  caracteres por segundo, 37 caracteres por línea, 2 líneas) son los
  valores de referencia de UNE 153010:2012 según fuentes secundarias:
  la norma es de pago y aquí son parámetros que se pueden cambiar.
- Contraste: WCAG 2.2 (W3C, 12-12-2024), luminancia relativa de sRGB
  y razón de contraste (L1 + 0,05)/(L2 + 0,05); 4,5:1 para texto normal
  y 3:1 para texto grande (criterio 1.4.3, nivel AA).
- Zonas seguras: EBU R 95 v1.1 (2017), acción al 3,5 % y gráficos al
  5 % de cada borde.
- Obligaciones: Ley 13/2022, arts. 102–104.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from xml.sax.saxutils import escape

import numpy as np

CPS_MAX = 15.0
CARACTERES_LINEA = 37
LINEAS_MAX = 2


@dataclass
class Subtitulo:
    inicio: float     # s
    fin: float        # s
    texto: str        # líneas separadas por «\n»

    @property
    def duracion(self) -> float:
        return self.fin - self.inicio

    @property
    def caracteres(self) -> int:
        """Caracteres visibles, con espacios y sin saltos de línea."""
        return len(self.texto.replace("\n", ""))

    @property
    def cps(self) -> float:
        return self.caracteres / self.duracion


_TC = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{3})")


def _seg(tc: str) -> float:
    h, m, s, ms = (int(v) for v in _TC.match(tc.strip()).groups())
    return h * 3600 + m * 60 + s + ms / 1000


def leer_srt(texto: str) -> list[Subtitulo]:
    """Lee un archivo SubRip: bloques «n / inicio --> fin / líneas» separados por líneas en blanco."""
    subs = []
    for bloque in re.split(r"\n\s*\n", texto.strip().replace("\r\n", "\n")):
        lineas = bloque.strip().split("\n")
        i = next(k for k, l in enumerate(lineas) if "-->" in l)
        a, b = lineas[i].split("-->")
        subs.append(Subtitulo(_seg(a), _seg(b.split()[0]), "\n".join(lineas[i + 1:])))
    return subs


def _tc(s: float, sep: str) -> str:
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    seg, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{seg:02d}{sep}{ms:03d}"


def a_webvtt(subs: list[Subtitulo]) -> str:
    """WebVTT: cabecera «WEBVTT» y tiempos con punto decimal."""
    cuerpo = "\n\n".join(f"{_tc(s.inicio, '.')} --> {_tc(s.fin, '.')}\n{s.texto}" for s in subs)
    return "WEBVTT\n\n" + cuerpo + "\n"


def a_imsc(subs: list[Subtitulo], idioma: str = "es") -> str:
    """Documento TTML mínimo del perfil de texto de IMSC (y de EBU-TT-D), con una región inferior."""
    p = "\n".join(
        f'      <p begin="{_tc(s.inicio, ".")}" end="{_tc(s.fin, ".")}">'
        + "<br/>".join(escape(l) for l in s.texto.split("\n")) + "</p>" for s in subs)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<tt xmlns="http://www.w3.org/ns/ttml" xmlns:tts="http://www.w3.org/ns/ttml#styling"
    xmlns:ttp="http://www.w3.org/ns/ttml#parameter" ttp:timeBase="media" xml:lang="{idioma}">
  <head>
    <styling>
      <style xml:id="s1" tts:color="#FFFFFF" tts:backgroundColor="#000000C2" tts:textAlign="center"/>
    </styling>
    <layout>
      <region xml:id="abajo" tts:origin="10% 80%" tts:extent="80% 15%" tts:displayAlign="after"/>
    </layout>
  </head>
  <body region="abajo" style="s1">
    <div>
{p}
    </div>
  </body>
</tt>
"""


def validar(subs, cps_max=CPS_MAX, linea_max=CARACTERES_LINEA,
            lineas_max=LINEAS_MAX, dur_min=1.0, dur_max=6.0,
            hueco_min=0.08) -> list[dict]:
    """Incumplimientos [{n, regla, valor}], con n desde 1."""
    fallos = []

    def falla(n, regla, valor):
        fallos.append({"n": n, "regla": regla, "valor": valor})

    for n, s in enumerate(subs, 1):
        lineas = s.texto.split("\n")
        if s.duracion <= 0:
            falla(n, "tiempos", s.duracion)
            continue
        if s.cps > cps_max:
            falla(n, "velocidad", s.cps)
        if len(lineas) > lineas_max:
            falla(n, "lineas", len(lineas))
        largo = max(len(l) for l in lineas)
        if largo > linea_max:
            falla(n, "longitud", largo)
        if s.duracion < dur_min:
            falla(n, "corto", s.duracion)
        if s.duracion > dur_max:
            falla(n, "largo", s.duracion)
        if n > 1 and s.inicio - subs[n - 2].fin < hueco_min:
            falla(n, "hueco", s.inicio - subs[n - 2].fin)
    return fallos


def duracion_minima(caracteres: int, cps_max: float = CPS_MAX) -> float:
    """Tiempo en pantalla para leer un texto a cps_max."""
    return caracteres / cps_max


# --- contraste (WCAG 2.2) ------------------------------------------
def luminancia_relativa(rgb8) -> float:
    """Luminancia relativa de un color sRGB de 8 bits (0 a 1)."""
    def lin(c):
        c = c / 255
        if c <= 0.04045:
            return c / 12.92
        return ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in rgb8)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b) -> float:
    """Razón de contraste WCAG entre dos colores, de 1:1 a 21:1."""
    l1, l2 = sorted((luminancia_relativa(a),
                     luminancia_relativa(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def caja_semitransparente(texto, caja, opacidad: float, fondo) -> tuple:
    """Color resultante de una caja de opacidad dada sobre un fondo (mezcla en valores codificados)."""
    return tuple(opacidad * c + (1 - opacidad) * f for c, f in zip(caja, fondo))


def opacidad_minima(texto, caja, fondo_peor, razon: float = 4.5, paso: float = 0.01) -> float:
    """Menor opacidad de la caja que asegura la razón pedida sobre el peor fondo."""
    for o in np.arange(0, 1 + paso / 2, paso):
        if contraste(texto, caja_semitransparente(texto, caja, o, fondo_peor)) >= razon:
            return float(round(o, 2))
    return float("nan")


# --- zonas seguras (EBU R 95) -------------------------------------------------------
def zona_segura(ancho: int, alto: int, margen: float) -> tuple[int, int, int, int]:
    """(x0, y0, ancho, alto) de la zona que deja un margen relativo en cada borde."""
    mx, my = round(ancho * margen), round(alto * margen)
    return mx, my, ancho - 2 * mx, alto - 2 * my


# --- obligaciones (Ley 13/2022) ------------------------------------------------------
OBLIGACIONES = {   # subtitulado (fracción), lengua de signos y audiodescripción (h/semana)
    "publico_abierto": (0.90, 15, 15),     # art. 102.2
    "privado_abierto": (0.80, 5, 5),       # art. 102.1
    "acceso_condicional": (0.30, 0, 5),    # art. 103.1 (signos: incorporación gradual)
    "a_peticion": (0.30, 0, 0),            # art. 104.1 (signos y AD: incorporación gradual)
}


# --- huecos para la audiodescripción --------------------------------------------------
def huecos(x: np.ndarray, fs: int, umbral_db: float = -45.0, ventana_s: float = 0.05,
           min_s: float = 2.0) -> list[tuple[float, float]]:
    """Intervalos (inicio, fin) en s en que el nivel en ventanas de ventana_s queda por
    debajo de umbral_db (dBFS, valor eficaz) durante al menos min_s."""
    n = int(ventana_s * fs)
    m = len(x) // n
    rms = np.sqrt(np.mean(x[: m * n].reshape(m, n) ** 2, axis=1))
    silencio = 20 * np.log10(np.maximum(rms, 1e-12)) < umbral_db
    out, i = [], 0
    while i < m:
        if silencio[i]:
            j = i
            while j < m and silencio[j]:
                j += 1
            if (j - i) * ventana_s >= min_s:
                out.append((i * ventana_s, j * ventana_s))
            i = j
        else:
            i += 1
    return out


def palabras_que_caben(hueco_s: float, palabras_s: float, margen_s: float = 0.5) -> int:
    """Palabras de audiodescripción que caben en un hueco, dejando margen_s a cada lado."""
    return max(0, math.floor((hueco_s - 2 * margen_s) * palabras_s))
