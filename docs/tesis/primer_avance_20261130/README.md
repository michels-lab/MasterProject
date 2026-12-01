# Primer avance de tesis — noviembre de 2026

**Registro documental de corte: 30-11-2026.** No sustituye al Word original ni al estado científico vivo del repositorio.

> **Revisión editorial en curso (30-11-2026):** consultar la [bitácora de correcciones](BITACORA_CORRECCIONES_ES.md) antes de modificar el manuscrito. Corte inicial C01–C20; el Word permanece intacto. Este registro histórico conserva los datos originales.

## Fuente y alcance

- Fuente: `Primer Avance de Tesis - Michel Duarte.docx`, versión 1, 22 páginas, portada fechada noviembre de 2026.
- Título: **Efecto del contenido de azufre y del carbono equivalente sobre la temperatura de solidificación de la austenita proeutéctica en hierros grises con manganeso controlado**.
- CINVESTAV Unidad Saltillo; Ingeniería Metalúrgica; directores Dr. Manuel de Jesús Castro Román y Dr. Edgar Iván Castro Cedeño.
- [Transcripción de la capa textual de las 22 páginas](TRANSCRIPCION_DOCUMENTO_ES.txt): copia de la extracción, sin corregir ni reinterpretar el documento. [Datos tabulados del corte](DATOS_REPORTADOS.json).
- El DOCX binario y las figuras originales no están disponibles mediante la vía de acceso actual. Las fórmulas embebidas de Word que no aparecen en el texto, las imágenes y los detalles gráficos del cronograma están pendientes de archivarse. No reconstruirlos de memoria ni presentar esta transcripción como copia facsimilar.
- Todos los resultados de este registro se atribuyen al documento; no son una nueva ejecución ni una comprobación independiente de logs o campos. No confundir las cuatro configuraciones de **300 s** con la [campaña de 200 s](../../MAESTRIA_RESULT_MANIFEST_INDEX_20261127.json), ni con la línea de contracción FS-C08.
- El [plan de presentación del 27-11](../../PRIMER_AVANCE_TESIS_PLAN_PRESENTACION_20261127_ES.md) es un antecedente histórico, no reemplaza las cifras ni las configuraciones de este corte.

## Índice por página impresa

| Página | Contenido |
|---|---|
| Portada, 1 | Identificación e índice |
| 2 | Resumen |
| 3 | Introducción, antecedentes, objetivo general, CE y Fourier |
| 4 | Diseño experimental, metodología y QuickCup |
| 5 | Propiedades termofísicas |
| 6–7 | Ecuaciones gobernantes, entalpía–porosidad |
| 8–9 | Condiciones iniciales y de frontera |
| 10–11 | Geometría, mallado y figura 2 |
| 12 | Configuración numérica, Courant y sensibilidad a relajación |
| 13 | Curvas de enfriamiento y tiempo de ejecución |
| 14–16 | Evolución de fase, sensibilidad, velocidad y perfiles |
| 17 | Extracción de calor y balance aproximado |
| 18 | Verificación físico-numérica |
| 19 | Conclusiones y prospectiva |
| 20 | Evolución temporal del proyecto |
| 21 | Referencias |

Se utiliza la numeración visible de las páginas, no se modifica el índice original aunque sus entradas difieran de la paginación efectiva.

## 1. Propósito y diseño experimental (tablas 1 y 2)

Evaluar el efecto de S y CE sobre TAS mediante JMatPro, OpenFOAM, análisis térmico experimental Newton/Fourier y caracterización MO, MEB-EDS y MET en muestras seleccionadas. CE 3.9 y 4.2; S 0.05 y 0.13 % en peso; Mn controlado mediante cálculo termodinámico; dos fundiciones independientes por combinación, ocho previstas. Niveles de S asociados a inducción y cubilote. Antecedente Estrada Guzman (2022): pseudocalor específico; el avance incorpora cantidad de movimiento, convección natural, advección y resistencia de zona pastosa. No presupone recalescencia.

| Propiedad | Metal | Molde de sílice |
|---|---:|---:|
| Densidad, kg/m³ | 6820 | 1500 |
| Capacidad calorífica, J/(kg K) | cp=827 | cv=700 |
| Viscosidad, Pa s | 0.0055 | — |
| Pr | 0.14 | — |
| Conductividad, W/(m K) | 32.49 (mu cp/Pr) | 2 |

Propiedades constantes de referencia para las cuatro simulaciones. El documento indica que se obtuvieron mediante JMatPro cp(T), k(T), rho(T), solidus, liquidus, calor latente y fracciones de fase por composición; no son las propiedades calibradas utilizadas en las cuatro corridas. Las composiciones aún no están representadas.

## 2. Formulación física y condiciones (ecuaciones 1–12, tablas 3–4)

OpenFOAM 14 Foundation; `foamMultiRun`, módulos `fluid` (metal), `solid` (molde); volúmenes finitos, CHT y entalpía–porosidad. Masa y momento (3–4), energía del metal (5) y del molde (6), fuente latente (7), resistencia Darcy (8), relación de equilibrio (9), actualización de fase (10), Cauchy con radiación (11) e interfaz resistiva (12). Ecuaciones 1–2: carbono equivalente y ley de Fourier con aproximación de dos termopares. Remitirse al original para las fórmulas embebidas no capturadas.

- Campo `phaseChangeSource:alpha1` = fracción líquida; fs=1-fl; H=h+L fl; L=228600 J/kg. Disminuir fl libera calor y aumenta amortiguamiento. Cu=1e5 kg/(m³ s), q=1e-3; rho_ref=6820 kg/m³, beta=1.13e-4 K^-1. TS=1423 K, TL=1473 K, alpha_e=0.8, relajación omega=0.1. Parámetros prescritos; transformación eutéctica isotérmica idealizada, sin cinética de nucleación; alpha_e requiere validación.
- Metal inicialmente T=1500 K, U=(0,0,0), p y p_rgh=100000 Pa, fl=1; molde 300 K; ambiente 300 K; gravedad (0,-9.81,0) m/s².
- Superficie superior: slip, fixedFluxPressure, Cauchy con hc=10 W/(m² K) y emisividad 0.3; exterior del molde: hc=10, emisividad 0.5; constante Stefan–Boltzmann 5.670374419e-8 W/(m² K⁴).
- Interfase metal/molde: noSlip, fixedFluxPressure, coupledTemperature, capa equivalente delta=0.0002 m y kc=0.1 W/(m K), Ri=0.002 m² K/W, conductancia 500 W/(m² K). No es un hueco calculado dinámicamente. pRefValue=100 kPa, dominio cerrado; referencia 2D dentro de celda; empty transversal 2D, fronteras físicas 3D. Volumen metálico fijo, sin contracción volumétrica calculada.

## 3. Geometría y discretización (tabla 5, figura 2)

2D: sección 40×40 mm extruida 10 mm en z con una celda transversal, paredes de 7 mm, base 15 mm, seis bloques blockMesh. 3D: SolidWorks STEP, fragmentación OpenCASCADE en Gmsh, HEX8, MSH2, gmshToFoam, splitMeshRegions. Malla B conforme seleccionada con ambos esquemas completos.

| Magnitud | 2D | 3D |
|---|---:|---:|
| Celdas metal | 6400 | 92200 |
| Celdas molde | 5480 | 178588 |
| Total | 11880 | 270788 |
| Volumen metal, cm³ | 16.00 | 47.98 |
| Área contacto, cm² | 12.00 | 63.49 |
| Área/volumen, m^-1 | 75.00 | 132.34 |
| Sonda central (x,y,z), mm | (20,20,5) | (25.9,-20,25.9) |

Ambas sondas a 20 mm de la base; no son posiciones geométricamente equivalentes. No independencia de malla demostrada.

## 4. Controles y sensibilidad (tablas 6–7)

Euler, laminar, PIMPLE, tres correctores externos y dos internos de presión en 2D. Tolerancias configuradas, no residuos observados: prgh 1e-7, U 1e-8, h 1e-9, e 1e-6. Correctores de energía declarados no garantizan ejecución. Paso fijo 0.001 s; adaptativo inicial 0.001 s, maxCo=0.25, maxDeltaT=0.025 s. Cuatro corridas de 300 s, MPI8. Comparación en 3001 estados comunes cada 0.1 s; Courant local máximo **muestreado**, no todos los pasos.

| Configuración | Pasos | Máx Co muestreado |
|---|---:|---:|
| 2D fijo | 300000 | 0.065050 |
| 2D adaptativo | 16029 | 0.252175 |
| 3D fijo | 300000 | 0.267054 |
| 3D adaptativo | 20013 | 0.250100 |

Reducción de pasos 94.66% y 93.33%. Cribado 2D 10 s omega 0.10/0.25: T central 1464.19/1464.22 K; fl 0.964815/0.964914; Co 0.0650864/0.0651054; máximo delta T 0.05 K, RECM 0.0201 K. Pendiente estudiar fase y campos.

## 5. Resultados 300 s (tablas 8–11)

| Magnitud | 2D fijo | 2D adapt. | 3D fijo | 3D adapt. |
|---|---:|---:|---:|---:|
| Tiempo de pared acumulado solver, s | 36758.19 | 667.40 | 86917.18 | 9653.78 |
| Primera media volumétrica fl=0, s | 275.0 | 275.8 | 129.4 | 130.0 |
| Primera sonda central fl=0, s | 272.8 | 274.8 | 114.5 | 116.9 |
| T central final, K | 1363.60 | 1363.54 | 1108.64 | 1108.71 |
| Sólido volumétrico final, % | 100 | 100 | 100 | 100 |
| U central máxima, mm/s | 10.41 | 10.23 | 23.07 | 23.05 |
| U central final, mm/s | 0.000377 | 0.000377 | 0.001786 | 0.001795 |
| Calor saliente, kJ | 38.275 | 38.284 | 183.246 | 183.242 |
| Pérdida sensible, kJ | 13.364 | 13.370 | 108.626 | 108.605 |
| Calor latente, kJ | 24.945 | 24.945 | 74.796 | 74.796 |
| Diferencia relativa absoluta, % | 0.091 | 0.081 | 0.096 | 0.087 |
| Calor saliente por masa, kJ/kg | 350.76 | 350.84 | 560.06 | 560.04 |
| Potencia saliente final, W | 86.28 | 86.26 | 294.07 | 294.09 |

Aceleración observada 55.08× y 9.00×; equipos y escritura diferentes, no benchmark controlado. Masas aproximadas 0.10912 y 0.32719 kg (la segunda estimada desde inventario sensible inicial común por masa). 3D: 76.5% más área/volumen y ~60% más calor por masa; no atribuir diferencias únicamente a dimensionalidad.

| Sensibilidad temporal | 2D | 3D |
|---|---:|---:|
| RECM T central, K | 0.755 | 0.634 |
| Máx abs delta T central, K | 4.100 | 4.480 |
| Máx abs delta fl central | 0.271191 | 0.337844 |
| Máx abs delta fl volumétrica | 0.003330 | 0.005453 |
| Diferencia abs T final, K | 0.06 | 0.07 |

No independencia temporal demostrada. El cero de fracción líquida es un registro de la ley de cambio de fase, no una medición ni una determinación de TAS. Velocidad residual por Darcy finito; velocidades centrales, no máximos globales.

## 6. Posprocesamiento y verificación

Perfiles horizontales a 10,20,30 mm y vertical central; 3D añade nueve horizontales a 45°,90°,135° y cuatro verticales desplazados 10 mm del centro. Total 4 principales 2D y 17 3D más línea próxima a tapa a 39.75 mm en ambos. 80 puntos configurados por línea; 68–72 interiores en barridos horizontales axiales 3D. Campos: temperatura, velocidad, presión, densidad, fracción líquida, gradientes, vorticidad, tasas de enfriamiento/solidificación, fuente latente, diagnósticos de flujo, Darcy, flotación, deformación y Courant. Análisis espacial detallado pendiente.

- Masa: topFlow, suma de valores absolutos de phi por cara; 80 caras superiores 2D, F=0 en registros 0.1–10 s, U normal nula a 0.1,5,10 s; continuidad acumulada 4.44e-13 a 10 s (no equivale a masa perdida).
- Interfaz 3D: 101 estados 0–10 s, copia de posprocesamiento con interpolación armónica sin repetir flujo/solidificación; 12636 pares de caras, áreas iguales, normales opuestas. A 10 s Pmetal=1581.565 W, Pmolde=-1581.538 W; desajuste integrado 0.0263 W, suma absoluta por cara 1.870 W.
- Energía: surfaceFieldValue y volFieldValue; integración trapezoidal cada 0.1 s, 3001 registros; inventario sensible ponderado por rho y latente m L (1-media fl). Diferencia menor a 0.10% en los cuatro modelos. No es cierre discreto de balances metal–molde ni validación experimental.

## 7. Inventario de figuras y ecuaciones

| Figura | Contenido según el pie de figura |
|---|---|
| 1 | Copa QuickCup de referencia geométrica |
| 2 | Malla 3D conforme metal y molde, Gmsh |
| 3 | T central 0–300 s, muestras cada 5 s; umbrales prescritos |
| 4 | Fracción sólida volumétrica 0–300 s, muestras cada 5 s |
| 5 | Fracción líquida central 0–300 s; 5 s, y 0.5 s entre 95–120 s (3D) y 250–275 s (2D) |
| 6 | Fracción líquida central 3D 100–125 s, 51 muestras cada 0.5 s |
| 7 | Cronograma agosto 2026–agosto 2027; completadas verde, pendientes/programadas naranja claro |

Las ecuaciones (1)–(16) se identifican en la transcripción. Fórmulas completas de (5), (13), (15) y expresiones visibles en el texto están preservadas; las otras fórmulas embebidas no se extrajeron completas. El texto hace referencia a tabla 12 del cronograma, no recuperada como tabla en la extracción. No se infieren celdas ni fechas específicas del gráfico.

## 8. Conclusiones, pendientes y control documental

- Metodología preliminar acoplada y cuatro configuraciones completadas según documento; no conclusión metalúrgica definitiva.
- Completar sensibilidad espacial y temporal de fase local, Courant de todos los pasos, relajación y campos, perfiles a distintas posiciones, comprobaciones numéricas.
- Incorporar las propiedades por composición; realizar ocho fundiciones, contrastar Newton/Fourier y caracterizar microestructura para evaluar TAS.
- Validar condiciones térmicas nominales, alpha_e, duración eutéctica y el modelo contra experimentos. El documento no acredita contracción ni cierre energético discreto global.
- Referencias bibliográficas completas preservadas en la transcripción, página impresa 21.
- Próximo hito documental: recuperar Word original y sus siete figuras, ecuaciones y cronograma; establecer correspondencia de cada una de las cuatro corridas de 300 s con sus ramas/commits, logs, archivos y manifiestos nativos. No asignar SHA de las campañas de 200 s como evidencia de 300 s sin comprobación.
- No se modificaron casos, mallas, solver ni datos CFD; no se alteran los porcentajes de hitos científicos ni los estados previos de ejecución.

