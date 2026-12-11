"""Laboratorio 7 — curva de transferencia de fotones de un sensor.

Mide la ganancia de conversión (e⁻/DN), el ruido de lectura, el pozo
lleno y el rango dinámico de un sensor con pares de imágenes planas
(una superficie uniforme) a exposiciones crecientes:
  1. resta el nivel de negro (media de imágenes con la tapa puesta);
  2. resta las dos imágenes de cada par, para quitar el ruido fijo
     de patrón (PRNU), y halla la varianza temporal: var(A − B)/2;
  3. ajusta var = media/g + (σr/g)² en la zona lineal, y obtiene g
     de la pendiente;
  4. halla el ruido de lectura con dos imágenes oscuras, que no
     tienen ruido de disparo: σr = g·√(var(N1 − N2)/2);
  5. el pozo lleno es la meseta de la media: donde, por mucha más
     luz que llegue, la señal ya no sube.

Sin cámara, simula un sensor virtual de 12 bits con parámetros
supuestos (no son de ningún modelo comercial): g = 4 e⁻/DN, ruido
de lectura de 3 e⁻, pozo de 15 000 e⁻, negro en 256 DN y una PRNU
del 1 %. El ruido de disparo es de Poisson y la semilla es fija.
Con una cámara: --npz ARCHIVO con dos matrices «a» y «b» por
exposición (crudas, sin curva ni reducción de ruido) y dos imágenes
oscuras, «negro1» y «negro2».

Uso: python laboratorios/07_sensor_ptc.py [--npz ARCHIVO]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import camaras as K  # noqa: E402

SENSOR = {"g_e_dn": 4.0, "lectura_e": 3.0, "pozo_e": 15_000,
          "negro_dn": 256, "bits": 12, "prnu": 0.01}
LADO = 128                            # recorte de 128 × 128 píxeles
EXPOSICIONES = np.geomspace(20, 30_000, 28)   # e⁻ medios por píxel
SEMILLA = 7


def sensor_virtual(sensor: dict, rng):
    """Devuelve una función que «dispara» una imagen de e⁻ medios."""
    prnu = 1 + sensor["prnu"] * rng.standard_normal((LADO, LADO))
    tope = 2 ** sensor["bits"] - 1

    def disparar(e_medios: float) -> np.ndarray:
        e = rng.poisson(np.maximum(e_medios * prnu, 0))
        e = np.minimum(e, sensor["pozo_e"])          # pozo lleno
        e = e + sensor["lectura_e"] * rng.standard_normal(e.shape)
        dn = np.round(e / sensor["g_e_dn"] + sensor["negro_dn"])
        return np.clip(dn, 0, tope)
    return disparar


def analizar(pares, negros) -> dict:
    """Media y varianza temporal de cada par, y ajuste de la PTC."""
    n1, n2 = negros
    b0 = float((n1.mean() + n2.mean()) / 2)
    medias, varianzas, var_una = [], [], []
    for a, b in pares:
        medias.append(float((a.mean() + b.mean()) / 2 - b0))
        varianzas.append(float(np.var(a - b) / 2))
        var_una.append(float(np.var(a)))       # con la PRNU dentro
    medias, varianzas = np.array(medias), np.array(varianzas)
    meseta = float(medias.max())                # pozo lleno, en DN
    lin = (medias > 5) & (medias < 0.7 * meseta)
    g, _ = K.ptc_ajuste(medias[lin], varianzas[lin])
    var_oscura = float(np.var(n1 - n2) / 2)     # lectura + cuantif.
    sr = g * np.sqrt(var_oscura)
    pozo = meseta * g
    return {"medias_dn": medias.round(3).tolist(),
            "varianzas_dn2": varianzas.round(3).tolist(),
            "varianza_una_imagen_dn2": np.round(var_una, 3).tolist(),
            "puntos_ajuste": int(lin.sum()),
            "g_e_dn": round(g, 4), "lectura_e": round(float(sr), 3),
            "var_oscura_dn2": round(var_oscura, 4),
            "pozo_e": round(pozo, 1),
            "rango_pasos": round(K.rango_dinamico(pozo, sr), 3)}


def ejecutar(sensor: dict | None = None) -> dict:
    sensor = sensor or SENSOR
    rng = np.random.default_rng(SEMILLA)
    disparar = sensor_virtual(sensor, rng)
    negros = (disparar(0.0), disparar(0.0))
    pares = [(disparar(e), disparar(e)) for e in EXPOSICIONES]
    r = analizar(pares, negros)
    r.update({"fuente": "sensor virtual", "verdad": sensor,
              "exposiciones_e": EXPOSICIONES.round(2).tolist(),
              "lado_px": LADO, "numpy": np.__version__})
    return r


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    a = ap.parse_args(argv)
    if a.npz:
        d = np.load(a.npz)
        n = len([k for k in d.files if k.startswith("a")])
        pares = [(d[f"a{i}"].astype(float), d[f"b{i}"].astype(float))
                 for i in range(n)]
        r = analizar(pares, (d["negro1"].astype(float),
                             d["negro2"].astype(float)))
        r["fuente"] = str(a.npz)
        salida = REPO / "resultados" / "07_sensor_real.json"
    else:
        r = ejecutar()
        # ejercicio 7: un sensor de pozo más pequeño y menos ruido
        r["sensor_b"] = ejecutar({**SENSOR, "pozo_e": 6000,
                                  "lectura_e": 1.5, "g_e_dn": 1.6})
        salida = REPO / "resultados" / "07_sensor_ptc.json"
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(salida)


if __name__ == "__main__":
    main()
