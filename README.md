# Ingeniería de audio y vídeo — código del libro

Código de *Ingeniería de audio y vídeo*: Estudio, edición y broadcast, con laboratorios y tutor de IA, de M López Palma y Javier Gago. Licencia MIT (archivo [LICENSE](LICENSE)).

## Qué hay
- **calculos/**: las cifras del libro: cada `capNN.py` calcula los números que el texto imprime (el libro no pone a mano ninguna cifra calculada).
- **datos/**: los datos de ejemplo (sintéticos salvo que el archivo diga otra cosa).
- **ejercicios/**: el código de las soluciones de los ejercicios.
- **figuras/**: los programas que dibujan las figuras.
- **ia/**: el kit de IA de cada capítulo: instrucciones, tarjetas y catálogos de errores típicos (`ia/errores/`, borrador pendiente de revisión de los autores).
- **laboratorios/**: los laboratorios de cada capítulo.
- **libro_av/**: el paquete Python del libro.
- **resultados/**: las salidas de referencia de los programas.
- **tests/**: las pruebas automáticas (`pytest`).

## Empezar
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q tests
```
Cada capítulo del libro dice qué programa de este repositorio usa y con qué orden se ejecuta. Las erratas y las actualizaciones se publican aquí.

## Datos de terceros
- `datos/CIE_xyz_1931_2deg.csv`: funciones de igualación de color CIE 1931 (observador de 2°), de la Comisión Internacional de la Iluminación (CIE), con licencia CC BY-SA 4.0. El archivo se distribuye sin modificar y conserva su licencia; el resto del repositorio es MIT. Véase [datos/LICENCIA-CIE.md](datos/LICENCIA-CIE.md).
