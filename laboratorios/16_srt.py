"""Laboratorio 16 — SRT con pérdidas y retardo simulados.

Parte A (determinista): simula la retransmisión con plazo (libro_av.arq)
para varias pérdidas y latencias, con un RTT de 40 ms. Escribe
resultados/16_arq.json.
Parte B (real, --real): envía por SRT un vídeo de prueba con FFmpeg
(emisor en modo caller, receptor en modo listener) a través de un
proxy UDP escrito en Python que retrasa y pierde paquetes, sin
privilegios de administrador. Cuenta en el proxy los paquetes de
datos, los reenvíos y los NAK, y qué paquetes llegan al receptor
dentro de su plazo (la latencia configurada en SRT). La red real no
es determinista: escribe resultados/16_srt_real.json con la versión
de FFmpeg y de libsrt.

Uso: python laboratorios/16_srt.py [--real] [--segundos 8]
"""
from __future__ import annotations

import argparse
import heapq
import json
import random
import select
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from libro_av import arq  # noqa: E402

CACHE = Path.home() / ".cache" / "libro022" / "lab16"
RTT = 0.040
PERDIDAS = (0.0, 0.02, 0.05, 0.10)
LATENCIAS = (1, 2, 4)            # múltiplos del RTT


def parte_a() -> dict:
    res = {}
    for p in (0.01, 0.02, 0.05, 0.10, 0.20):
        for m in (1, 2, 3, 4, 6):
            res[f"{p}_{m}"] = arq.simular(p, m * RTT, RTT,
                                          paquetes=100_000)
    return res


class Proxy(threading.Thread):
    """Proxy UDP entre emisor y receptor SRT: retarda cada datagrama
    RTT/2 y lo pierde con probabilidad p (no el saludo inicial)."""

    def __init__(self, puerto_in, puerto_rx, p, rtt, semilla=16):
        super().__init__(daemon=True)
        self.a = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.a.bind(("127.0.0.1", puerto_in))
        self.b = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.b.bind(("127.0.0.1", 0))
        self.rx = ("127.0.0.1", puerto_rx)
        self.tx = None
        self.p, self.d = p, rtt / 2
        self.rng = random.Random(semilla)
        self.cola = []
        self.fin = False
        self.c = {"datos": 0, "reenvios": 0, "nak": 0, "tirados": 0,
                  "control": 0}
        self.visto = {}        # nº de secuencia -> primera vez que sale
        self.llega = {}        # nº de secuencia -> primera entrega

    def contar(self, data: bytes) -> bool:
        """Cuenta el paquete; devuelve si se puede perder."""
        w0 = int.from_bytes(data[0:4], "big")
        if w0 >> 31:                                   # control
            tipo = (w0 >> 16) & 0x7FFF
            self.c["control"] += 1
            if tipo == 3:
                self.c["nak"] += 1
            return tipo not in (0, 5)                  # saludo, cierre
        w1 = int.from_bytes(data[4:8], "big")
        self.visto.setdefault(w0, time.perf_counter())
        self.c["datos"] += 1
        if (w1 >> 26) & 1:                             # bit R
            self.c["reenvios"] += 1
        return True

    def run(self):
        while not self.fin:
            espera = 0.002
            if self.cola:
                espera = max(0.0, min(espera, self.cola[0][0]
                                      - time.perf_counter()))
            listos, _, _ = select.select([self.a, self.b], [], [],
                                         espera)
            ahora = time.perf_counter()
            for s in listos:
                data, de = s.recvfrom(65535)
                if s is self.a:
                    self.tx = de
                    destino = (self.b, self.rx)
                else:
                    destino = (self.a, self.tx)
                if self.contar(data) and self.rng.random() < self.p:
                    self.c["tirados"] += 1
                    continue
                heapq.heappush(self.cola, (ahora + self.d,
                                           id(data), data, destino))
            while self.cola and self.cola[0][0] <= time.perf_counter():
                _, _, data, (sock, dst) = heapq.heappop(self.cola)
                if dst:
                    sock.sendto(data, dst)
                    if dst == self.rx and not data[0] >> 7:
                        seq = int.from_bytes(data[0:4], "big")
                        self.llega.setdefault(seq, time.perf_counter())


def ffmpeg_version() -> str:
    return subprocess.run(["ffmpeg", "-version"], capture_output=True,
                          text=True).stdout.split("\n")[0]


def libsrt_version() -> str:
    r = subprocess.run(["ldd", shutil.which("ffmpeg")],
                       capture_output=True, text=True).stdout
    return next((ln.split()[0] for ln in r.splitlines()
                 if "libsrt" in ln), "desconocida")


def una_prueba(p: float, latencia: float, segundos: float,
               puerto: int) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    tx, rx = CACHE / "tx.ts", CACHE / "rx.ts"
    prx = Proxy(puerto, puerto + 1, p, RTT)
    prx.start()
    lat_us = int(latencia * 1e6)
    receptor = subprocess.Popen(
        ["ffmpeg", "-hide_banner", "-y", "-i",
         f"srt://127.0.0.1:{puerto + 1}?mode=listener&latency={lat_us}",
         "-c", "copy", "-f", "mpegts", str(rx)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    emisor = subprocess.run(
        ["ffmpeg", "-hide_banner", "-y", "-re", "-f", "lavfi", "-i",
         "testsrc2=size=1280x720:rate=25", "-t", str(segundos),
         "-c:v", "libx264", "-preset", "veryfast", "-b:v", "3M",
         "-maxrate", "3M", "-bufsize", "1M", "-g", "25",
         "-pix_fmt", "yuv420p", "-f", "tee", "-map", "0:v",
         f"[f=mpegts]{tx}|[f=mpegts]srt://127.0.0.1:{puerto}"
         f"?mode=caller&latency={lat_us}&pkt_size=1316"],
        capture_output=True, text=True, timeout=segundos + 30)
    try:
        receptor.wait(timeout=5)
    except subprocess.TimeoutExpired:
        receptor.terminate()
        receptor.wait(timeout=5)
    prx.fin = True
    prx.join(timeout=2)
    c = prx.c
    # se descarta el último segundo: al cerrar, FFmpeg vacía su búfer
    # de golpe y la conexión se corta antes de que lleguen los reenvíos
    fin = max(prx.visto.values()) - 1.0
    visto = {k: t for k, t in prx.visto.items() if t < fin}
    originales = len(visto)
    # a tiempo: la primera copia llega antes del plazo del receptor
    ret = [prx.llega[k] - t for k, t in visto.items()
           if k in prx.llega]
    a_tiempo = sum(1 for x in ret if x <= latencia)
    return {"p": p, "latencia_s": latencia, "rtt_s": RTT,
            "emisor_ok": emisor.returncode == 0,
            "originales": originales, **c,
            "a_tiempo": a_tiempo,
            "residual": 1 - a_tiempo / max(originales, 1),
            "nunca": originales - len(ret),
            "retardo_p99_s": (float(np.percentile(ret, 99))
                              if ret else 0.0),
            "reenvios_por_paquete": c["reenvios"] / max(originales, 1)}


def parte_b(segundos: float = 8.0) -> dict:
    res = {"ffmpeg": ffmpeg_version(), "libsrt": libsrt_version(),
           "segundos": segundos, "pruebas": {}}
    puerto = 47000
    for p in PERDIDAS:
        for m in LATENCIAS:
            if p == 0 and m != 4:
                continue
            res["pruebas"][f"{p}_{m}"] = una_prueba(p, m * RTT,
                                                    segundos, puerto)
            puerto += 2
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--segundos", type=float, default=8.0)
    a = ap.parse_args()
    r = {"numpy": np.__version__, "rtt_s": RTT, "arq": parte_a()}
    (REPO / "resultados" / "16_arq.json").write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    print("parte A escrita")
    if a.real:
        if shutil.which("ffmpeg") is None:
            raise SystemExit("hace falta FFmpeg con soporte de SRT")
        b = parte_b(a.segundos)
        (REPO / "resultados" / "16_srt_real.json").write_text(
            json.dumps(b, indent=1, ensure_ascii=False))
        for k, v in b["pruebas"].items():
            print(k, round(v["residual"], 4), v["originales"],
                  v["reenvios"], v["nak"], v["tirados"])
