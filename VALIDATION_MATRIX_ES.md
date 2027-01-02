> **27-11-2026 — Cierre vigente de auditoría documental:** 6/8 combinaciones adaptativas laptop calculadas y publicadas con manifiesto completo; solo A adaptativo con/sin tope fallido. 0 recuperaciones 2D pendientes. A 8/10=80%, B 2/7=29% hitos técnicos; FS-C08 lote 12 75/75 pasos de arranque, no validación física. Laboratorio fijo independiente; A reportado auditado sin manifiesto completo verificado. [Historia científica](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Estado JSON](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json). Las notas anteriores conservan su valor histórico, no prevalecen como estado vigente.

> **27-11-2026 — ESTADO VIGENTE (sustituye estados temporales antiguos, no los hechos históricos):** 2D histórica 26/26, V14 separado. A 9/10, 8/10=80% de hitos; B 3/7, 2/7=29%. Adaptativa laptop: 6/8 calculadas, 5/8 publicadas con manifiesto completo (C14-2D serial sin tope, C14-2D MPI limitado, B14-2D MPI limitado y C14-3DB MPI ambas políticas), B14-2D sin tope pendiente de publicación, A ambas políticas fallidas a .68/.70 s. Fija laboratorio: A reportado auditado, manifiesto pendiente; A fijo laptop 200 s observado, no confundir. FS-C08 lote 12: 75/75 pasos, 4/4 variantes a 5 μs, sin independencia temporal, energía global ni contracción validada. No porcentaje global de tesis. [Historia científica](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Estado integrado](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/MAESTRIA_ESTADO_INTEGRADO_20261127_ES.md) · [Estado JSON](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json).

> **24-11-2026 | SINCRONIZACIÓN MAESTRÍA — ESTADO VIGENTE (las entradas anteriores son históricas).** 2D: campaña histórica 26/26 corridas completas, sin productos de perfil faltantes; C14 referencia verificada, 10,001 muestras nativas de sonda; C15/C16 no se declaran corridos. 3D-A: etapa 9/10, 8/10=80% operativo, réplica fiel archivada con 10,000 pasos, 101 estados y 1,717 perfiles; conservación discreta, independencia y QuickCup pendientes. 3D-B: etapa 3/7, 2/7=29% técnico; corrida C14 fluido/sólido 10 s en 270,788 HEX8 completa, 101 estados, sondas corregidas (25.9,-20,25.9) mm, 17 líneas. [Análisis real PASS](https://github.com/michels-lab/MasterProject/actions/runs/45504719498): 1,717 métricas perfil-tiempo, 404 comparaciones de estaciones comunes 2D/B, 287 eventos directos de signo opuesto de Uy entre muestras consecutivas fuera de ±0.1 mm/s; no son 287 inversiones globales. Artefacto [14971467688](https://github.com/michels-lab/MasterProject/actions/runs/45504719498/artifacts/14971467688), no importación FoamLens verificada. Contracción FS-C08: rama independiente [estado](https://github.com/michels-lab/MasterProject/blob/research/fs-c08-conservative-phase-mass-20261123/freesurface/FS-C08_conservative_phase_mass/STATUS.json), solver conservativo implementado en código, PR #79 borrador, sin evidencia de compilación nativa del solver físico/CFD real ni datos de aleación trazados; pruebas shadow cerradas, no repetir. Sin nuevos hitos físicos cerrados, no porcentaje común. [Consolidado](docs/granada/MAESTRIA_ESTADO_INTEGRADO_20261124_ES.md).

> **23-11-2026 | CASO B C3D-05 — ADAPTACIÓN REAL DE FÍSICA C14 FLUIDO/SÓLIDO A 270,788 HEX8 (SIN CFD B NUEVO):** implementado `c14_physics/stage_c14_3d_case_b.py` y `run_case_b_c14_native.sh` para materializar/ejecutar una copia **AISLADA** de la malla STEP/Gmsh B con el **C14 original 2D**: hierro `fluid/heRhoThermo/hConst/enthalpy` con `U,p,p_rgh,solidificationMeltingSource/alpha1/L`; molde `solid/heSolidThermo/eConst`; `controlDict` idéntico (`10 s, dt=0.001 s`). Adaptaciones geométricas documentadas y verificadas: **5 BC exteriores idénticas de C14 A→1 `moldOuterUnclassified` B**, `pRefPoint`→`pRefCell 0`, `cellZone metal`→92,200 celdas solo sobre COPIA. Incluye fuente de **8 pruebas** y workflow CI estático (no CFD); **no hay evidencia aún de CI verde, materialización WSL ni run de solidificación B**. Caso B **etapa 3/7, 2/7=29 % hitos técnicos**; G3/G4 físicos/JMatPro/QuickCup y G5 fase/latente sin validar, 1,826 caras noort severas. No tocar la corrida T0 C14 ya concluida, no remallar. [Informe](docs/granada/C3D05_B_C14_SOLIDIFICACION_3D_FASE_FISICA_20261123_ES.md).

> **23-11-2026 | CASO B C3D-05 — DATOS ESPACIALES Q REALES EN WSL (NO NUEVO CFD):** ya terminó `analyze_existing_t0_spatial.py` con `C3D05_B_SPATIAL_NATIVE_Q_PUBLISHED_NOT_PHYSICALLY_ACCEPTED`: **12,636 pares de caras, 6 tiempos, 12 bandas Y** y archivos nuevos con SHA. Potencia saliente del metal **31.964 kW a 0.02 s → 19.248 kW a 0.10 s**, con `q(t0)=0` en campo guardado; potencias reciprocas de molde. La integral trapezoidal de **solo 6 q** ≈**2262.98 J**, frente a ≈**2640.70 J** cedidos por metal a partir de las T medias redondeadas: desfase aproximado **14.3 %**, dominado por el primer intervalo 0–0.02 s. **NO interpretar como fuga energética del solver:** submuestreo temporal y condiciones iniciales deben analizarse. Malla HEX8 original, solver y parámetros inmutables. **G3/G4 físicos abiertos, etapa 3/7; 2/7=29 % hitos técnicos, NO tesis.** [Nuevo informe](docs/granada/C3D05_B_Q_ESPACIAL_REAL_6_TIEMPOS_Y_CONTRASTE_ENERGIA_20261123_ES.md).

> **23-11-2026 | CASO B C3D-05 — GRANADA Q ESPACIAL (SIN REEJECUTAR CFD):** el T0 numérico C14 de dos sólidos sobre **270,788 HEX8**, con 12,636 caras acopladas por lado, energía y expediente SHA ya estaba completo. Publicado `scripts/analyze_existing_t0_spatial.py` (Python solo lectura) y `tests/test_existing_t0_spatial.py`: audita de nuevo la cadena SHA original, empareja geométricamente las caras y sus tiempos, distribuye `q` en **12 bandas Y** y exporta nube de centros de cara en **metros para ParaView** con potencias e irregularidades de flujo, más manifiesto SHA transaccional en directorio nuevo. **CÓDIGO publicado, WSL y CI aún NO verificados en este turno; no son resultados espaciales medidos ni física de solidificación.** Caso B **etapa 3/7; 2/7=29 % hitos técnicos**, G3/G4 físicos abiertos por JMatPro/QuickCup, condiciones reales y sensibilidad a 1,826 caras no ortogonales. [Plan y guía](docs/granada/C3D05_FLUJO_ESPACIAL_Y_PUERTA_FISICA_20261123_ES.md).

> **20-11-2026 | CASO B C3D-05 — T0 C14 REAL COMPLETADO EN WSL:** el investigador ejecutó las seis fases de Granada **sin repetir solver, C++ de q ni reconstruir HEX8** sobre **270,788 celdas reales**. Reauditoría SHA `RUN_REPORT_EXISTS_IDENTICAL`, seis promedios regionales metal **1500→1490.2409 K**, molde **300→324.45414 K**; `max|ΔE|/Qref=4.320292500161304e-8`. Reutilizó CSV nativos, **12,636 pares geométricos de interfaz por lado** y obtuvo discrepancia relativa agregada máxima `1.8239733799046786e-16`; publicados `T0_NATIVE_FACE_FLUX`, `T0_GRANADA_EVIDENCE_SUMMARY.json` (SHA) y marcador `.foam` ParaView. **FINALIZADO SOLO DIAGNÓSTICO NUMÉRICO C14 de dos sólidos**; `G3/G4` FÍSICOS abiertos, sin JMatPro/QuickCup ni sensibilidad de no ortogonalidad. **Etapa 3/7 · 2/7=29 % hitos técnicos, NO tesis.** [Evidencia](docs/granada/C3D05_WSL_T0_NUMERICO_COMPLETO_270788_HEX8_20261120_ES.md).

> **20-11-2026 | CASO B C3D-05 / WSL REAL ENERGÍA Y Q:** recuperación SHA de corrida C14 `foamMultiRun` sobre **270,788 HEX8** PASÓ sin repetir solver; `foamPostProcess` nativo: metal **1500→1490.2409 K**, molde **300→324.45414 K** entre 0–0.1 s (6 tiempos), discrepancia relativa máxima de energía **4.320292500161304e-8** solo diagnóstica. `wmake` y extractor C++ `q()` **terminaron realmente en WSL** para 12,636 caras por región; comparador Python falló por igualdad exacta de tiempos `%.17g` (CSV) vs JSON. Integrado emparejamiento cronológico biyectivo con tolerancia de representación limitada, regresiones negativas y reutilización de carpeta CSV temporal completa sin repetir q ni solver. **Aún no aprobada comparación q cara-cara, SHA final, JMatPro/QuickCup ni independencia de malla: G3/G4 ABIERTOS, etapa 3/7 · 2/7=29% hitos técnicos, NO tesis.** [Informe](docs/granada/C3D05_WSL_T0_ENERGIA_REAL_Y_TIEMPOS_Q_20261120_ES.md).

> **20-11-2026 | CASO B C3D-05 — SEGUNDA REENTRADA WSL / FIRMA F14 OFICIAL:** la continuación reutilizó entradas, malla y log originales **sin repetir `foamMultiRun`**, pero la revisión SHA quedó bloqueada antes de T/energía/q. Se identificó un segundo error en el parser: el encabezado real Foundation14 es `sigFpe : Enabling floating point exception trapping (FOAM_SIGFPE).` (con prefijo y punto), no la variante abreviada del fixture. Corrección fuente + regresión del formato auténtico + `audit_failure_reasons` y líneas fatales específicas en caso de nuevo rechazo. **NO se ha repetido solver ni validado conservación, q/JMatPro/QuickCup. Etapa B 3/7, 2/7=29 % hitos técnicos; G3/G4 abiertos.** [Detalle](docs/granada/C3D05_WSL_T0_270788_AUDITOR_RECOVERY_20261120_ES.md).

> **2026-11-20 | C3D-05/B REAL WSL T0 + AUDITOR RECOVERY (3/7, 2/7=29 % técnico):** investigador aportó consola Foundation14 real de 270,788 HEX8 con `Time = 0.1s`, DICPCG/e metal+molde y `End`; el antiguo auditor produjo un falso negativo `exit=6` por sufijo de segundos y banner informativo `FOAM_SIGFPE`. Parche y reauditoría SHA no destructiva integrados para recuperar log original, completar volAverage/energía/q bilateral y expediente **sin repetir solver**. Aún faltan log SHA íntegro, métricas WSL y validación JMatPro/QuickCup. [Informe técnico](docs/granada/C3D05_WSL_T0_270788_AUDITOR_RECOVERY_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_F14_SOLVER_MAPPEDWALL_20261120 — CASO B / VERIFICACIÓN DEL SOLVER NATIVO:** `foamMultiRun` real OpenFOAM Foundation14 **100 pasos** (`dt=0.001 s`, `endTime=0.1 s`) sobre **2 sólidos sintéticos de una sola celda HEX8 cada uno** con `mappedWall` y `coupledTemperature` recíprocos usando los 10 diccionarios **originales** del T0 y valores archivados C14. Observadas 6 muestras regionales por `foamPostProcess`: metal **1500→1499.2 K**, molde **300→304.29709 K**, transferencia en dirección correcta. El análisis de energía productivo reportó **`max|ΔE|/Qref=2.63001153e-7`**, sin declararlo tolerancia física. **CI Foundation14 PASS** [#44841034109](https://github.com/michels-lab/MasterProject/actions/runs/44841034109). **Ningún CFD en 270788 HEX8 de la WSL, sin q de 12636 pares reales ni JMatPro/QuickCup; G3/G4 abiertos. ETAPA B 3/7, 2/7=29% hitos técnicos, NO tesis/CFD validado.** [Informe](docs/granada/C3D05_F14_CHT_DOS_SOLIDOS_SMOKE_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_F14_POSTPROCESS_REAL_20261120 — CASO B, GRANADA INTEGRADA:** verificación **NATIVA REAL Foundation14** `foamDictionary` **10/10** sobre los diccionarios T0 de producción; `blockMesh` de 2 cubos sintéticos de 1 celda y `foamPostProcess` por región con `volFieldValue`: metal **1 m³/400 K**, arena **1 m³/300 K** y lectura real de `volFieldValue.dat` [CI PASS #44830571389](https://github.com/michels-lab/MasterProject/actions/runs/44830571389). Detectado y corregido en origen **ERROR `region0`**: cada `functionObject` debe tener `region metal/mold;`, no basta `foamPostProcess -region`. El análisis real de energía ahora EXIGE `t=0` observado y temperaturas iniciales congruentes. Granada `--solve` añade fase **6/6** que genera `T0_GRANADA_EVIDENCE_SUMMARY.json`: trazabilidad SHA de log/entradas/campos/12,636 caras, máximo residual energético y desajuste local, sin promover aceptación física; test negativo añadido. **C++ de q ya compilado realmente en F14 en CI #44828749324**, pero **NO se ejecutó la malla real en WSL, ni se validó CFD/QuickCup/JMatPro**. Caso B **ETAPA 3/7, 2/7 hitos=29% técnico, NO tesis**; G3/G4 ABIERTOS. [Informe](docs/granada/C3D05_F14_POSTPROCESS_SMOKE_Y_EVIDENCIA_UNICA_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_F14_REAL_COMPILER_20261120 — GRANADA C3D-05/B / COMPILADOR REAL:** OpenFOAM Foundation14 Ubuntu24 instaló paquete oficial, ejecutó `wmake` sobre extractor C++ bilateral de 12,636 caras, comprobó `ldd` y prueba de arranque `-help`: **PASS** [#44828749324](https://github.com/michels-lab/MasterProject/actions/runs/44828749324). Se repararon por causa raíz los errores C++ de API detectados por ese compilador (`fvCFD.H`, `fvMesh::boundaryMesh`, `polyBoundaryMesh::findPatchID` -> `findIndex`). Publicación de evidencia ahora ATÓMICA con los 2 CSV, diagnóstico, log y SHA, con regresión sintética 12,636 pares **PASS** [#44828766415](https://github.com/michels-lab/MasterProject/actions/runs/44828766415). **NO compilado ni ejecutado en WSL del investigador; NO hay CFD, balance real ni flujo cara-cara validado. ETAPA 3/7; 2/7 hitos=29% técnico, NO tesis.** [Auditoría](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/C3D05_F14_WMAKE_REAL_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_PATCH_Q_12636_20261120 — CASO B / GRANADA FLUJO DIRECTO:** se añadió un extractor C++ `c3d05PatchFlux` basado en `solidThermophysicalTransportModel::q()` Foundation14, cargando SIMULTÁNEAMENTE metal y molde para `mappedWall/coupledTemperature`. Lee `q_n=-k snGrad(T)` nativo por **12,636 caras de cada lado**, centros/áreas/normales, y empareja geométricamente sin asumir índice compartido; cuantifica balance neto y `Σ |q_m A_m + q_a A_a|` para revelar errores locales que se cancelan globalmente. Controles anti-NaN, tiempo, geometría, SHA y no-sobrescritura; ejecutor `run_c14_numerical_granada.sh --solve` integra compilación aislada `wmake`, extracción bilateral y postprocesamiento tras energía volumétrica. **CÓDIGO IMPLEMENTADO, C++ NO COMPILADO NI CORRIDO EN WSL; resultados CFD/flujo/validación NO EXISTEN.** Caso B **ETAPA 3/7, 2/7 hitos=29% TÉCNICO, NO TESIS**, G3/G4 abiertos. [Reporte](docs/granada/C3D05_T0_FLUJO_INTERFAZ_12636_CARAS_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_NATIVE_ENERGY_20261120 — CASO B GRANADA T0:** `foamPostProcess` Foundation14 por región con `volFieldValue(cellZone all,volAverage(T))` incorporado al mismo `run_c14_numerical_granada.sh --solve`. Usa campos T realmente escritos, ρCv y volúmenes del checkMesh aceptado para cuantificar E metal/molde, desviación de energía total e intercambio efectivo temporal, con controles SHA del log, tiempos, NaN y volumen. Un solver ya finalizado puede reutilizarse SIN rerun. **CI Python/Bash aprobada; NO corrida WSL ni energía validada**; tasas de energía NO son flujo directo por caras de interfaz. **Etapa B 3/7, 2/7 hitos=29% técnico, NO tesis/CFD**; G3/G4 abiertos. [Informe científico](docs/granada/C3D05_T0_BALANCE_ENERGETICO_NATIVO_20261120_ES.md).

> **19-11-2026 | GRANADA_C3D05_C14_NUMERIC_SHK_20261119 — OP GRANADA CASO B, CÓDIGO OPERATIVO:** paquete integrado C14→T0 de referencia NUMÉRICA (fuentes C14 SHA-256, hierro ρ=6820, Cp=827 aproximado explícitamente como Cv, k=Cp·μ/Pr, sílice ρ=1500/Cv=700/k=2, T=1500/300 K); 100 pasos de 0.001 s, caso independiente y comando único opcional `--solve` en WSL. Incluye generación idempotente, revisión nativa de 10 diccionarios, objetivo teórico de energía calculado desde volúmenes reales `checkMesh` y auditoría del log de `foamMultiRun` que NO confunde ejecución con conservación. Corregido también el fallo histórico de registro científico: los `THREE_D_*` se resuelven como carpetas bajo `cases_3d`, sin ascender estados a CFD; regresión en CI. **ETAPA B 3/7, 2/7 hitos = 29 % técnico, NO tesis.** Código publicado y pruebas estáticas; SIN corrida WSL, SIN validación JMatPro/QuickCup, SIN cierre G3/G4. CAD/C14/malla HEX8 intactos. [Informe completo](docs/granada/C3D05_C14_NUMERICAL_ONE_SHOT_20261119_ES.md).

> **19-11-2026 — C3D05/B / GRANADA: fvSolution DE C14, NO PARÁMETROS INVENTADOS.** El T0 de dos sólidos ya usa parámetros fuente C14: PIMPLE global 3/2/1, relajación e/eFinal=1; PCG+DIC tol 1e-6 y relTol 0.05 de la región sólida C14 arena para los dos sólidos; nEnergyCorrectors=2 de C14 metal trasladado al control global, todavía sin comprobar su efecto nativo. La adaptación excluye p_rgh/U y deja los originales C14 intactos. Fuente versionada con SHA Git y test de correspondencia. **ETAPA CASO B 3/7 (T0); AVANCE 2/7 = 29% hitos técnicos, NO tesis/CFD.** T0 sigue sin valores físicos documentados ni materialización/solver WSL; 1,826 caras severas noortogonales siguen siendo advertencia. [Bitácora detallada](docs/granada/C3D05_FVSOLUTION_C14_20261119_ES.md).

> **19-11-2026 | GRANADA_C3D05_T0_INTEGRAL_20261119 — GRANADA CASO B, ENTREGA DE CÓDIGO PRE-CFD:** publicado [orquestador integrado T0](Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/scripts/run_t0_granada.py): valida en una sola operación entradas/fuentes, estado CAD-HEX8/contacto ya documentado, copia segura del caso y 9 diccionarios Foundation14 con foamDictionary; bloquea sobrescritura, concurrentes y valores sintéticos explícitos, permite reentrada idempotente cuando SHA/resultado coinciden; **NO ejecuta foamMultiRun, Gmsh ni checkMesh**. Añadidas [regresiones sintéticas](Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/tests/test_t0_granada.py), [workflow estático](.github/workflows/c3d05-t0-granada-static.yml) y [bitácora integrada](docs/granada/C3D05_T0_INTEGRATED_GRANADA_20261119_ES.md). **Estado canónico sigue ETAPA 3/7, 2/7 hitos (29% técnico, NO tesis):** faltan propiedades termofísicas auténticas y ejecución WSL, por tanto T0 no está materializado ni validado. No se repiten auditorías de malla ni se alteran los ensayos históricos.

> **19-11-2026 | PROJECT_PROGRESS_CONTRACT_20261119 — REGLA PERMANENTE PARA TODOS LOS CASOS:** entregar hitos integrales con QA interno y corrección de raíz, sin muchas pruebas WSL por pieza; comunicar SIEMPRE **ETAPA + AVANCE + evidencia + bloqueo + siguiente hito**. Caso B C3D-05: **etapa 3/7 T0; 2/7 hitos = 29% técnico** (NO tesis, CFD o validación). CAD/HEX8 y contacto aceptados; 1,826 caras >70°; T0 preparado, faltan propiedades físicas y no se ha ejecutado. [Política](docs/POLITICA_ENTREGA_INTEGRAL_Y_ESTADO_ES.md) · [estado canónico](docs/PROJECT_STAGE_STATUS.json). La evidencia histórica permanece intacta.

> **18-11-2026 — COMPARACIÓN 3D ESTRUCTURADA/NO ESTRUCTURADA:** C3D-03, `blockMesh` 3D lineal, **MALLA ejecutada y calidad/topología preliminarmente aceptada**, CFD NO; C3D-04, `blockMesh` 3D curvilíneo, **fuente lista/no ejecutada**; C3D-05, CAD STEP+Gmsh, **fuente lista/BLOQUEADA POR STEP SOLIDWORKS**, no ejecutada. Gate de las dos opciones: 2 zonas con volúmenes CAD ±2 %, áreas CAD ±3 %, interfacial `mappedWall`, conectividad y `checkMesh` sin fallos. [Tabla completa](docs/C3D_MESH_PROGRESS_20261118.csv) · [plan](docs/C3D_04_C3D_05_MALLADO_PARALELO_20261118_ES.md). Sin CFD C3D 3D.

> **18-11-2026 — C3D-03 es FUENTE NUEVA, NO MALLA VALIDADA:** 24 bloques 3D inspirados en el doctor para QuickCup con 2 cellZones y la abertura inferior CAD; volúmenes *analíticos* dentro de ±2 %, pero **no existe todavía `checkMesh` de OpenFOAM14, conteo nativo de contacto ni CHT ejecutado para C3D-03**. [Piloto y puerta de aceptación](Sources/cases_3d/C3D_03_doctor_multiblock_pilot/README.md). C3D-02 sigue rechazado, C14 2D sigue referencia verificada.

> **18-11-2026 — Entregable del director, primer avance:** ecuaciones utilizadas, condiciones de frontera, parámetros del modelo y solver con **`Co_max` verdaderamente medido de logs**, más sensibilidad del parámetro de cambio de fase `relax`. C14 está verificado y usa `relax=0.10`; C16 fuente propone `0.25` y sigue no ejecutado. `maxCo=0.25` es ajuste, no medición (`adjustTimeStep=no`). No marcar esta comparación completada. [Plan y puertas](docs/PRIMER_AVANCE_REQUISITOS_DIRECTOR_20261118_ES.md).

> **ACTUALIZACIÓN CANÓNICA C3D-02 / 18-11-2026 — G1/CHT ABIERTO:** ablación local nativa: STL nuevos por separado → **metal 1 celda / arena original 274,788 / 3 caras de contacto residuales**, o **metal original 85,350 / arena 0 / sin interfaz**, respectivamente. El baseline original también falla `checkMesh` (4,834 cóncavas metal; 14,951 arena). Por tanto **todas estas variantes están RECHAZADAS** y no se ejecutó `foamMultiRun`. Se inspeccionó el `blockMesh` cuasi-2D del doctor (6,400+5,480 celdas; 240 caras), cuya malla de referencia **no demuestra una solución 3D ni CFD verificado**. [Bitácora actual](docs/C3D_02_ABLACION_STL_V2_20261118_ES.md) · [comparación](docs/C3D_02_REFERENCIA_DOCTOR_Y_OPCIONES_MALLADO_20261118_ES.md). No cambiar estados de la campaña B/C, J0 ni C14.

> **2026-11-17 C3D-02 — REGLA PERMANENTE DE DIAGNÓSTICO AUTOMÁTICO:** el único `build_c3d02.py` crea y actualiza por sí mismo `ERROR_ZONES.json` y `ERROR_ZONES.md`, exportando conjuntos VTK mediante `checkMesh -writeSurfaces -writeSets` en **copias** de cada malla existente y reportando XYZ (mm), tramos Y, conjunto de errores y etapa del fallo. Si no existe `polyMesh`, documenta el error sin inventar posiciones. Sin comandos exploratorios separados. **Estado: código/CI; funcionamiento nativo Foundation 14 todavía no verificado.** [Política](docs/AUTOMATIC_MESH_ERROR_LOCALIZATION_POLICY_ES.md).

> **2026-11-17 — C3D-02: cambio de estrategia de pruebas aisladas a UNA entrega integral.** Incorporado `scripts/build_c3d02.py`: malla común metal/arena y `cellZone` por material, división con `splitMeshRegions` Foundation 14, parches **mappedWall** recíprocos del mismo padre, comprobación estricta volúmenes/checkMesh/contacto, preparación de física C14 en 3D y ejecución condicionada de `foamMultiRun`. Produce `BUILD_STATUS.json` y logs en carpeta exclusiva sin sobrescribir antecedentes. **PENDIENTE primera ejecución local de la cadena completa; ni mesh G1 ni CFD se han validado todavía.** [Comando único](Sources/cases_3d/C3D_02_metal_sand_clean/README.md).

> **15-11-2026 C3D-02 — EVIDENCIA VTK REAL:** hierro 85,332 celdas / 47.9621 cm³, **2,422 cóncavas (1 check fallido)**; arena extraída 274,788 celdas / 103.409 cm³, **22,737 cóncavas + 1 determinante <0.001 (2 checks fallidos)**, advertencia topológica de una `twoInternalFacesCells`. Se exportaron 4 VTK sobre copias bajo `quality_evidence_01`; **sin CFD ni interfaz térmica aprobada**. Script de análisis espacial de vértices VTK preparado, pendiente en laptop. [Registro](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **15-11-2026 — C3D-02 malla de arena EXTRAÍDA, NO aprobada:** `subsetMesh` de la `cellZone moldVolume` fue exitoso sobre copia: **274,788 celdas, volumen 103.409 cm³ (CAD 102.843; +0.550%), una región, outerBox=0**. Pero `checkMesh` señaló **22,737 cóncavas y una celda con determinante bajo (<0.001), 2 checks fallidos**. Frontera `oldInternalFaces type=internal nFaces=97492` no equivale a contacto térmico. Hierro sigue con 2,422 celdas cóncavas y otro check fallido. Nueva auditoría VTK en COPIAS `quality_evidence_01` PENDIENTE para localizar defectos, sin CFD. [Registro detallado](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **C3D-02 15-11-2026:** `mold_zoned_l2_01` **274,788 celdas**, volumen exclusivo medido con `foamPostProcess`: **103.409 cm³**, +0.550 % frente a CAD de arena 102.8431 cm³. Esto aprueba solo plausibilidad volumétrica de zona, NO la malla: volumen global 242.208 cm³, `outerBox=15164`, 49,034 cóncavas y checkMesh fallido. Se prepara extracción de `moldVolume` en copia física por `subsetMesh -cellZone`, seguida de checkMesh y parches; ejecución Ubuntu PENDIENTE. Metal volumétricamente aislado pero checkMesh fallido. Sin CHT/CFD validado. [Guía](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **13-11-2026 — C3D-02: ZONIFICACIÓN NO ES MALLA APROBADA.** Nueva prueba local `mold_zoned_l2_01`: **274,788 celdas `moldVolume`, 97,492 caras `moldInterface`**, 568,135 celdas globales. Volumen GLOBAL 242.208 cm³ (= caja completa), `outerBox=15164`, 49,034 cóncavas y 1 checkMesh fallido pese a código de retorno 0. No confundir `moldVolume` con volumen CAD; pendiente medirlo mediante función `volFieldValue` en un caso sombra de lectura, sin malla nueva ni CFD. [Guía](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **13-11-2026 C3D-02:** L3 `snap false` **falló aislamiento**: 2,334,117 celdas, volumen **242.208 cm³**, exactamente caja 58×72×58 mm (arena CAD 102.843), `outerBox=17543`, 225,732 cóncavas/1 check fallido. Alto refinamiento no repara el recorte. Nueva prueba **PREPARADA, NO CORRIDA** por `cellZone` explícita `mode inside` en L2, sin snap ni CFD, dentro de nueva subcarpeta. Geometría STL aprobada por `surfaceCheck`; CHT y CFD no disponibles. [Bitácora](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **13-11-2026, C3D-02:** `surfaceCheck -checkSelfIntersection` local de Foundation 14 **aprueba cierre, orientación coherente, un componente y ausencia de autointersecciones** de `mold_repaired.stl` (3,084 triángulos). El bloqueo activo no es integridad básica de STL, sino recorte volumétrico: se conservan **568134/568135 celdas** antes de snapping. Próxima comprobación **solo de arena**: nuevo nivel 3, `snap false`, límite 3.2M, logs separados; aún NO ejecutada. El hierro tiene volumen correcto pero 2,422 celdas cóncavas y falla checkMesh; NO hay interfaces CHT ni CFD validado. [Bitácora](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **12-11-2026, C3D-02: RECORTE DE ARENA NO FUNCIONÓ.** El log local confirma que el recorte conservó 568,134 de 568,135 celdas tras crear baffles (solo 1 eliminada); `outerBox=15164` y volumen 242.142 cm³. El punto alternativo no cambia el resultado. Se corrigió `inspect_mold_leak.sh` para revisar `surfaceCheck` de Foundation 14 aun sin `-outputThreshold`, desde un directorio temporal. **Resultado real de `surfaceCheck` pendiente; no hay malla CHT ni CFD 3D.** [Bitácora](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **12-11-2026, C3D-02: MOLDE AÚN NO AISLADO.** El ensayo `mold_offface_01` con el `insidePoint` corregido terminó con **exactamente** las mismas 568,134 celdas, 242.142 cm³, 15,164 caras `outerBox`, 13,367 cóncavas, 10 face-tets y 2 checks fallidos. El punto sobre una cara era una anomalía corregible, **pero no explica el exterior retenido**. Hierro previamente aislado volumétricamente (47.9621 cm³, sin `outerBox`), aunque falla 1 check por celdas cóncavas. Ninguna malla está aprobada, tampoco CHT ni CFD. Próxima acción: [diagnóstico de conectividad y autointersección sin remallado](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **C3D-02 RETRY1 12-11-2026:** Hierro **85,332 celdas, 47.9621 cm³** (CAD 47.9875), sin `outerBox`, **2,422 celdas cóncavas → 1 fallo checkMesh**; arena **568,134 celdas, 242.142 cm³** (CAD 102.8431), `outerBox=15,164` caras, **13,367 cóncavas + 10 face-tets → 2 fallos checkMesh**. Ninguno aprobado. Se descubrió que el antiguo `insidePoint` del molde x=3 mm coincide con una cara de fondo de 2 mm; ensayo mold-only con punto fuera de cara preparado, **no ejecutado**. Sin interfaces CHT ni CFD 3D. [Detalles](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **2026-11-12, C3D-02 mallas independientes:** metal y mold completaron únicamente `blockMesh`; `snappyHexMesh` abortó por falta de `allowFreeStandingZoneFaces`. **No hay mallas materiales ni pruebas de calidad posteriores en este intento.** Se corrigió plantilla y se preparó `resume_material_meshes.sh` (reintento local pendiente, logs originales preservados). Sin interfaz CHT ni solver 3D verificado. [Registro](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **C3D-02, siguiente ruta preparada (12-11-2026):** dos mallados independientes de sólidos cerrados (hierro y arena), un STL/un punto interior por subcaso. Aún no se han ejecutado ni existe interfaz térmica de acoplamiento CHT; las puertas de geometría, transferencia y CFD siguen abiertas. [Plan y límites](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

> **MALLA C3D-02 RECHAZADA, 12-11-2026:** primera ejecución `snappyHexMesh` finalizó con 589,701 celdas y 242.130 cm³, contra ~150.831 cm³ de los dos STL; `checkMesh -allGeometry -allTopology` falló 2 checks (14,586 celdas cóncavas, 10 face-tets deficientes), con un componente conectado. **No hay malla metal+arena válida, ni CHT, ni CFD 3D.** El siguiente paso debe ser diagnóstico de los logs sin ejecutar malla. [Resultado y comandos](docs/C3D_02_MALLADO_INICIAL_20261112_ES.md).

> **C3D ACTUALIZADO 2026-11-12:** [nuevo caso limpio C3D_02](Sources/cases_3d/C3D_02_metal_sand_clean/README.md) en preparación de archivos, **sin simulación**. Los resultados anteriores de C3D-01 corresponden solo a experimentos de malla. El ensayo posterior `-cellZones 'metal'` creó parches `mappedWall` metal–`surrounding` (5,334 caras), pero `surrounding` no es arena pura y falló calidad. Validación geométrica/CHT/experimental: **ABIERTAS**; baseline física C14, J0/G1 abiertas. [Evidencia](docs/C3D_REINICIO_20261112_ES.md).

# Matriz de validación — QuickCup Solidification

> **Estado C3D-01 actualizado al 10-11-2026:** la malla recortada metal+arena produjo **1,209,777 celdas y 151.230 cm³** (15 cóncavas, 8 face-tets deficientes, 17 determinantes pequeños; **3 fallos checkMesh**). `splitMeshRegions -disconnected` separó `region1` (**825,994 celdas, 103.256 cm³, 3 fallos**) y `region2` (**383,783 celdas, 47.9735 cm³, 2 fallos**) pero reportó **`No interfaces to add`**. No existe una interfaz CHT verificada, malla aceptada, solver CFD 3D ni validación experimental. `-cellZones 'metal'` **no se ha ejecutado**. [Registro técnico](docs/C3D_01_ESTADO_REAL_20261110_ES.md). C14/J0/G1 y el registro histórico B/C no cambian.


> **Actualización 2026-10-03 — baseline vigente:** la campaña V14 validó `C14_topFixedFlux_explicitRef` como sucesor de trabajo de C11 para el modelo rígido, de volumen fijo e impermeable. C11 permanece congelado como referencia histórica; C14 conserva su física y añade la referencia explícita de presión del director. J0 continúa abierta y debe cerrarse antes de crear G1.


> **Cobertura documental 2026-10-08:** `full_campaign_audit/` sigue siendo un consolidado histórico de 26 casos, no de los 29 verificados. Inventario y procedimiento de actualización: [RUN_CASE_REGISTRY.csv](RUN_CASE_REGISTRY.csv) y [RUN_MASTER_PROTOCOL.md](RUN_MASTER_PROTOCOL.md). Pendiente integrar B14/C14 y C11-energy2 en los CSV, sin introducir B11-energy2 no ejecutado.

> **2026-11-10 — C3D-01 (NO es validación científica):** [registro de geometría y primera malla local](docs/C3D_01_ESTADO_REAL_20261110_ES.md). STL originales y molde reparado versionados; prueba `snappyHexMesh` de 1,505,847 celdas con **2 fallos de calidad** (23 face tets y 6,974 celdas cóncavas). No están verificados los volúmenes metal/arena, la interfaz térmica ni las fronteras CHT. C14 sigue baseline 2D; J0/G1 abiertas. Sin cambiar etiquetas de los casos 2D V15/V16 hasta auditar registro y datos.

## Objetivo

Determinar la **mínima física adicional necesaria** para explicar la evidencia experimental sin confundir:

1. error / sensibilidad numérica;
2. diferencias de implementación de buoyancy;
3. diferencias de parámetros térmicos y condiciones de frontera;
4. limitaciones del modelo de solidificación de equilibrio;
5. necesidad real de una ley cinética con subenfriamiento y recalescencia.

Esta matriz congela V3–V7 como evidencia numérica y evita modificar esos casos históricos para introducir física nueva.

---

## 1. Lo que V3–V7 ya establecen

### Sensibilidad numérica

Los resultados versionados muestran:

- B3 → B5 → B7: mediana del cociente de coupling de `p_rgh` (R) = 0.6054 → 0.5975 → 0.6032.
- C3 → C5 → C7: 0.8127 → 0.8010 → 0.8088.
- Outer4 no produce una mejora monotónica respecto a outer3.
- El costo de outer4 aumenta aproximadamente 89% en B y 86% en C respecto al baseline outer2.
- B4/C4 con dos energy correctors no modifican materialmente la solución central respecto a B3/C3.
- V6 adaptive reduce fuertemente el costo, pero todavía requiere comparación física antes de aceptarse como sustituto del timestep fijo.

**Estado:** la diferencia B/C no se explica por falta de más outer/energy correctors dentro del rango probado.

### Comportamiento térmico/fase central

En los casos con probes versionados:

| Caso | Cruce descendente 1473 K | Tmin | alpha_l,min | Rebound posterior |
|---|---:|---:|---:|---:|
| B3 | 6.666 s | 1467.45 K @ 10 s | 0.978184 @ 10 s | no |
| B4 | 6.678 s | 1467.53 K @ 10 s | 0.978506 @ 10 s | no |
| B5 | 6.683 s | 1467.52 K @ ~10 s | 0.978433 @ 10 s | no |
| C3 | 3.386 s | 1456.25 K @ 4.822 s | 0.932983 @ 4.878 s | +5.35 K |
| C4 | 3.386 s | 1456.25 K @ 4.822 s | 0.932983 @ 4.878 s | +5.35 K |
| C5 | 3.386 s | 1456.25 K @ 4.822 s | 0.932984 @ 4.876 s | +5.35 K |

C3/C4/C5 también recuperan aproximadamente 0.02141 de fracción líquida después del mínimo.

**Interpretación aceptada:** el rebound C es robusto frente a los cambios numéricos probados, pero en el modelo actual coincide con **remelting local**. No debe etiquetarse por sí solo como recalescencia metalúrgica por nucleación.

---

## 2. Auditoría contra el benchmark Quick-Cup hipereutéctico/hipoeutéctico de Chiumenti et al.

Referencia de trabajo:

M. Chiumenti, M. Cervera, E. Salsi, A. Zonato, *A phenomenological model for the solidification of eutectic and hypoeutectic alloys including recalescence and undercooling*.

El paper usa el Quick-Cup hipereutéctico/hipoeutéctico para calibrar/validar una ley cinética capaz de reproducir crecimiento dendrítico, transformación eutéctica, subenfriamiento y recalescencia.

### Comparación de condiciones

| Cantidad | Quick-Cup del paper | Caso controlado actual B3/C3 | Estado |
|---|---:|---:|---|
| T inicial metal | 1300 °C = 1573.15 K | 1500 K = 1226.85 °C | diferente |
| T inicial molde | 20 °C ≈ 293.15 K | 300 K | cercana, no idéntica |
| HTC metal–molde | 500 W/m²K | capa: 0.2 mm, k=0.1 W/mK → h_eq≈500 W/m²K | esencialmente equivalente en resistencia |
| HTC exterior | 50 W/m²K | 10 W/m²K | diferente |
| Molde rho | 1550 kg/m³ | 1500 kg/m³ | diferente |
| Molde Cp | 1000 J/kgK | Cv=700 J/kgK | diferente |
| Molde k | 0.8 W/mK | 2 W/mK | diferente |
| L metal | 228097 J/kg | 228600 J/kg | muy cercano |
| T inicio dendritas paper | 1260 °C = 1533.15 K | no existe como variable cinética independiente | física ausente |
| T inicio eutéctico paper | 1180 °C = 1453.15 K | no existe como variable cinética independiente | física ausente |
| Plateau eutéctico paper | ~1150 °C = 1423.15 K | Tsol=1423 K | valor térmico coincidente, significado distinto |
| Relación de fase | dendrítica + eutéctica con cinética independiente | una única alpha_l de equilibrio | modelo distinto |

### Hallazgo crítico

El caso actual empieza a **1500 K (1226.85 °C)**, mientras el benchmark hipereutéctico/hipoeutéctico del paper inicia a 1300 °C y usa **1260 °C como inicio de la transformación dendrítica**.

Por tanto, si se usa ese experimento como objetivo de validación, la simulación actual empieza aproximadamente **33 °C por debajo del T_start_L del paper**. No es científicamente válido atribuir una discrepancia con la curva experimental únicamente a la ausencia de recalescencia cinética antes de alinear estas condiciones.

---

## 3. Qué contiene el modelo del paper que no contiene solidificationMelting

El modelo hipereutéctico/hipoeutéctico separa:

- fracción dendrítica primaria;
- fracción eutéctica;
- partición del calor latente entre ambas transformaciones;
- subenfriamiento dependiente de temperatura;
- una temperatura liquidus efectiva que cambia con la fracción sólida;
- leyes de evolución temporal tipo Avrami;
- pausa del crecimiento eutéctico durante recalescencia.

Conceptualmente:

`f_s = (1-theta) f_D + theta f_E`

y el término latente depende de las tasas temporales `df_D/dt` y `df_E/dt`, no solo de una relación algebraica instantánea `f_s(T)`.

Esto es exactamente la clase de física que el `solidificationMelting` estándar de OpenFOAM v14 no contiene.

---


## J0 — Puerta de trazabilidad termodinámica JMatPro

**Estado: ABIERTA / obligatoria antes de crear G1.**

La baseline vigente para preparar G1 es `C14_topFixedFlux_explicitRef`. `C11_topFixedFlux_airGapOF14` se conserva como referencia histórica congelada. No debe clonarse aún G1 definitivo hasta cerrar J0 y la transferencia JMatPro → OpenFOAM.

La propuesta de tesis exige que JMatPro preceda a OpenFOAM y aporte:
- estabilidad de fases y definición del Mn controlado;
- interacción Mn-S / posibles sulfuros;
- `TL`, `TS`, `L`;
- `Cp(T)`, `k(T)`, `rho(T)`;
- `fL(T)` / `fS(T)`.

La auditoría del caso actual muestra:
- C11 usa `rhoConst=6820 kg/m3`;
- `Cp=827 J/(kg K)` constante;
- `mu=5.5e-3 Pa s` y `Pr=0.14`, que implican `k≈32.49 W/(m K)`;
- `beta=1.13e-4 1/K`;
- `Tsol=1423 K`, `Tliq=1473 K`, `L=2.286e5 J/kg`;
- `solidificationMeltingSource` con `alpha1e=0.8`, por lo que la relación fase-temperatura real no es simplemente una interpolación lineal 0→1 entre TS y TL.

La tabla rho(T) de familia B produce, en 1473.15–1773.15 K:
- `d(rho)/dT≈-0.8 kg/(m3 K)`;
- `beta≈1.173e-4 1/K` con `rhoRef=6820 kg/m3`,
solo ~3.81% mayor que el beta actual de C11.

Esto respalda la estrategia de usar JMatPro `rho(T)` para derivar `rhoRef + beta` en C, **sin reintroducir una EOS de densidad variable en un volumen fijo**.

### Criterios para cerrar J0

1. Archivar exports numéricos JMatPro de las cuatro condiciones CE/S y el Mn seleccionado.
2. Trazar el origen de TL, TS, L, Cp(T), k(T), rho(T), fL(T) y viscosidad si está disponible.
3. Derivar `beta` sobre un rango líquido explícito y guardar ajuste/error.
4. Comparar `fL_JMatPro(T)` contra la relación `alphaL(T)` de OpenFOAM con `alpha1e=0.8`.
5. Decidir qué dependencias con T se implementan en G1 y cuáles permanecen como aproximaciones.
6. No declarar valores actuales como “JMatPro-derived” sin el export que demuestre su procedencia.

Documento maestro:
`JMATPRO_OPENFOAM_TRACEABILITY_ES.md`.

---

## Cierre previo a G1 — campaña V10–V13

**Estado: CERRADA / ANALYSIS-VERIFIED (2026-09-29).**

La campaña de air gap y condición de presión superior quedó cerrada con resultados directos versionados.

Hallazgos que pasan a ser restricciones de G1:
- V11 verifica directamente `fixedFluxPressure + slip` como tapa impermeable: B11 max `|sum(phi)|=1.69e-21 kg/s`; C11 `sum(phi)=0`; advección superior integrada ≈0 J en ambos.
- C10→C11 cambia muy poco la solución (T central RMSE 0.164 K; Uy final NRMSE ≤1.70% en los perfiles canónicos).
- B10→B11 cambia fuertemente la solución (T central RMSE 8.53 K; Uy final NRMSE hasta 258%), demostrando contaminación histórica por transporte superior.
- B12/B13 reducen la discrepancia de continuidad permitiendo entrada de masa por la tapa; por ello no son alternativas físicas para el Quick-Cup fijo impermeable.
- C12/C13 son cercanos a C11 pero conservan advección local no nula y siguen siendo diagnósticos.

**Baseline de entrada a G1: C14_topFixedFlux_explicitRef, después de cerrar J0.**

No se abre otra variante de presión/PIMPLE antes de G1 salvo que nueva evidencia experimental o de conservación revele una necesidad concreta.


---

## 4. Puertas de decisión

### G0 — Paridad de benchmark

Antes de calibrar o crear una ley cinética:

- usar temperatura inicial del experimento objetivo;
- reproducir temperatura inicial del molde;
- reproducir resistencia/HTC metal–molde;
- reproducir HTC exterior;
- usar propiedades térmicas consistentes con el experimento;
- fijar ubicación equivalente del termopar;
- documentar incertidumbre de cada parámetro.

**Estado actual: NO cumplida.**

### G1 — Caso de equilibrio alineado

Crear una nueva rama de validación, separada de V3–V7, usando el mismo solver y un modelo de equilibrio pero con las condiciones experimentales alineadas.

Comparar:

- T(t);
- dT/dt;
- inicio de transformación;
- mínimo térmico antes del rebound;
- amplitud del rebound;
- duración de solidificación;
- energía latente liberada.

Si el modelo de equilibrio reproduce la evidencia dentro de una tolerancia defendible, **no se añade cinética solo por complejidad**.

### G2 — Modelo cinético

Se abre únicamente si el caso G1 alineado no puede reproducir simultáneamente:

- subenfriamiento;
- onset de austenita primaria;
- onset eutéctico;
- recalescencia;
- duración de solidificación;

sin usar parámetros térmicos no defendibles.

En ese caso se implementará un nuevo `fvModel`, no un solver completo, manteniendo intacto el solver multi-región y separando la nueva física de las formulaciones B/C de buoyancy.

---

## 5. Diseño propuesto del fvModel cinético — solo después de G1

Nombre de trabajo:

`hypoeutecticKineticSolidification`

Estado interno mínimo:

- `fD`: fracción dendrítica normalizada;
- `fE`: fracción eutéctica normalizada;
- `fS`: fracción sólida total;
- `alphaL = 1-fS`;
- oldTime para las variables cinéticas.

Parámetros mínimos:

- `TstartL`;
- `TstartE`;
- `dTcritD`;
- `dTcritE`;
- `betaD`, `betaE`;
- `gammaD`, `gammaE`;
- `deltaD`, `deltaE`;
- `f0D`, `f0E`;
- `theta`;
- `L`;
- `Cu`, `q`.

La fuente de energía se basará en la tasa de cambio de la fracción sólida. El momentum seguirá usando penalización por porosidad conforme disminuya `alphaL`.

La implementación debe conservar la posibilidad de elegir por separado la formulación de buoyancy; la cinética no debe mezclarse con la pregunta B-vs-C.

---

## 6. Datos que faltan para completar la validación cuantitativa

En el repositorio no existe actualmente una serie temporal experimental numérica del Quick-Cup.

En los archivos disponibles se localizó el paper de referencia y su figura experimental/modelo, pero no un CSV/XLSX con los puntos del termopar.

Sin una serie experimental numérica no se reportarán artificialmente RMSE, MAE o errores de tiempo.

Cuando exista la curva digitalizada/raw, las métricas mínimas serán:

- RMSE y MAE de T(t);
- error en T_start_L y T_start_E;
- error de tiempo de onset;
- error de Tmin;
- error de amplitud de recalescencia;
- error de duración de solidificación;
- comparación de dT/dt alrededor de ambos eventos.

---

## Decisión actual

1. **V3–V7 permanecen congelados como estudio numérico/buoyancy.**
2. **No se modifica todavía `solidificationMelting` para forzar recalescencia.**
3. El siguiente caso científico debe ser un **benchmark de equilibrio alineado con el experimento**, usando **C14_topFixedFlux_explicitRef** como baseline física de partida.
4. Si ese benchmark demuestra una limitación estructural del modelo de equilibrio, se implementará el `fvModel` cinético de dos transformaciones.


---

## Regla permanente de revisión numérica — residuos de presión

A partir del 28 de septiembre de 2026, **todo caso controlado B/C nuevo o reejecutado** debe incluir una auditoría explícita de la evolución de los residuos de presión antes de considerarse numéricamente revisado.

La revisión mínima obligatoria es:

1. evolución temporal del residual inicial de cada solve de `p_rgh`;
2. evolución temporal de `p_rghFinalRes`;
3. las mismas series respecto al índice de timestep, además del tiempo físico;
4. contracción lineal por solve:
   `C_p = p_rghFinal / p_rghInitial`;
5. contracción del acoplamiento exterior presión–velocidad:
   `R_p_outer = r_p(first solve, last outer) / r_p(first solve, first outer)`;
6. fracción de timesteps con `R_p_outer > 1`;
7. continuidad acumulada/global;
8. Courant máximo;
9. costo computacional;
10. comparación de los campos físicos para confirmar que una mejora aparente de residuos no cambia indebidamente la solución.

Un paso de tiempo menor **no se considera automáticamente mejor**. Si `p_rgh` y/o `p_rghFinalRes` muestran una meseta mientras aumenta el número de timesteps y el costo, debe reportarse como posible estancamiento del acoplamiento presión–velocidad.

El script oficial para esta auditoría es:

`Analysis/analysis_tools/pressure_stagnation_analysis.py`

El script descubre automáticamente todos los directorios B/C que contengan `logs/`, por lo que la regla se extiende a casos futuros sin necesidad de añadirlos manualmente.

La etiqueta `plateau_candidate` del script es únicamente un indicador de cribado: significa que la mediana del residual cambia menos de 0.25 décadas log10 durante el 25 % final de las muestras disponibles. **No constituye por sí sola un criterio de convergencia.** La magnitud del residual, las curvas completas, la continuidad y la solución física deben revisarse conjuntamente.


---

## Regla permanente de revisión de impermeabilidad y advección en metalTop

Todo caso B/C que use `metalTop` como pared cinemáticamente impermeable debe verificarse con dos diagnósticos independientes:

1. `metalTopPhiSum`: suma directa del flujo másico del solver `phi` sobre la tapa;
2. `metalTopEnergyPower`: suma de `energyAdvectiveFlux`, `heatFlux` y `energyFlux` sobre la tapa.

En OpenFOAM Foundation v14:

`energyAdvectiveFlux = fvc::flux(alphaRhoPhi, hs)`

por lo que, en la región metálica monofásica (`alpha=1`), el término advectivo representa transporte de entalpía sensible asociado al flujo másico del solver:

`P_adv,f = phi_f * hs_f`

con unidades de W por cara.

Regla de aceptación:

- `U=slip` por sí sola NO demuestra impermeabilidad;
- `sum(phi)` debe ser compatible con cero a precisión numérica;
- `energyAdvectiveFlux` en la tapa debe ser compatible con cero;
- `heatFlux` puede ser distinto de cero porque impermeable no significa adiabático;
- cualquier transporte advectivo significativo por `metalTop` debe investigarse antes de usar el caso como baseline físico.

Esta alerta fue la evidencia que motivó V9, donde `metalTop/p_rgh` se cambió de `totalPressure` a `fixedFluxPressure`.

El script oficial para aplicar esta regla de forma recurrente es:

`Analysis/analysis_tools/boundary_flux_audit.py`

Los casos históricos sin `metalTopPhiSum` pueden revisarse con el `energyAdvectiveFlux` ya almacenado; los casos nuevos deben incluir ambos diagnósticos.

---

## Plan 2026-10-08 — C15, C16 y transición a 3D

- `C15_adaptiveDt_fromC14`: **PREPARED_NOT_RUN**. Frente a C14, activar adaptive time-step con `maxCo=0.25`, conservar `maxDeltaT=0.1 s` e instrumentar salidas `adjustableRunTime=0.1 s`. Debe compararse con C14 por tiempo físico, atendiendo a discrepancias históricas C6/C8.
- `C16_phaseRelax025_fromC14`: **PREPARED_NOT_RUN**. Frente a C14, cambiar solo el `relax` de `solidificationMeltingSource` `0.1 → 0.25`; distinto del factor 1.0 en `fvSolution` y del `maxCo=0.25`.
- `C3D-01`: **PLAN** basado en C14. Malla 3D real, interfaces/BC y sensores por definir; conservar la baseline 2D congelada y resolver geometría/dimensiones reales antes de preparar un caso. J0 y G1 siguen abiertas.
- `B-FS/B-SH`: **PLAN paralelo** para superficie metal-aire y contracción/feeding, con auditoría de compatibilidad numérica Foundation v14 y conservación de masa. No implica que B14 sea físicamente validado.

Detalles: `NEXT_RESEARCH_ROADMAP_ES.md`.

---

## 2026-10-08 — V15/V16 son parejas B/C; bifurcación de investigación después de V16

**Estado de preparación (no corrida):** `B15_adaptiveDt_fromB14`, `C15_adaptiveDt_fromC14`, `B16_phaseRelax025_fromB14`, `C16_phaseRelax025_fromC14` = PREPARED_NOT_RUN.

| Ensayo | Familia B | Familia C | Comparación obligatoria |
|---|---|---|---|
| V15 | B15 de B14 | C15 de C14 | Variar solo timestep adaptativo y cadencia de salida física; B15-B14 vs C15-C14 |
| V16 | B16 de B14 | C16 de C14 | `phaseChangeSource/relax = 0.25` frente a 0.1, timestep fijo; B16-B14 vs C16-C14 |

No arrastrar resultados de simulación ni confundir cambios numéricos con validación física. El caso B conserva la limitación de la formulación de densidad variable en volumen fijo cerrado.

**Después de cerrar V16**, se abren dos rutas independientes: **familia C → geometría real 3D** y **familia B → superficie libre gas-metal, contracción/feeding**. El caso inicial 3D se basa en C14 hasta justificar por resultados un cambio de parámetros. La ruta B requerirá una formulación de interfaz con conservación de masa, y no está implementada en B15/B16. J0/G1 abiertas. Ver `NEXT_RESEARCH_ROADMAP_ES.md`.
