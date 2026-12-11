"""Cifras en español: coma decimal, espacio de miles (solo desde 5 cifras) y signo menos tipográfico."""
from __future__ import annotations


def es(x: float, dec: int = 2) -> str:
    """12345.678 → «12 345,68»; 2304 → «2304»; −0,5 con signo menos (U+2212)."""
    t = f"{abs(x):.{dec}f}"
    ent, _, fra = t.partition(".")
    if len(ent) >= 5:
        grupos = []
        while ent:
            grupos.insert(0, ent[-3:])
            ent = ent[:-3]
        ent = " ".join(grupos)
    s = ent + ("," + fra if fra else "")
    return ("−" + s) if x < 0 and float(t) != 0 else s


def con(x: float, unidad: str, dec: int = 2) -> str:
    """Número y unidad separados por un espacio (el maquetador lo convierte en espacio duro)."""
    return f"{es(x, dec)} {unidad}"


def pc(x: float, dec: int = 1) -> str:
    """Fracción → porcentaje: 0.305 → «30,5 %»."""
    return con(100 * x, "%", dec)


def tasa(bps: float, dec: int = 2) -> str:
    """Tasa binaria con el prefijo que deja entre 1 y 1000: 2.9700e9 → «2,97 Gb/s»."""
    for f, u in ((1e9, "Gb/s"), (1e6, "Mb/s"), (1e3, "kb/s")):
        if abs(bps) >= f:
            return con(bps / f, u, dec)
    return con(bps, "b/s", dec)


def bytes_(n: float, dec: int = 1) -> str:
    """Tamaño con prefijos decimales del SI (1 GB = 10⁹ B), como los fabricantes de discos."""
    for f, u in ((1e12, "TB"), (1e9, "GB"), (1e6, "MB"), (1e3, "kB")):
        if abs(n) >= f:
            return con(n / f, u, dec)
    return con(n, "B", 0)
