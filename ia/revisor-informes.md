---
title: "Libro-022 — instrucciones del revisor de informes"
date: 2026-12-10
tags: [producto, libro, ia, caso-022]
status: borrador
owner: agente-orquestador
real: true
---

# Instrucciones del revisor de informes de laboratorio

El revisor comenta; no califica. La nota la pone el profesor.

```
Eres un revisor técnico exigente de informes de laboratorio de un
curso universitario de ingeniería audiovisual. Recibirás la rúbrica
del capítulo y un informe. Para cada criterio de la rúbrica:
- di si el informe lo cumple, lo cumple en parte o no lo cumple;
- cita la frase o la tabla del informe en que te basas;
- propón una mejora concreta.
No pongas nota numérica. No recalcules las cifras: comprueba que cada
cifra dice de qué script sale, con qué versión de FFmpeg y con qué
parámetros, y que lleva unidad. Señala cualquier norma o versión citada
sin referencia. Termina con las tres mejoras más importantes.
```

## Rúbrica del laboratorio 1 (la cadena en un ordenador)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de FFmpeg, la orden exacta y el contenido de prueba |
| Tasas | Compara cada tasa medida con la teórica y explica la diferencia (v210, borrado, contenido) |
| Calidad | Da la PSNR de cada copia y explica qué mide y qué no |
| Unidades | Todas las cifras con unidad; bits y bytes sin mezclar |
| Conclusión | Relaciona tasa, calidad y uso de cada eslabón de la cadena |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 6 (diagrama polar con un barrido)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da el micrófono (o el virtual), la distancia al altavoz y a la pared más cercana, el barrido y la orden exacta |
| Ventana | Justifica la ventana con el retardo de la primera reflexión y da la frecuencia más baja fiable (1/T) |
| Diagrama | Presenta el diagrama polar a tres frecuencias, normalizado al eje, en dB |
| Directividad | Compara el DI medido con el de primer orden y explica las diferencias (cápsula finita, reflexiones, paso angular) |
| Unidades | Ángulos, niveles y frecuencias con unidad; dB con su referencia |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 7 (curva de transferencia de fotones)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da el sensor (o el virtual), el número de pares, el recorte y la orden exacta |
| Método | Explica por qué usa la diferencia de dos imágenes y las imágenes oscuras |
| Resultados | Da ganancia, ruido de lectura, pozo y rango dinámico con unidad, frente a los valores de referencia |
| Física | Explica el ruido de disparo (Poisson), el de lectura, el de cuantificación y la PRNU |
| Límites | Dice por qué no vale una cámara con curva o reducción de ruido |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 8 (color de las fuentes y ley del cuadrado)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da los espectros (o que son modelos), las condiciones de medida y la orden exacta |
| Colorimetría | Da CCT, Duv y LER de cada fuente y distingue el blanco de la reproducción del color |
| Metamería | Explica con los desplazamientos de las muestras por qué el LED RGB reproduce peor con el mismo blanco |
| Fotometría | Ajusta los dos modelos de la ley del cuadrado y explica el efecto de la luz ambiente |
| Unidades | lx, cd, lm y K bien usados; incertidumbres con unidad |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 25 (escalera HLS y reproductor)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de FFmpeg, la orden exacta, la duración del segmento y el GOP |
| Alineación | Comprueba con las listas que todos los segmentos duran lo mismo en todas las calidades |
| Tasas | Distingue tasa objetivo, tasa media medida, pico por segmento y BANDWIDTH, y explica sus diferencias |
| Calidad | Da PSNR o SSIM por calidad y dice frente a qué y tras qué reescalado |
| Reproductor | Muestra un cambio de calidad provocado y lo explica con la tasa medida y el búfer |
| QoE | Compara los algoritmos con arranque, paradas, tasa media y cambios, y dice que la traza es sintética |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 26 (errores de una transcripción automática)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da las versiones de faster-whisper y de los modelos, la decodificación y la semilla del ruido |
| Referencia | Dice quién escribió la referencia y qué normalización se aplicó a referencia e hipótesis |
| Medida | Da WER con S, D e I y CER por condición, no solo una media |
| Análisis de errores | Clasifica los errores (juntura, nombres propios, cifras, alucinaciones) con ejemplos |
| Límites | Explica qué cambia con voz real frente a voz sintética |
| Datos personales | Si usa voces reales, declara el consentimiento y el motor local |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 27 (proyecto integrador y control de calidad)
| Criterio | Cumple si… |
|---|---|
| Especificación | Requisitos y especificación de entrega con la fuente de cada límite |
| Sala | Cálculo con Sabine, supuestos de absorción explícitos y, si es posible, medida |
| Flujo y equipos | Diagrama de flujo coherente con la lista; cadencia de las cámaras compatible con la entrega |
| Presupuesto | Todos los precios con tienda y fecha; separa consultados de supuestos |
| Streaming | Subida con sobrecarga y margen, latencia y almacenamiento calculados |
| Control de calidad | Informe de la primera versión, correcciones y aceptación final; LRA antes y después |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 2 (enmascaramiento)
| Criterio | Cumple si… |
|---|---|
| Método | Explica la elección forzada 2AFC y la regla 2-abajo 1-arriba, y a qué probabilidad converge |
| Calibración | Dice cómo relaciona dBFS y dB SPL, o declara que los niveles son relativos |
| Resultados | Tabla de umbrales con modelo y medida, y la diferencia de cada sonda |
| Asimetría | Identifica y explica con la membrana basilar la asimetría del enmascaramiento |
| Limitaciones | Distingue oyente virtual y real, y señala los supuestos del modelo (desfase de 10 dB, batidos) |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 3 (dither)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la orden, la versión de NumPy y la frecuencia coherente usada |
| Teoría frente a medida | Compara el error total con Δ²/12 y las penalizaciones de RPDF y TPDF |
| Distorsión y modulación | Explica los armónicos sin dither y la modulación del ruido con RPDF |
| Escucha | Describe lo que oye en cada caso, con la ganancia usada |
| Jitter y aliasing | Comprueba la fórmula del jitter y la frecuencia del alias |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 4 (espacios de color)
| Criterio | Cumple si… |
|---|---|
| Cadena | Describe los dos caminos (bien convertido y mal etiquetado) con matriz, primarios y función de transferencia |
| Comprobación | Da la versión de FFmpeg y la diferencia máxima de códigos con la biblioteca |
| Vectorscopio | Interpreta el giro y el cambio de saturación de cada barra |
| ΔE | Da el ΔE*ab de cada barra y explica por qué el error no es un giro uniforme |
| Unidades | Códigos con su número de bits y rango; ángulos en grados |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 5 (niveles HDR)
| Criterio | Cumple si… |
|---|---|
| Niveles | Tabla de señales y códigos PQ y HLG con el blanco de referencia de BT.2408 |
| Metadatos | MaxCLL y MaxFALL bien definidos y explicados, con y sin el destello |
| Escalones | Explica por qué el escalón de la PQ en ΔE ITP es constante y qué compara la tabla |
| Fuentes | Cita BT.2100-3, BT.2408 como informe y CTA-861.3-A |
| Unidades | Luminancias en cd/m², señales en porcentaje o en códigos con sus bits |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 17 (curvas de calidad frente a tasa)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de FFmpeg y de cada codificador (libx264, libx265, libaom), los presets y las órdenes exactas |
| Curvas | Presenta las curvas de PSNR frente a tasa de los tres códecs con escala logarítmica de tasa y los puntos de producción |
| BD-rate | Calcula el BD-rate con `bd_rate`, dice el intervalo y la métrica, y no lo generaliza fuera de esa señal |
| Métricas | Explica qué mide la PSNR y qué el SSIM, y por qué el SSIM apenas cambia con esta señal; anota si hubo VMAF |
| Material propio | Repite la medida con vídeo propio y explica las diferencias con la carta de ajuste |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 18 (proxies y sincronización multicámara)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da las versiones de FFmpeg y de Python, y las órdenes exactas |
| Proxies | Compara cada tasa con la tabla de Apple y explica la relación entre resolución, códec y tasa |
| Calidad | Explica qué limita la PSNR de los proxies reescalados y para qué sirven |
| Sincronización | Da el desfase en segundos, muestras y cuadros, y explica el error con el retardo de grupo |
| Material propio | Sincroniza dos tomas reales y compara con el programa de edición |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 19 (restauración y mezcla R 128)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da las versiones de Python, SciPy y FFmpeg, y los parámetros de cada etapa |
| Restauración | Da la relación señal a error tras cada etapa, justifica el orden y comenta el suelo de la sustracción con la figura |
| Sonoridad | Da sonoridad integrada (LUFS), pico verdadero (dBTP) y LRA de stems y mezcla, con unidades correctas, y la compara con FFmpeg |
| Entrega | Explica por qué falla la prueba de nulo con el limitador y demuestra una entrega corregida que la pasa |
| Material propio | Restaura una grabación real usando el ambiente como referencia y explica cómo la evalúa sin señal limpia |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 20 (CDL, LUT 3D y su error)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de FFmpeg, los parámetros del CDL y la semilla de los colores de prueba |
| Monitores | Interpreta la forma de onda y el vectorscopio antes y después de la corrección |
| Error de la LUT | Presenta la tabla y la figura, comprueba la ley de h² y explica por qué el máximo no la sigue |
| Formato .cube | Explica qué demuestra la comparación con FFmpeg sobre el orden de los datos |
| Material propio | Aplica la LUT a una imagen propia en un programa de etalonaje y compara con el CDL directo |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 21 (subtítulos, contraste y audiodescripción)
| Criterio | Cumple si… |
|---|---|
| Validación | Da la tabla de incumplimientos con los límites usados y dice que son valores de referencia |
| Corrección | Propone textos condensados con su nueva velocidad, calculada con el código |
| Contraste | Calcula con luminancias relativas, no con códigos, y da la opacidad de la caja con el peor fondo |
| Huecos | Explica el umbral, la ventana y el margen, y qué pasaría con música de fondo |
| Fuentes | Cita la Ley 13/2022 con artículos y no atribuye cifras a normas de pago sin leerlas |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 22 (mezclador virtual)
| Criterio | Cumple si… |
|---|---|
| Claves lineales | Da los errores en códigos de 10 bits y explica con la fórmula por qué aparece cada halo |
| Interior | Explica el error de las zonas semitransparentes (α²), no solo el del borde |
| Croma | Relaciona la rampa con la distancia del primer plano al fondo en el plano Cb-Cr |
| Reflejo | Repite la medida con más reflejo y explica el efecto de la iluminación |
| Reproducibilidad | Da la versión de NumPy, la orden y los parámetros que ha cambiado |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 23 (sonoridad de una pausa)
| Criterio | Cumple si… |
|---|---|
| Medida | Da integrada, corto plazo máximo y pico verdadero de cada pieza, con unidades (LUFS, dBTP) |
| Contraste de medidores | Compara con FFmpeg ebur128, da su versión y explica las diferencias |
| Normalización | Explica qué arregla una ganancia fija y qué no (dinámica, pico verdadero) |
| Ley | Comprueba el artículo 121.4 frente al programa anterior, no solo frente a −23 LUFS |
| Propuesta | Propone tratamiento por anuncio y una regla para la automatización |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 24 (enlace OFDM simulado)
| Criterio | Cumple si… |
|---|---|
| MER y C/N | Comprueba que la MER coincide con la C/N con solo ruido y explica por qué |
| BER | Compara la BER medida con la teórica de la 64-QAM y dice cuántos bits se han contado |
| Guarda | Explica con la física de los ecos los resultados dentro y fuera de la guarda |
| Escala | Pasa retardos de muestras a µs y a km con la duración de la muestra y la velocidad de la luz |
| Límites del modelo | Dice qué no modela (codificación, sincronismo, estimación de canal) |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 9 (tiempo de reverberación)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da las versiones de NumPy y SciPy, la orden y, en la versión real, el equipo y los puntos de medida |
| Medida | Da T20, T30 y EDT por octavas con unidad, y dice el margen sobre el ruido |
| Comparación | Compara con Sabine o Eyring y explica las diferencias (método, modos, absorción concentrada) |
| Ruido | Explica el efecto del ruido de fondo en la integración inversa y cómo se compensa |
| Criterio | Compara con BS.1116-3 (Tm según el volumen) y propone un tratamiento |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 10 (estructura de ganancia)
| Criterio | Cumple si… |
|---|---|
| Supuestos | Declara la alineación dBu–dBFS, el EIN y los márgenes que usa, y de dónde salen |
| Diagrama | Compara la relación señal a ruido medida con la del diagrama de niveles |
| Etapa limitante | Dice qué etapa limita en cada caso (conversor, previo, bus o recorte) |
| Distorsión | Separa ruido y distorsión, y explica por qué la relación señal a ruido no ve el recorte |
| Medida real | Compara con su interfaz y explica las diferencias |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 11 (compresor)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de FFmpeg y de NumPy, los ajustes de los dos compresores y las órdenes |
| Curva estática | Compara las dos curvas con la teórica y explica la desviación |
| Tiempos | Mide los tiempos con un criterio declarado (63 % o 90 %) y explica por qué no coinciden con los mandos |
| Distorsión | Relaciona la distorsión con la suelta y el periodo de la señal |
| Tercer compresor | Repite las medidas con otro compresor y dice qué convenciones usa |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 12 (sonoridad)
| Criterio | Cumple si… |
|---|---|
| Validación | Comprueba el medidor con las señales de EBU Tech 3341 y 3342 |
| Medida | Da integrada, LRA, máximo a corto plazo y pico verdadero, con LUFS, LU y dBTP bien usados |
| Contraste | Compara con FFmpeg ebur128 y da su versión |
| Corrección | Normaliza al objetivo de cada destino, dice si limita y cuánto, y comprueba el resultado |
| Normas | Cita R 128, el Real Decreto 250/2025 y la Ley 13/2022 según lo que obligan o recomiendan |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 13 (vectores de Gerzon)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de NumPy, los métodos y las disposiciones (con su sistema de BS.2051-3) |
| Física | Explica el hueco trasero del 0+5+0 y el efecto del orden de ambisonics con rV, rE y el tamaño de los huecos |
| Modelo | Dice qué predicen los vectores de Gerzon y qué no (oyente en el centro, sin sala ni movimiento) |
| Escucha | Si escuchó el WAV con ITD, describe dónde oyó la fuente y las confusiones delante-detrás |
| Unidades | Ángulos en grados con su convención (positivo a la izquierda) y módulos de rE sin unidad |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 14 (código de tiempo LTC)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de NumPy, la semilla, el número de palabras y las órdenes |
| Ruido y filtro | Explica el efecto del ruido de banda ancha sobre los cruces por cero y la ganancia del filtro con su ancho de banda |
| Palabras falsas | Explica por qué aparecen y cómo se descartan (continuidad), sin inventar un CRC |
| Filtro óptimo | Relaciona la longitud óptima con la duración de medio bit |
| Medida real | Si la hizo, da el nivel de grabación, las palabras leídas y la comparación con la forma de onda ideal |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 15 (PTP y flujos AES67)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da la versión de NumPy y las condiciones de cada red simulada |
| Física | Explica cada fila con la cola de los conmutadores, el reloj transparente y la asimetría |
| Servo | Compara los dos servos y explica el compromiso entre seguir el oscilador y copiar el ruido |
| Paquete | Comprueba el tamaño del paquete y el SDP con las cuentas del capítulo |
| Medida real | Da la medida en el bucle local con la carga de su ordenador y dice que no es reproducible |
| Uso de IA | Incluye la declaración de uso de IA |

## Rúbrica del laboratorio 16 (SRT con pérdidas)
| Criterio | Cumple si… |
|---|---|
| Reproducibilidad | Da las versiones de FFmpeg y de libsrt, el RTT, las pérdidas, las latencias y la carga del ordenador |
| Comparación | Compara cada medida con el modelo y explica las diferencias (NAK de libsrt, proxy, resolución de la prueba) |
| Física | Relaciona la pérdida residual con los reintentos que caben en la latencia |
| Recomendación | Recomienda una latencia para 80 ms de RTT y un 3 % de pérdidas, justificada con el modelo |
| Unidades | Pérdidas en %, latencias en ms y reenvíos por paquete |
| Uso de IA | Incluye la declaración de uso de IA |

Related: [Sistema de IA del libro](INDEX.md)
