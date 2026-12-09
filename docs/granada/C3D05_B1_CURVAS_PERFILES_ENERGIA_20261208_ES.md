# Caso B1 — Granada III/IV: curvas, fase espacial y consistencia de energía latente

**08-12-2026 | Etapa 3/7; 2/7=29% hitos técnicos, no avance de tesis.** Fuente exacta de análisis y QA: `f1dc680cbc5f0a4e388b7aef3af81525b1654eb1`. Rama candidata existente `granada/case-b-200s-offline-20261208`; no merge en main ni en la rama oficial B, no nuevo CFD. Main normativo de alcance: `2f9e2c820c2abc7846adebcc255d382c429ed3e1`.

## Alcance y recuperación

La decisión del investigador mantiene B1 en la física C14 de entalpía-porosidad y análisis térmico; mecanismos D1 fuera de alcance. El marcador de validación que no correspondía a B1 se reemplazó por estado explícito fuera de alcance y regresión. No se alteraron solver, malla, propiedades, frontera, fuentes originales, fases ni datos experimentales. La ejecución de CI 48202065396 falló en realpathSync pasado directamente a Array.map: el índice se convertía en el argumento options; la rama recibió la corrección `b25e59aa40281ecf7eed64435c0f9d495b73f29b`, verificada en 48202237040. Se evitó repetir ese arreglo. Se amplió la CI de pruebas internas a ejecución real de CLI sobre blobs fijados, sin solver.

## 200 s: curvas y derivadas

C14-3DB fijo lab, adaptativo con/sin tope MPI8: 15 series, 30015 filas fuente, 6003 filas sincronizadas (2001 por variante), coordenada (0.0259,-0.02,0.0259) m. Datos de preview a 0.1 s, no reloj nativo. Fuente `case_b_200s_cooling.mjs` y [CSV/SVG/JSON](../../analysis_results/evidence_catalog_20261127/case_b_cooling_20261208). Dos métodos, diferencias centradas y mínimos cuadrados cuadráticos locales; ventanas totales 0.2/1/2/5 s, extremos ausentes, sin extrapolación. Se sincronizan T, fase local/volumétrica, velocidad y potencia latente del metal (no local). Primer descenso observado de alpha volumétrico a 0.3 s, local a 3.6 s y 1472.97 K, próximo a liquidus prescrito 1473 K; no es TAS experimental ni nucleación independiente. Máximo de enfriamiento local fijo, ajuste cuadrático: 33.65/26.104/17.433/7.992 K/s según ventana. Ventana 5 s reduce pico ~76%, sin afirmar que ventana corta sea verdad física. Pico de potencia latente 1085.812/1080.061/1080.064 W a 7/7.1/7.1 s. Primera desaparición local de líquido 114.5/116.9/116.9 s; volumétrica 129.4/130/130 s. Ventanas exploratorias descriptivas, no criterios de aceptación física.

## 200 s: tasas y energía

[Rate audit](../../analysis_results/evidence_catalog_20261127/case_b_rate_audit_20261208.json), `case_b_200s_rate_audit.mjs`: seis series nuevas (metalMeanCoolingRate y metalMeanSolidificationRate), tres series de entalpía sensible reutilizadas, 18009 filas de reducciones y 6003 filas CSV preexistentes; no sumar como datos independientes. CI comprobó SHA256 de researchDiagnostics, castIron, fvModels contra declaración del reporte archivado. En source C14: coolingRate=-ddt(T), solidificationRate=-ddt(alpha1), P_latente=integral(rho*L*solidificationRate). rhoConst=6820 kg/m3, Cp=827 J/(kg K), L=228600 J/kg, volumen de cabecera redondeado 4.797540e-5 m3. C_ref=270.587972556 J/K, E_L_ref=74796.1433208 J.
 
| Modo | Integral P_L (J) | Diferencia vs E_L_ref (J) | Integral tasa fase - delta f_l | Integral tasa térmica - caída inferida H/C (K) |
|---|---:|---:|---:|---:|
| fijo | 74802.855766 | 6.712445 | 0.0000896685 | -0.673007 |
| cap | 74881.397969 | 85.254648 | 0.0011397493 | -0.909145 |
| uncap | 74884.787524 | 88.644203 | 0.0011850720 | -0.920892 |

Máxima discrepancia puntual P_L - E_L_ref*meanSolidificationRate: 0.000928/0.000800/0.000841 W. La coincidencia es coherencia algebraica del diagnóstico construido con los mismos campos, no validación independiente de calor latente. Trapecio sobre 0.1 s: 0–1 s domina la discrepancia de temperatura integral, no atribuir causa sin reloj nativo. En fijo a 80 s, tasa volumétrica 0.6403785 K/s vs tasa de sonda 0.0181818 K/s (cuadrático 1 s); diferente soporte espacial y operador temporal. No inferir residual discreto, cierre conjugado ni propiedades experimentales.

## 10 s histórico: análisis espacial

Separado de 200 s: fuente corregida `8f8135876275434363f8cd37a32f73190417f578`, reporte blob `483ffaa77a24e3fbbda6f6e3b28d564dfed08e0b`. [Tamiz 17 archivos/1300 puntos](../../analysis_results/evidence_catalog_20261127/case_b_spatial_10s_20261208/summary.json): 11 estados enteros verticales y 5/10 s para alturas 10/20/30 mm. El nuevo ejecutor `case_b_spatial_timeline.py` verificó cada blob del commit y procesó los 101 estados reales de cuatro líneas principales: 404 archivos, 290 estaciones, 29290 filas, 1160 combinaciones estación/umbral, 1616 métricas línea-tiempo-umbral y 741 intervalos espaciales de cruce. Los 17 archivos del tamiz son subconjunto, no 404 adicionales. Derivadas centradas T de ventanas 0.2 y 1 s, bordes ausentes; se conserva posición real, no completar periferia faltante ni estimar centro exacto fuera de la cuadrícula.
 
| Línea | Primera muestra con alpha<=0.9 (s) | Estaciones que alcanzan el umbral hasta 10 s |
|---|---:|---:|
| vertical central | 3.3 | 12/80 |
| altura 10 mm | 3.9 | 25/68 |
| altura 20 mm | 5.9 | 12/70 |
| altura 30 mm | 8.7 | 6/72 |

Umbrales 0.99/0.9/0.8/0.5 descriptivos, no fase de austenita identificada. Vertical a 5 s cruce de 0.9 entre 2.25–2.75 mm desde base; a 10 s entre 5.75–6.25 mm. A 10 s temperaturas mínima/máxima 1421.96/1456.83, 1432.92/1467.87, 1440.75/1471.13 K a 10/20/30 mm. Media f_l lineal 0.8987663/0.9454277/0.9622798. No área/volumen ni topología 3D. Primer cruce observado no garantiza continuidad entre muestras ni después de 10 s. 13 líneas adicionales no incluidas en este análisis temporal integral.

## QA, salida y reproducibilidad

- [CI exacta de cierre 48204255131](https://github.com/michels-lab/MasterProject/actions/runs/48204255131): ambos jobs SUCCESS. 15+16+41+7+5 comprobaciones JS, 4 Python timeline y 19 regresiones Python preexistentes =107; replay cuatro CLI con datos reales publicados, comparación 6003 filas, resultados JSON y tres SHA256 de definiciones. Segundo job extracción histórica 404 blobs y artefacto.
- [Artefacto final](https://github.com/michels-lab/MasterProject/actions/runs/48204255131/artifacts/16238085026) (retención hasta 2027-01-08T01:22:27Z); ZIP SHA256 declarado en API sha256:13064f61d19736bc45b06dc2a34df9087dc5c066a7e8a87b66ebc83225e09c21, 1145472 bytes. [Recibo durable](../../analysis_results/evidence_catalog_20261127/case_b_spatial_timeline_receipt_20261208.json) contiene hashes de cuatro CSV y resultados, repetidos idénticamente en dos ejecuciones. Artefacto no descargado/rehash fuera de CI. Regenerable desde el commit histórico con `python3 analysis_tools/case_b_spatial_timeline.py HISTORICAL_CHECKOUT NEW_OUT`; no tocar worktree activo. CSV de historias, eventos, métricas y brackets, JSON de provenance. Importación real en FoamLens aún no verificada.
- 0 issues no-PR y 10 PR draft abiertos (2 apilados) al inicio; no se abrió rama/PR adicional, no merge automático ni release de aplicación. Main contiene solo aclaración de alcance; rama científica candidata permanece aislada. Rama oficial B y WSL no se modificaron. No se cerraron G3–G7 ni se declara independencia/validación experimental.

Siguiente: recuperación de perfiles nativos 200 s y tablas/almacenamiento del molde con el recuperador existente; comprobar materiales auténticos JMatPro y QuickCup. No repetir análisis histórico ni CFD para exportación. Conservar ocho fundiciones previstas como diseño, no mediciones. 
