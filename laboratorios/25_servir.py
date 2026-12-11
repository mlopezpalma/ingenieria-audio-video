"""Sirve el reproductor del laboratorio 25 en http://localhost:8025.

La carpeta laboratorios/25_reproductor/ va en la raíz y los archivos
HLS de ~/.cache/libro022/lab25/ en /media/. Antes hay que ejecutar
python laboratorios/25_escalera_hls.py --conservar.
Uso: python laboratorios/25_servir.py [--puerto 8025]
"""
from __future__ import annotations

import argparse
import functools
import http.server
from pathlib import Path

RAIZ = Path(__file__).resolve().parent / "25_reproductor"
MEDIA = Path.home() / ".cache" / "libro022" / "lab25"


class Manejador(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler
                      .extensions_map,
                      ".m3u8": "application/vnd.apple.mpegurl",
                      ".m4s": "video/iso.segment",
                      ".mp4": "video/mp4"}

    def translate_path(self, path: str) -> str:
        if path.startswith("/media/"):
            return str(MEDIA / path[len("/media/"):].split("?")[0])
        return super().translate_path(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerto", type=int, default=8025)
    a = ap.parse_args()
    if not (MEDIA / "maestra.m3u8").exists():
        raise SystemExit("Falta la escalera: ejecuta antes "
                         "25_escalera_hls.py --conservar")
    h = functools.partial(Manejador, directory=str(RAIZ))
    print(f"http://localhost:{a.puerto}  (Ctrl+C para parar)")
    http.server.ThreadingHTTPServer(("", a.puerto), h).serve_forever()
