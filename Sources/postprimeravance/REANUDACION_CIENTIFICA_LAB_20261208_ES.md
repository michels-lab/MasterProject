# PostPrimerAvance — reanudación científica desde PC laboratorio, 08-12-2026

## Alcance y entorno
El investigador confirmó que no tiene disponible el disco de la laptop. La PC laboratorio tiene cuatro worktrees oficiales; 19 carpetas históricas archivadas y 518 enlaces comprobados en el traslado. Se conservan aliases, resultados y exclusiones. No se requiere reinstalar ni duplicar checkout. No se ejecutó CFD ni se cambiaron parámetros en esta entrega. La laptop queda diferida, no es un bloqueo del análisis documental ni de la preparación.

## Separación y procedencia
Consulta GitHub durante este corte: A/B/D parten de 3c66e6440298fc0d97a6b1978f46a616da6761e8; main 54 commits por delante y ninguno exclusivo de A/B/D en la comparación de entonces. C parte de 03aad028d2e1b8977f735577d485f242305d3b1b; comparación main respecto a C: 2041 commits por delante, 803 detrás. Los contadores son una fotografía, no un indicador científico. No fusionar C con main ni hacer merges automáticos A/B/D; seleccionar cambios por dependencia, conservar configuración y evidencias históricas. No aplicar la antigua instrucción de ejecutar solver desde laptop al pie de la letra sin resolver la política de ejecución: el investigador puede usar la PC laboratorio para análisis; cualquier CFD nuevo debe explicitar autorización, entorno y caso independiente.

## Hitos independientes y siguiente paquete
- A C3D04 V4/T02 — etapa 9/10, 8/10 (80% hitos operativos). El fallo adaptativo a 0.68 s (51 pasos completos, T negativa en iterado fatal) coexistió con control fijo MPI8 a 0.7 s exitoso y campaña fija 200 s reportada. No repetir control fijo ni cambiar exclusivamente A en una comparación. Próximo paquete: recuperar logs y campos existentes, contrastar series por paso, T/alpha y localización de extremos; diseñar sensibilidad temporal homogénea de A/B con malla y física congeladas antes de autorizar nueva CFD. No confundir checkMesh con independencia.
- B C3D05 — etapa 3/7, 2/7 (29% hitos técnicos). Malla de referencia 270788 celdas, dos adaptativas y fija 200 s. Prioridad: balance discreto metal/molde, sensibilidad temporal de observables y comparación con curva experimental disponible; no recrear malla aceptada ni reconstruir términos ausentes como datos medidos.
- C FS-C08 — lote 12: 4/4 variantes, 75/75 pasos aceptados, 501/757 pasos acumulados únicos y 36/48 variantes completas acumuladas, objetivo 5 microsegundos. No equivale a porcentaje de hitos ni contracción física. Mantener rama propia, documentar cierre de masa y términos CHT pendientes antes de ampliar escala temporal.
- D — etapa de definición, sin registro de hitos adoptado. Distinguir recalescencia por calor latente durante solidificación, calentamiento externo y oscilación numérica; no escoger un modelo ni modificar el solver hasta definir fenómeno, fuente experimental, curva objetivo y balance de energía. No atribuir la meseta de C14 a recalescencia por defecto.

## Cribado comparativo B (relectura de tablas existentes)
Fuente: Analysis/analysis_results/evidence_catalog_20261127/thermal_flow_energy200s_comparison.csv (blob 6f9424dcb759ece59860f218d18824ebff3a7dda), alpha200s_comparison.csv (188fb067f60ca8d34e914570c3ad30f601ac6146), stability200s_comparison.csv (f8015866679bbc9f57e2388e967884c96ab4b9d7). Solo estadísticas reportadas; no análisis independiente de campos.
| Métrica de C14-3DB | Fijo laboratorio | Adaptativo MPI8 cap | Diferencia adaptativo-fijo |
|---|---:|---:|---:|
| T final K | 1237.46 | 1237.55 | +0.09 K |
| Primer T reportado <1423 K, s | 107.8 | 81 | -26.8 s |
| Primer alpha <0.5, s | 41.9 | 42.3 | +0.4 s |
| Primer alpha registrado cero, s | 129.4 | 130 | +0.6 s |
| Integral potencia de frontera J | 149329.478885 | 149319.73201 | -9.746875 J |
| Pasos solver | 200000 | 15013 | -184987 |

La diferencia en cruce de solidus merece revisar la definición exacta de la serie T, redondeo/meseta y cadencia; similitud de T final e integral no prueba convergencia. No confundir primera T bajo umbral con desaparición global de líquido. En fijo y adaptativo B el registro muestra dt máximo 0.001 y 0.02 s respectivamente; cap/uncapped adaptativo muestran ambos 0.02 s efectivo reportado, por lo que no demuestran sensibilidad independiente al tope nominal. No generalizar diferencias de wall time entre máquinas. 

## Siguiente entrega integrada
A/B: construir matriz de fuentes nativas comparables (malla, material, BC, intervalos, definiciones de observables), ejecutar análisis offline de archivos disponibles, revisar incertidumbre/lagunas de cobertura; no repetir muestreo ya existente. C y D mantienen sus contratos separados. Exportaciones FoamLens con tiempos, coordenadas y unidades originales, sin extrapolación. Mantener resultados en runs-postprimeravance/A–D y evidencia histórica inmutable. No modificar hitos hasta prueba observada.

Fuentes de estado: docs/C3D04_CASE_A_STATUS.json, docs/PROJECT_STAGE_STATUS.json, docs/MAESTRIA_STATUS.json, docs/granada/C3D04_A_NATIVE_THERMAL_OBSERVED_20261127_ES.md, docs/review/C3D05_B_FIDELITY_AND_MASS_AUDIT_20261127_ES.md y Sources/postprimeravance/README.md. Esta entrega es preparación y síntesis documental, no validación CFD ni cambio de hitos.
