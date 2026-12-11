"""Laboratorio 15 — PTP y flujos AES67 en un ordenador.

Parte A (determinista, semillas fijas): simula un esclavo PTP con el
perfil SMPTE ST 2059-2 (Sync cada 1/8 s) en cuatro redes:
  A1. un conmutador poco cargado, sin soporte de PTP;
  A2. cuatro conmutadores cargados al 60 %, sin soporte de PTP;
  A3. los mismos cuatro, con reloj transparente;
  A4. como A3, con 2 us de asimetría entre ida y vuelta;
y compara dos servos (rápido y lento) en la red A2.
Parte B (determinista): construye un paquete RTP AES67 de 2 canales
L24 a 48 kHz y 1 ms, lo vuelve a leer y escribe su SDP.
Parte C (opcional, --red): envía 5 s de ese flujo por el bucle local
(127.0.0.1) y mide la variación del instante de llegada (RFC 3550).
Depende de la máquina: se guarda aparte, en 15_rtp_local.json.

Uso: python laboratorios/15_ptp_aoip.py [--red]
"""
from __future__ import annotations

import argparse
import json
import socket
import struct
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from libro_av import aoip, ptp  # noqa: E402

REDES = {
    "A1": dict(saltos=1, carga=0.05),
    "A2": dict(saltos=4, carga=0.6),
    "A3": dict(saltos=4, carga=0.6, reloj_transparente=True),
    "A4": dict(saltos=4, carga=0.6, reloj_transparente=True,
               asimetria=2e-6),
}
SERVOS = {"rapido": dict(kp=0.7, ki=0.3),
          "lento": dict(kp=0.1, ki=0.01)}


def parte_a(segundos: float = 300.0) -> dict:
    res = {}
    for nombre, red in REDES.items():
        t, th, _ = ptp.simular(segundos=segundos, **red)
        res[nombre] = {"red": red, **ptp.resumen(th, t)}
    for nombre, servo in SERVOS.items():
        t, th, _ = ptp.simular(segundos=segundos, **REDES["A2"],
                               **servo)
        res["servo_" + nombre] = {"servo": servo, **ptp.resumen(th, t)}
    return res


def tono(n: int, fs: int = 48_000, f: float = 1000.0,
         dbfs: float = -20.0, t0: int = 0) -> np.ndarray:
    """Tono en muestras enteras de 24 bits."""
    a = 10 ** (dbfs / 20) * (2 ** 23 - 1)
    k = np.arange(t0, t0 + n)
    return np.round(a * np.sin(2 * np.pi * f * k / fs)).astype(int)


def paquete(seq: int, canales: int = 2) -> bytes:
    n = aoip.muestras_paquete(48_000, 1e-3)
    s = tono(n, t0=seq * n)
    entrelazado = np.repeat(s, canales)        # L, R, L, R...
    return aoip.paquete_rtp(seq, seq * n, 0x1A2B3C4D,
                            aoip.l24(entrelazado))


def leer(p: bytes) -> dict:
    v = p[0] >> 6
    pt = p[1] & 0x7F
    seq, ts, ssrc = struct.unpack("!HII", p[2:12])
    audio = p[12:]
    m = [int.from_bytes(audio[i:i + 3], "big", signed=True)
         for i in range(0, len(audio), 3)]
    return {"version": v, "pt": pt, "seq": seq, "ts": ts,
            "ssrc": ssrc, "bytes_audio": len(audio), "muestras": m}


def parte_b() -> dict:
    p = paquete(7)
    d = leer(p)
    n = aoip.muestras_paquete(48_000, 1e-3)
    ok = d["muestras"][::2] == list(tono(n, t0=7 * n))
    return {"bytes_rtp": len(p), "bytes_audio": d["bytes_audio"],
            "ts": d["ts"], "seq": d["seq"], "muestras_ok": ok,
            "bytes_udp": aoip.udp(48_000, 1e-3, 2),
            "bytes_trama": aoip.trama(48_000, 1e-3, 2),
            "sdp": aoip.sdp("Lab15 estereo", "239.69.1.15", 5004, 2,
                            dominio=127)}


def _receptor(puerto: int, cola) -> None:
    """Proceso aparte (sin compartir el GIL con el emisor)."""
    rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    rx.bind(("127.0.0.1", puerto))
    rx.settimeout(1.0)
    cola.put("listo")
    llegadas = []
    try:
        while True:
            data = rx.recv(2048)
            llegadas.append((time.perf_counter(),
                             struct.unpack("!H", data[2:4])[0]))
    except socket.timeout:
        pass
    cola.put(llegadas)


def parte_c(segundos: float = 5.0, puerto: int = 50415) -> dict:
    """Flujo real por el bucle local: llegada y variación (RFC 3550)."""
    import multiprocessing as mp
    cola = mp.Queue()
    hilo = mp.Process(target=_receptor, args=(puerto, cola))
    hilo.start()
    cola.get()
    tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    n = int(segundos * 1000)
    t0 = time.perf_counter()
    for seq in range(n):
        objetivo = t0 + seq * 1e-3
        while time.perf_counter() < objetivo:   # espera activa: 1 ms
            pass
        tx.sendto(paquete(seq % 65536), ("127.0.0.1", puerto))
    llegadas = cola.get()
    hilo.join()
    t = np.array([a for a, _ in llegadas])
    seqs = [s for _, s in llegadas]
    d = np.diff(t) - 1e-3                 # desvío de cada llegada
    j = 0.0                               # estimador de RFC 3550, 6.4.1
    for x in d:
        j += (abs(x) - j) / 16
    return {"paquetes_enviados": n, "paquetes_recibidos": len(seqs),
            "perdidos": n - len(set(seqs)),
            "llegada_media_ms": float(np.mean(np.diff(t)) * 1e3),
            "desvio_p99_us": float(np.percentile(np.abs(d), 99) * 1e6),
            "desvio_max_us": float(np.max(np.abs(d)) * 1e6),
            "jitter_rfc3550_us": float(j * 1e6),
            "carga_media_1min": __import__("os").getloadavg()[0],
            "llegan_tarde_3ms": int(np.sum(d > 2e-3)),
            "nota": "medida en el bucle local de un PC; depende de la "
                    "máquina y de su carga: no es reproducible"}


def ejecutar(segundos: float = 300.0) -> dict:
    return {"numpy": np.__version__, "segundos": segundos,
            "sync_s": ptp.intervalo(-3), "ptp": parte_a(segundos),
            "rtp": parte_b()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--red", action="store_true")
    a = ap.parse_args()
    r = ejecutar()
    (REPO / "resultados" / "15_ptp_aoip.json").write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    (REPO / "resultados" / "15_flujo.sdp").write_text(
        r["rtp"]["sdp"].replace("\r\n", "\n"))
    print(json.dumps(r["ptp"], indent=1))
    if a.red:
        c = parte_c()
        (REPO / "resultados" / "15_rtp_local.json").write_text(
            json.dumps(c, indent=1, ensure_ascii=False))
        print(json.dumps(c, indent=1, ensure_ascii=False))
