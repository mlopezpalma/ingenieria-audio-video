"""Control de calidad técnico de una entrega (capítulo «Proyecto
integrador»).

Compara lo medido en un archivo (ffprobe, filtro ebur128 de FFmpeg y
un segundo medidor en Python) con una especificación de entrega y
redacta un informe de aceptación o de rechazo, como el de una cadena.
Límites de sonoridad de EBU R 128 (noviembre de 2023), en
investigacion/fuentes-verificadas.md: −23,0 LUFS con ±0,2 LU de
tolerancia de medida en los entornos de control de calidad (±1,0 LU
solo en directo), pico verdadero ≤ −1 dBTP.
"""
from __future__ import annotations

from dataclasses import dataclass

from libro_av.formato import con, es


@dataclass
class Prueba:
    id: str
    que: str
    medido: str
    limite: str
    ok: bool
    fuente: str
    remedio: str


def cadencia(x: str) -> float:
    """«25/1» o «30000/1001» → número."""
    a, _, b = str(x).partition("/")
    return float(a) / float(b or 1)


def comprobar(m: dict, esp: dict) -> list[Prueba]:
    """m: medidas (ver laboratorios/27_control_calidad.py);
    esp: especificación (laboratorios/27_especificacion.json)."""
    v, a, s = m["video"], m["audio"], m["sonoridad"]
    E, P = esp, []

    def add(i, que, med, lim, ok, fuente, remedio):
        P.append(Prueba(i, que, med, lim, bool(ok), fuente, remedio))

    add("V1", "Contenedor", m["formato"], E["contenedor"],
        E["contenedor"] in m["formato"].split(","), "especificación",
        "reempaquetar sin recodificar (-c copy)")
    add("V2", "Códec de vídeo", f"{v['codec']} ({v.get('perfil')})",
        f"{E['codec_video']} ({E['perfil_video']})",
        v["codec"] == E["codec_video"] and
        v.get("perfil") == E["perfil_video"], "especificación",
        "recodificar desde el máster")
    add("V3", "Resolución", f"{v['ancho']} × {v['alto']}",
        f"{E['ancho']} × {E['alto']}",
        (v["ancho"], v["alto"]) == (E["ancho"], E["alto"]),
        "especificación", "reescalar o exportar de nuevo")
    fps = cadencia(v["fps"])
    add("V4", "Cadencia", con(fps, "cuadros/s", 2),
        con(E["fps"], "cuadros/s", 2), abs(fps - E["fps"]) < 1e-3,
        "especificación", "exportar a la cadencia del proyecto; no "
        "convertir de 30 a 25 quitando cuadros")
    add("V5", "Submuestreo y bits", v["pix_fmt"], E["pix_fmt"],
        v["pix_fmt"] == E["pix_fmt"], "especificación",
        "exportar en 4:2:2 de 10 bits")
    add("V6", "Negro al principio", con(m["negro_inicial_s"], "s", 2),
        f"≤ {es(E['negro_max_s'], 1)} s",
        m["negro_inicial_s"] <= E["negro_max_s"], "especificación",
        "recortar el negro o justificarlo en la hoja de entrega")
    add("A1", "Frecuencia de muestreo", con(a["fs"] / 1000, "kHz", 1),
        con(E["fs"] / 1000, "kHz", 0), a["fs"] == E["fs"],
        "AES5-2018 y especificación",
        "remuestrear con un filtro de calidad (soxr)")
    add("A2", "Canales", es(a["canales"], 0), es(E["canales"], 0),
        a["canales"] == E["canales"], "especificación",
        "mezclar o repartir a estéreo")
    add("A3", "Formato de audio", a["codec"], E["codec_audio"],
        a["codec"] == E["codec_audio"], "especificación",
        "exportar PCM de 24 bits")
    tol = E["tolerancia_lu"]
    add("L1", "Sonoridad integrada", con(s["I"], "LUFS", 1),
        f"{con(E['sonoridad_lufs'], 'LUFS', 1)} ± {es(tol, 1)} LU",
        abs(s["I"] - E["sonoridad_lufs"]) <= tol,
        "EBU R 128 (2023)", "normalizar (loudnorm en dos pasadas)")
    add("L2", "Pico verdadero", con(s["TP"], "dBTP", 1),
        f"≤ {con(E['pico_dbtp'], 'dBTP', 1)}",
        s["TP"] <= E["pico_dbtp"], "EBU R 128 (2023)",
        "limitador de pico verdadero con margen")
    if "I_python" in s:
        d = abs(s["I"] - s["I_python"])
        add("L3", "Coherencia de los dos medidores", con(d, "LU", 2),
            f"≤ {es(E['coherencia_lu'], 1)} LU",
            d <= E["coherencia_lu"], "EBU R 128 (tolerancia de medida)",
            "revisar el medidor antes de decidir")
    return P


def informe(nombre: str, pruebas: list[Prueba]) -> str:
    """Informe en texto, al estilo de un control de calidad."""
    fallos = [p for p in pruebas if not p.ok]
    veredicto = "RECHAZADA" if fallos else "ACEPTADA"
    lin = [f"Control de calidad técnico: {nombre}",
           f"Resultado: {veredicto} ({len(fallos)} de {len(pruebas)} "
           "pruebas no cumplen)", ""]
    for p in pruebas:
        lin.append(f"[{'OK ' if p.ok else 'NO '}] {p.id} {p.que}: "
                   f"{p.medido} (límite {p.limite}; {p.fuente})")
        if not p.ok:
            lin.append(f"      Remedio: {p.remedio}")
    return "\n".join(lin)


def informe_corto(nombre: str, pruebas: list[Prueba],
                  ancho: int = 72) -> str:
    """Solo el veredicto y las pruebas que no cumplen, en líneas de
    `ancho` caracteres como mucho (para imprimirlo en el libro)."""
    import textwrap
    fallos = [p for p in pruebas if not p.ok]
    lin = [f"Control de calidad técnico: {nombre}",
           f"Resultado: {'RECHAZADA' if fallos else 'ACEPTADA'} "
           f"({len(fallos)} de {len(pruebas)} pruebas no cumplen)"]
    for p in fallos:
        lin += textwrap.wrap(f"[NO] {p.id} {p.que}: {p.medido} "
                             f"(límite {p.limite})", ancho,
                             subsequent_indent="     ")
        lin += textwrap.wrap(f"Remedio: {p.remedio}", ancho,
                             initial_indent="     ",
                             subsequent_indent="     ")
    return "\n".join(lin) + "\n"
