"""Laboratorio 26 — medir los errores de una transcripción automática
frente a una referencia humana.

1. Una voz sintética local (Kokoro-82M, voz em_alex, pesos Apache
   2.0) lee el guion de referencia (26_datos/referencia.txt, un
   boletín INVENTADO escrito por los autores).
2. Se le suma ruido rosa con varias SNR (semilla fija).
3. Dos modelos Whisper locales (faster-whisper, tiny y small, int8
   en CPU, decodificación determinista) transcriben cada versión.
4. Se compara cada transcripción con la referencia: WER con S, D e
   I, con y sin normalizar las cifras, y CER.
Nada sale del ordenador: no se llama a ninguna API.
Escribe resultados/26_transcripcion.json; el audio va a
~/.cache/libro022/lab26/.

Uso: python laboratorios/26_transcripcion.py [--modelos tiny,small]
Sin los modelos, usa --solo-medir con tus propias transcripciones.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import medida_ia as M  # noqa: E402

DATOS = Path(__file__).resolve().parent / "26_datos"
CACHE = Path.home() / ".cache" / "libro022" / "lab26"
MODELOS = Path(os.environ.get(
    "LIBRO022_MODELOS",
    Path.home() / ".cache" / "libro022" / "modelos"))
SNR_DB = [None, 20, 10, 5, 0, -5]          # None: sin ruido
FS = 16_000


def sintetizar(texto: str) -> np.ndarray:
    """Voz sintética a 16 kHz (Kokoro trabaja a 24 kHz)."""
    from kokoro_onnx import Kokoro
    from scipy.signal import resample_poly
    k = Kokoro(str(MODELOS / "kokoro" / "kokoro-v1.0.onnx"),
               str(MODELOS / "kokoro" / "voices-v1.0.bin"))
    trozos = []
    for frase in texto.replace(":", ".").split(". "):
        a, sr = k.create(frase.strip(" ."), voice="em_alex",
                         speed=1.0, lang="es")
        trozos += [a, np.zeros(int(0.3 * sr), dtype=a.dtype)]
    a = np.concatenate(trozos).astype(np.float64)
    return resample_poly(a, 2, 3) if sr == 24_000 else a


def transcribir(modelo, audio: np.ndarray) -> str:
    segs, _ = modelo.transcribe(
        audio.astype(np.float32), language="es", beam_size=5,
        temperature=0.0, condition_on_previous_text=False,
        vad_filter=False)
    return " ".join(s.text.strip() for s in segs)


def cargar(nombre: str):
    from faster_whisper import WhisperModel
    for raiz in (MODELOS / "whisper", None):
        try:
            return WhisperModel(nombre, device="cpu",
                                compute_type="int8", cpu_threads=4,
                                download_root=str(raiz) if raiz
                                else None, local_files_only=True)
        except Exception:   # noqa: BLE001  (no está en esa carpeta)
            continue
    raise SystemExit(f"Falta el modelo {nombre}: descárgalo una vez "
                     "con WhisperModel('{nombre}') con red.")


def medir(ref: str, hip: str) -> dict:
    """WER con y sin normalizar cifras, S/D/I y CER."""
    r, h = M.normalizar(ref), M.normalizar(hip)
    a = M.alinear(r, h)
    crudo = M.wer(M.normalizar(ref, numeros=False),
                  M.normalizar(hip, numeros=False))
    errores = [o for o in a["ops"] if o[0] != "="]
    return {"wer": (a["S"] + a["D"] + a["I"]) / a["N"],
            "wer_sin_cifras": crudo, "S": a["S"], "D": a["D"],
            "I": a["I"], "N": a["N"], "cer": M.cer(ref, hip),
            "errores": errores}


def ejecutar(modelos=("tiny", "small")) -> dict:
    import faster_whisper
    ref = (DATOS / "referencia.txt").read_text().strip()
    CACHE.mkdir(parents=True, exist_ok=True)
    voz = sintetizar(ref)
    ruido = M.ruido_rosa(len(voz), semilla=26)
    res = {"faster_whisper": faster_whisper.__version__,
           "voz": "Kokoro-82M v1.0, em_alex",
           "duracion_s": len(voz) / FS,
           "palabras_ref": len(M.normalizar(ref)),
           "ruido": "rosa, semilla 26", "pruebas": []}
    for nombre in modelos:
        mod = cargar(nombre)
        for snr in SNR_DB:
            x = voz if snr is None else M.mezclar(voz, ruido, snr)
            x = x / max(1.0, np.max(np.abs(x)) / 0.9)
            hip = transcribir(mod, x)
            res["pruebas"].append({"modelo": nombre, "snr_db": snr,
                                   "hipotesis": hip,
                                   **medir(ref, hip)})
            print(nombre, snr, round(res["pruebas"][-1]["wer"], 3))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelos", default="tiny,small")
    ap.add_argument("--solo-medir", nargs=2, metavar=("REF", "HIP"),
                    help="mide dos archivos de texto y termina")
    a = ap.parse_args()
    if a.solo_medir:
        m = medir(*(Path(p).read_text() for p in a.solo_medir))
        print(json.dumps(m, ensure_ascii=False, indent=1))
        raise SystemExit
    r = ejecutar(tuple(a.modelos.split(",")))
    salida = REPO / "resultados" / "26_transcripcion.json"
    salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
