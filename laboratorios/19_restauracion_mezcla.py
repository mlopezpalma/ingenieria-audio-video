"""Laboratorio 19 — restaurar un diálogo y entregar una mezcla R 128.

Parte A. Sintetiza 8 s de una «voz» (tren de pulsos glotales filtrado
por tres formantes, con sílabas y pausas; el primer segundo es solo
ambiente) y la degrada con un zumbido de red de 50 Hz y armónicos,
clics y ruido blanco. La restaura en tres etapas (muescas, clics y
sustracción espectral con el ruido del primer segundo) y mide la
relación señal a error frente a la voz limpia tras cada etapa.
Parte B. Mezcla en estéreo tres stems (diálogo restaurado, música y
efectos), mide la sonoridad integrada (BS.1770-5) y el pico verdadero
de cada uno y de la mezcla, normaliza la mezcla a −23 LUFS con techo
de −1 dBTP y hace la prueba de nulo de los stems. Si hay FFmpeg,
comprueba la sonoridad con su filtro ebur128.
Escribe resultados/19_restauracion_mezcla.json. Los WAV van a
~/.cache/libro022/lab19, que se borra al final.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import postsonido as P  # noqa: E402
from libro_av import sonoridad as S  # noqa: E402

CACHE = Path.home() / ".cache" / "libro022" / "lab19"
FS = 48_000
FORMANTES = ((700, 1220, 2600), (300, 2300, 3000), (500, 900, 2400))


def voz(segundos: float = 8.0, semilla: int = 19) -> np.ndarray:
    """Voz sintética: pulsos glotales a unos 115 Hz por formantes."""
    rng = np.random.default_rng(semilla)
    n = int(segundos * FS)
    t = np.arange(n) / FS
    f0 = 115 * (1 + 0.03 * np.sin(2 * np.pi * 5 * t))
    fase = np.cumsum(f0) / FS
    pulsos = np.diff(np.floor(fase), prepend=0.0)
    glotal = signal.lfilter([1.0], [1.0, -0.97], pulsos)
    y = np.zeros(n)
    silaba = int(0.25 * FS)
    for i, ini in enumerate(range(FS, n, silaba)):
        tramo = slice(ini, min(ini + silaba, n))
        if rng.random() < 0.2:           # pausa entre palabras
            continue
        z = glotal[tramo]
        for f in FORMANTES[i % 3]:
            b, a = signal.iirpeak(f, 8, FS)
            z = signal.lfilter(b, a, z) * 3
        y[tramo] = z * np.hanning(len(z))
    return 0.25 * y / np.max(np.abs(y))


def degradar(x: np.ndarray, semilla: int = 91):
    rng = np.random.default_rng(semilla)
    t = np.arange(len(x)) / FS
    zumbido = sum(0.02 / k * np.sin(2 * np.pi * 50 * k * t + k)
                  for k in range(1, 7))
    clics = np.zeros(len(x))
    pos = rng.choice(np.arange(FS, len(x)), 40, replace=False)
    clics[pos] = rng.choice([-0.5, 0.5], 40)
    p_voz = np.mean(x[FS:] ** 2)
    ruido = rng.normal(size=len(x)) * np.sqrt(p_voz / 10 ** 1.5)
    return x + zumbido + clics + ruido, np.sort(pos)


def parte_a() -> tuple[dict, np.ndarray]:
    limpia = voz()
    sucia = degradar(limpia)[0]
    pos = degradar(limpia)[1]
    e1 = P.quitar_zumbido(sucia, 50, 6, 30)
    idx = P.detectar_clics(e1)
    e2 = P.reparar_clics(e1, idx)
    e3 = P.sustraccion_espectral(e2, e2[:FS], alfa=2.0, suelo=0.05)
    detect = {int(i) for i in idx}
    aciertos = sum(any(abs(p - d) <= 2 for d in detect) for p in pos)
    r = {"snr_sucia": P.snr_db(limpia, sucia),
         "snr_zumbido": P.snr_db(limpia, e1),
         "snr_clics": P.snr_db(limpia, e2),
         "snr_final": P.snr_db(limpia, e3),
         "clics_reales": len(pos), "clics_encontrados": aciertos,
         "muestras_marcadas": len(idx)}
    return r, e3


def musica(n: int, semilla: int = 7) -> np.ndarray:
    """Acordes de senos (estéreo, con fases distintas por canal)."""
    t = np.arange(n) / FS
    acordes = ((220, 277.2, 329.6), (196, 246.9, 293.7))
    y = np.zeros((n, 2))
    for i, ini in enumerate(range(0, n, 2 * FS)):
        tr = slice(ini, min(ini + 2 * FS, n))
        env = np.hanning(tr.stop - tr.start)
        for k, f in enumerate(acordes[i % 2]):
            y[tr, 0] += env * np.sin(2 * np.pi * f * t[tr])
            y[tr, 1] += env * np.sin(2 * np.pi * f * t[tr] + k + 1)
    return 0.08 * y


def efectos(n: int, semilla: int = 77) -> np.ndarray:
    """Golpes de ruido filtrado, cada uno en un lado."""
    rng = np.random.default_rng(semilla)
    y = np.zeros((n, 2))
    sos = signal.butter(2, [200, 4000], "bandpass", fs=FS, output="sos")
    for k, ini in enumerate(range(int(1.5 * FS), n - FS // 4, FS)):
        g = signal.sosfilt(sos, rng.normal(size=FS // 4))
        g *= np.exp(-np.arange(FS // 4) / (0.04 * FS))
        y[ini:ini + FS // 4, k % 2] += 0.3 * g
    # un disparo a 6,2 s: poca energía, pico casi a fondo de escala
    d = rng.normal(size=FS // 10) * np.exp(-np.arange(FS // 10)
                                            / (0.008 * FS))
    ini = int(6.2 * FS)
    y[ini:ini + FS // 10, :] += (0.9 * d / np.max(np.abs(d)))[:, None]
    return y


def ebur128(y: np.ndarray) -> dict | None:
    if shutil.which("ffmpeg") is None:
        return None
    import soundfile as sf
    CACHE.mkdir(parents=True, exist_ok=True)
    w = CACHE / "mezcla.wav"
    sf.write(w, y, FS, subtype="FLOAT")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i",
                        str(w), "-af", "ebur128=peak=true", "-f",
                        "null", "-"], capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1]
    lra = re.findall(r"LRA:\s+(-?[\d.]+) LU", r.stderr)[-1]
    return {"integrada": float(i), "tp": float(tp), "lra": float(lra)}


def parte_b(dialogo: np.ndarray) -> dict:
    n = len(dialogo)
    st = {"dialogo": np.column_stack([dialogo, dialogo]),
          "musica": 0.35 * musica(n), "efectos": efectos(n)}
    mezcla = sum(st.values())
    med = {k: {"integrada": S.integrada(v), "tp": S.pico_verdadero(v)}
           for k, v in st.items()}
    med["mezcla"] = {"integrada": S.integrada(mezcla),
                     "tp": S.pico_verdadero(mezcla),
                     "lra": S.lra(mezcla)}
    y, inf = S.normalizar(mezcla, -23.0, -1.0)
    g = 10 ** (inf["ganancia_db"] / 20)
    nulo_ganancia = P.residuo_nulo_db(mezcla * g, [v * g for v in
                                                   st.values()])
    nulo_entrega = P.residuo_nulo_db(y, [v * g for v in st.values()])
    me = st["musica"] + st["efectos"]
    return {"stems": med, "normalizada": inf,
            "nulo_ganancia_db": nulo_ganancia,
            "nulo_entrega_db": nulo_entrega,
            "me_integrada": S.integrada(me * g),
            "ffmpeg_ebur128": ebur128(y)}


def ejecutar() -> dict:
    a, restaurada = parte_a()
    b = parte_b(restaurada)
    v = subprocess.run(["ffmpeg", "-version"], capture_output=True,
                       text=True).stdout.split("\n")[0] \
        if shutil.which("ffmpeg") else "sin FFmpeg"
    shutil.rmtree(CACHE, ignore_errors=True)
    return {"fs": FS, "segundos": 8.0, "ffmpeg": v,
            "restauracion": a, "mezcla": b}


if __name__ == "__main__":
    r = ejecutar()
    salida = REPO / "resultados" / "19_restauracion_mezcla.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))
