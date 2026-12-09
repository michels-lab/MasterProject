# Caso B — Granada II: extremos espaciales, velocidad y recuperación nativa (08-12-2026)

**Etapa 3/7; 2/7 = 29% de hitos técnicos, sin cambio científico.** Continuación de [Granada I](C3D05_B_200S_UMBRAL_FASE_ENERGIA_20261208_ES.md). Main observado `a5fa919769073a3c231c825673e8eaed692043d0`; Main Repo al inicio `9bfa85b20e728118baed1ca5e93fe8df5b945c1c`. Rama oficial B `postprimeravance/caso-b-gmsh`: base `3c66e644`, 57 commits detrás de main, sin commits exclusivos al consultar. Se conserva la candidata anterior `granada/case-b-200s-offline-20261208`, base de esta Granada `9b258a913d6835eb21daf96380df902888f5f696`, sin nuevas ramas, merge, remallado ni actualización de worktrees activos. Los 10 PR abiertos observados no se modificaron; A/C/D y trabajos de otros agentes excluidos.

## Entregable 1: análisis de extremos y velocidad vectorial

Fuente: cinco series por modo (U de sonda, máximo CoCell, máximo magGradT, alpha1 de sonda y alpha1 media), 15 series de 2001 tiempos (30,015 filas; 6 series de fase reutilizadas de la campaña anterior). Cada blob y commit se fijan en `analysis_tools/case_b_200s_extrema.mjs` y el [resultado JSON](../../analysis_results/evidence_catalog_20261127/case_b_extrema_comparison_20261208.json). Se verifican cabeceras, coordenadas de sonda, soporte de reducción (92,200 celdas, volumen declarado 4.797540e-5 m3), finitud, intervalo, rangos de fase, índices locales y MPI 8. No extrapolación ni interpolación. Se usan coordenadas XYZ en m, no identificación global por cell/proc. Máximos de las muestras publicadas a 0.1 s; no todos los pasos del solver.

| Observable | Fijo | Adaptativo cap | Adaptativo uncap |
|---|---:|---:|---:|
| Pico de magnitud U de sonda, mm/s | 23.065887 | 23.054044 | 23.055442 |
| Tiempo pico U, s | 3.3 | 3.3 | 3.3 |
| Pico U entre 40–80 s, mm/s | 0.00768788 | 0.14157539 | 0.14157639 |
| Pico CoCell muestreado | 0.2670542 | 0.2500997 | 0.2500876 |
| Tiempo pico CoCell, s | 2.9 | 2.4 | 2.4 |
| Muestras con CoCell>0.25 | 11 | 1 | 1 |
| Pico magGradT, K/m | 33009.21 | 27774.79 | 28344.12 |
| Tiempo pico gradiente, s | 128.4 | 0.1 | 0.2 |
| Alpha volumétrica al pico gradiente | 0.0001878144 | 1 | 1 |

A 3.3 s el componente Uy domina U en la sonda (fijo 0.0230647 m/s); no confundir dirección local con flujo global. Entre 40 y 80 s el pico adaptativo es ~18.4 veces el fijo, aunque ambos son pequeños en magnitud absoluta. RMSE vectorial fijo-cap 0.106295 mm/s; cap-uncap 0.0003345 mm/s. El máximo de velocidad registrado después del cero sostenido de alpha local es aproximadamente 0.005 mm/s en los tres modos: no prueba velocidad cero, alimentación, contracción ni conservación. CoCell depende de dt; superar .25 en muestras no demuestra fallo, y no equivale al Courant máximo impreso por el solver.

El pico gradT fijo está en (0.02473289,-0.01307192,0.02726217) m, casi al final de la desaparición registrada de fase líquida volumétrica. Los máximos adaptativos están al principio. El máximo espacial puede cambiar entre celdas con magnitudes próximas. Separación de las coordenadas de los máximos gradT a tiempos comunes, fijo-cap: mediana 0.7073 mm, p95 26.739 mm, máximo 55.957 mm (198.6 s), 996/2001 dentro de 0.5 mm. El valor 0.5 mm es un umbral descriptivo elegido, no un gate físico. Cap-uncap: 2000/2001 dentro de 0.5 mm, pero separación máxima 48.441 mm a 0.2 s. No son trayectorias, campos completos, incertidumbre espacial ni prueba de convergencia. La comparación de mapas volumétricos requiere los campos preservados.

## Entregable 2: conciliación de publicaciones remotas

[Recibo JSON](../../analysis_results/evidence_catalog_20261127/case_b_200s_manifest_audit_20261208.json). SHA-256 recalculado sobre el contenido de cada `analysis_preview/CAMPAIGN_200S_REPORT.json`, coincide 3/3 con su MANIFEST; dos vectores de prueba SHA-256 conocidos verificados. Se cotejan identidad, modo, pasos, tiempo, MPI y tamaño/nombre/orden de fragmentos contra el listado Git de cada commit inmutable. 69 partes (25/22/22), 2,242,505,398 bytes declarados. Los hashes de fragmentos se comprobaron solo en formato, no contenido. No se descargaron los binarios ni se verificó el SHA-256 del log real o del archivo comprimido completo. Informes registran 200001/15014/15013 muestras nativas de cada sonda y 18 líneas/2001 tiempos por modo. Las vistas previas no incluyen los campos del molde; los archivos compactos declaran explícitamente que no incluyen campos volumétricos. No confundir cobertura registrada con datos recuperados.

## Entregable 3: recuperación local sin CFD

Nuevo `analysis_tools/case_b_native_receipt.py`, Python estándar (3.11+ por file_digest), lector de corridas terminadas e inactivas. Exige rutas explícitas a los originales o un alias de raíz resuelto; rechaza enlaces internos en entradas seleccionadas y salida sobre el run. No mueve ni extrae archivos ni ejecuta comandos, no invoca OpenFOAM ni red. Compara SHA-256 de report y log con las tres publicaciones; verifica case/steps/final/MPI/mode; lee timeline nativo con la gramática de `tools/run_adaptive_campaign_200s.py` y tolerancias de origen (fijo 1e-7 s; adaptativo 5.1e-4 s para redondeo). Exige End, ausencia de FOAM FATAL, 8 ranks, conteo completo y reloj fijo .001 s cuando corresponde. Une T/U/p_rgh/rho/alpha1 por tiempos de sonda idénticos y correspondencia ordinal con reloj impreso del solver. Exporta primer segundo con log_time_s y probe_time_s separados, SHA de salida y hashes de cada sonda. Los hashes de sonda se registran, no se prueban contra el archivo comprimido; no sustituye verificación binaria. Inventaría reducciones metal/molde y T de molde a 0,1,200 s; una ausencia aquí no prueba inexistencia en toda la máquina. No reconstruye valores faltantes ni calcula un balance ficticio. Si faltan datos o el reloj/hash no coincide, salida CSV bloqueada, recibo JSON y exit 2. Rutas reales aún no observadas; cualquier ejecución local debe usar una carpeta nueva fuera de los runs y no intervenir un solver activo.

Ejemplo **no ejecutado en el laboratorio**, desde una copia aislada del código:

```bash
python3 analysis_tools/case_b_native_receipt.py \
  --fixed /ruta/al/run/fijo/C14-3DB-200s \
  --out /ruta/independiente/nuevo_recibo_B
```

Se pueden añadir `--cap` y `--uncap` con sus raíces exactas en la misma ejecución si están disponibles. El disco de la laptop está diferido; no es requisito para recuperar la fija del laboratorio. No exigir micropruebas al investigador.

## QA y reentrada

- Código de extremos `7a5eb56ee600193a991cce869f8bdfa7f2a5bf93`: 16 comprobaciones V8 de núcleo ejecutadas y cálculo real de las 15 series; blob final `6972fd74633cc2d65574e1f07d2a6975fb46bbc7`; resultado `64bf71e2038d092d3b9f8504d9a9a8ac6db0615b`.
- Recuperador inicial `ccf2c8671b36bcf656cf4c2a5e4748d1dca69f25`: 8 pruebas Python locales y CI [48197428667](https://github.com/michels-lab/MasterProject/actions/runs/48197428667) PASS. Defecto de cobertura: igualdad de ejes de sondas no prueba correspondencia con el reloj nativo; se añade regresión con cinco ejes erróneos pero idénticos y se corrige.
- Fuente final `0af9bdabe03ac8f720f790ffcf48a5116e9743f8`: 11 pruebas Python locales PASS; blobs exactos `77d63a193ffe4cd677e7cf2846afd4138e66308d` y `100a7ea87c6e2d6fc7174403ba2b8a7c02ced567`. [CI 48197694137](https://github.com/michels-lab/MasterProject/actions/runs/48197694137) SUCCESS, job 147941677334, etapa de sintaxis/regresión PASS: 15 checks del núcleo previo, 16 del nuevo, 8 pruebas CLI previas y 11 nuevas Python. No CFD en CI. No prueba de CLI sobre los tres previews completos en WSL; no importación FoamLens verificada.
- Consejo (perspectivas de un asistente, no agentes independientes): el escéptico rechaza convergencia por máximos aislados; la perspectiva del investigador reduce intervención local a una extracción sin solver; la arquitectura conserva tiempos y hashes y distingue soporte. Sin cambio de parámetros, modelo, malla o hitos.
- Se necesita ejecutar el recuperador sobre el fijo de laboratorio real y, si existen localmente, sobre adaptativas, obtener inventario de molde y tiempos/logs del primer segundo. Si no existen potencias nativas a cada paso, declarar esa limitación; no recrearlas como medidas ni repetir CFD. Contrastar mapas de gradT/alpha y propiedades auténticas antes de G3–G7. No convertir estas diferencias en recalescencia, TAS experimental o validación de independencia. No nueva CFD ni merge sin autorización/gates.

Estado central: entrada científica `research_case_progress.MasterProject/case-B` existente, actualización pendiente de readback en el Main Repo de esta Granada. No crear porcentaje global de tesis.

## Cierre de gobierno

Main Repo sincronizado en [f3d1d7a](https://github.com/michels-lab/Michel-Software-Standards/commit/f3d1d7a46f2fd25a48b02d87ac9cdb8a6e2c21dc); readback de la entrada Caso B en main confirma source SHA 0af9bdab, recibo 4c04552, CI verificada y 2/7 hitos (29%). No se cambian los estados de otras líneas. Sigue pendiente la recuperación nativa del laboratorio, no trabajo en segundo plano.
