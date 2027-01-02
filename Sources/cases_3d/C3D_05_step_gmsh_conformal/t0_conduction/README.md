> **23-11-2026 | CASO B C3D-05 — DATOS ESPACIALES Q REALES EN WSL (NO NUEVO CFD):** ya terminó `analyze_existing_t0_spatial.py` con `C3D05_B_SPATIAL_NATIVE_Q_PUBLISHED_NOT_PHYSICALLY_ACCEPTED`: **12,636 pares de caras, 6 tiempos, 12 bandas Y** y archivos nuevos con SHA. Potencia saliente del metal **31.964 kW a 0.02 s → 19.248 kW a 0.10 s**, con `q(t0)=0` en campo guardado; potencias reciprocas de molde. La integral trapezoidal de **solo 6 q** ≈**2262.98 J**, frente a ≈**2640.70 J** cedidos por metal a partir de las T medias redondeadas: desfase aproximado **14.3 %**, dominado por el primer intervalo 0–0.02 s. **NO interpretar como fuga energética del solver:** submuestreo temporal y condiciones iniciales deben analizarse. Malla HEX8 original, solver y parámetros inmutables. **G3/G4 físicos abiertos, etapa 3/7; 2/7=29 % hitos técnicos, NO tesis.** [Nuevo informe](../../../../docs/granada/C3D05_B_Q_ESPACIAL_REAL_6_TIEMPOS_Y_CONTRASTE_ENERGIA_20261123_ES.md).

> **23-11-2026 | CASO B C3D-05 — GRANADA Q ESPACIAL (SIN REEJECUTAR CFD):** el T0 numérico C14 de dos sólidos sobre **270,788 HEX8**, con 12,636 caras acopladas por lado, energía y expediente SHA ya estaba completo. Publicado `scripts/analyze_existing_t0_spatial.py` (Python solo lectura) y `tests/test_existing_t0_spatial.py`: audita de nuevo la cadena SHA original, empareja geométricamente las caras y sus tiempos, distribuye `q` en **12 bandas Y** y exporta nube de centros de cara en **metros para ParaView** con potencias e irregularidades de flujo, más manifiesto SHA transaccional en directorio nuevo. **CÓDIGO publicado, WSL y CI aún NO verificados en este turno; no son resultados espaciales medidos ni física de solidificación.** Caso B **etapa 3/7; 2/7=29 % hitos técnicos**, G3/G4 físicos abiertos por JMatPro/QuickCup, condiciones reales y sensibilidad a 1,826 caras no ortogonales. [Plan y guía](../../../../docs/granada/C3D05_FLUJO_ESPACIAL_Y_PUERTA_FISICA_20261123_ES.md).

> **20-11-2026 | CASO B C3D-05 — T0 C14 REAL COMPLETADO EN WSL:** el investigador ejecutó las seis fases de Granada **sin repetir solver, C++ de q ni reconstruir HEX8** sobre **270,788 celdas reales**. Reauditoría SHA `RUN_REPORT_EXISTS_IDENTICAL`, seis promedios regionales metal **1500→1490.2409 K**, molde **300→324.45414 K**; `max|ΔE|/Qref=4.320292500161304e-8`. Reutilizó CSV nativos, **12,636 pares geométricos de interfaz por lado** y obtuvo discrepancia relativa agregada máxima `1.8239733799046786e-16`; publicados `T0_NATIVE_FACE_FLUX`, `T0_GRANADA_EVIDENCE_SUMMARY.json` (SHA) y marcador `.foam` ParaView. **FINALIZADO SOLO DIAGNÓSTICO NUMÉRICO C14 de dos sólidos**; `G3/G4` FÍSICOS abiertos, sin JMatPro/QuickCup ni sensibilidad de no ortogonalidad. **Etapa 3/7 · 2/7=29 % hitos técnicos, NO tesis.** [Evidencia](../../../../docs/granada/C3D05_WSL_T0_NUMERICO_COMPLETO_270788_HEX8_20261120_ES.md).

> **20-11-2026 | CASO B C3D-05 / WSL REAL ENERGÍA Y Q:** recuperación SHA de corrida C14 `foamMultiRun` sobre **270,788 HEX8** PASÓ sin repetir solver; `foamPostProcess` nativo: metal **1500→1490.2409 K**, molde **300→324.45414 K** entre 0–0.1 s (6 tiempos), discrepancia relativa máxima de energía **4.320292500161304e-8** solo diagnóstica. `wmake` y extractor C++ `q()` **terminaron realmente en WSL** para 12,636 caras por región; comparador Python falló por igualdad exacta de tiempos `%.17g` (CSV) vs JSON. Integrado emparejamiento cronológico biyectivo con tolerancia de representación limitada, regresiones negativas y reutilización de carpeta CSV temporal completa sin repetir q ni solver. **Aún no aprobada comparación q cara-cara, SHA final, JMatPro/QuickCup ni independencia de malla: G3/G4 ABIERTOS, etapa 3/7 · 2/7=29% hitos técnicos, NO tesis.** [Informe](../../../../docs/granada/C3D05_WSL_T0_ENERGIA_REAL_Y_TIEMPOS_Q_20261120_ES.md).

> **20-11-2026 | CASO B C3D-05 — SEGUNDA REENTRADA WSL / FIRMA F14 OFICIAL:** la continuación reutilizó entradas, malla y log originales **sin repetir `foamMultiRun`**, pero la revisión SHA quedó bloqueada antes de T/energía/q. Se identificó un segundo error en el parser: el encabezado real Foundation14 es `sigFpe : Enabling floating point exception trapping (FOAM_SIGFPE).` (con prefijo y punto), no la variante abreviada del fixture. Corrección fuente + regresión del formato auténtico + `audit_failure_reasons` y líneas fatales específicas en caso de nuevo rechazo. **NO se ha repetido solver ni validado conservación, q/JMatPro/QuickCup. Etapa B 3/7, 2/7=29 % hitos técnicos; G3/G4 abiertos.** [Detalle](../../../../docs/granada/C3D05_WSL_T0_270788_AUDITOR_RECOVERY_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_WSL_REAL_HEX8_AUDITOR_RECOVERY — CASO B:** el investigador compartió consola de **foamMultiRun F14 sobre 270,788 HEX8 reales** (metal 92,200; molde 178,588; 12,636 contactos/lado): solucionó `e` en ambas regiones, llegó a `Time = 0.1s` y `End`. El **exit=6 provino del auditor**, que rechazaba el sufijo `s` y confundía el banner normal `Enabling floating point exception trapping (FOAM_SIGFPE)` con una excepción real. Corregidos ambos parsers, creados regresiones y **revisión SHA separada** `T0_NUMERICAL_RUN_STATUS_REVIEWED.json`, preservando log e informe originales y continuando postpro T/energía/q **sin repetir foamMultiRun**. Aún **NO observados T/energía/q de la malla real**, log íntegro SHA no verificado, ni JMatPro/QuickCup/independencia; **G3/G4 ABIERTOS, etapa B 3/7 y 2/7=29 % técnico, NO tesis**. [Registro](../../../../docs/granada/C3D05_WSL_T0_270788_AUDITOR_RECOVERY_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_F14_SOLVER_MAPPEDWALL_20261120 — GRANADA CASO B:** por primera vez `foamMultiRun` **real Foundation14** ejecutó **100 pasos** con metal/mold como sólidos y `coupledTemperature`/`mappedWall` recíprocos, usando los 10 diccionarios productivos sobre **2 celdas sintéticas**. `foamPostProcess` confirmó metal **1500→1499.2 K**, arena **300→304.29709 K** en 6 muestras y `max|ΔE|/Qref=2.63001153e-7` solo diagnóstico [CI PASS #44841034109](https://github.com/michels-lab/MasterProject/actions/runs/44841034109). **No ejecutado en WSL/270788 HEX8 ni validado flujo por 12636 pares; física JMatPro/QuickCup y sensibilidad pendientes. Caso B etapa 3/7, 2/7 hitos=29% técnico (NO tesis).** [Informe](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/C3D05_F14_CHT_DOS_SOLIDOS_SMOKE_20261120_ES.md).

> **20-11-2026 | RUN_REAL_270788_HEX8_OPENFOAM_PRIORITY — SIMULACIÓN 3D REAL, NO CUBOS:** el único caso de ejecución es `~/OpenFOAM/C3D05_STEP_GMSH_HEX_SUBDIV_COARSE_02`, **270788 HEX8** (92200 metal, 178588 arena), **12636 caras de contacto por lado**, volúmenes auténticos **4.79754032229e-05/1.02843380345e-04 m³**. El preparador `run_t0_granada.py` ahora RECHAZA cualquier malla diferente; `foamMultiRun` debe registrar resoluciones de energía `e` y residuales finitos, no solo tiempo/fin; tras procesar T/flujo crea `C3D05_T0_REAL_ACCEPTED_HEX8.foam` para ParaView. **ÚNICA orden para la primera corrida de depuración numérica sobre la geometría real (requiere WSL del investigador):**

```bash
cd ~/OpenFOAM/MasterProject && git pull --ff-only && bash Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/scripts/run_c14_numerical_granada.sh --solve
```

> **Importante:** la malla es la REAL de QuickCup, pero **las propiedades C14 archivadas son solo valores de referencia del arranque numérico de dos sólidos, no JMatPro ni una simulación física de solidificación**. La primera corrida de 0.1 s aún NO se ha ejecutado en la WSL, y `T0_INPUTS.json` para una futura corrida con propiedades experimentales sigue incompleto. **Caso B etapa 3/7, 2/7 hitos=29% técnico**. NO más cubos de 1 m³ como supuestos avances de la tesis.

> **20-11-2026 | GRANADA_C3D05_F14_POSTPROCESS_REAL_20261120 — ACTUALIZACIÓN COMPROBADA:** `foamDictionary` **10/10** diccionarios productivos + `foamPostProcess/volFieldValue` de Foundation14 real sobre 2 regiones sintéticas (**metal 1 m³/400 K, arena 1 m³/300 K**) **PASS** [CI #44830571389](https://github.com/michels-lab/MasterProject/actions/runs/44830571389). Reparado error real `region0` usando `region metal/mold;` dentro de cada functionObject; ahora energía requiere `t=0` y temperatura inicial congruente. El único `--solve` termina con `T0_GRANADA_EVIDENCE_SUMMARY.json` (cadena SHA, energía, 12,636 pares de flujo), sin cerrar G3/G4 ni ejecutar el solver de la tesis. **Etapa 3/7; 2/7=29% técnico, NO tesis/CFD.** [Informe](../../../../docs/granada/C3D05_F14_POSTPROCESS_SMOKE_Y_EVIDENCIA_UNICA_20261120_ES.md).

> **20-11-2026 | GRANADA_C3D05_F14_REAL_COMPILER_20261120:** extractor C++ `q()` del Caso B para 12,636 caras por lado **compiló, enlazó y arrancó en OpenFOAM Foundation14 real sobre Ubuntu24.04** ([wmake+ldd+-help CI PASS](https://github.com/michels-lab/MasterProject/actions/runs/44828749324)). Flujo de CSV bilateral y análisis ahora transaccional, con SHA y recuperaciones seguras ([QA sintética PASS](https://github.com/michels-lab/MasterProject/actions/runs/44828766415)). **No hubo compilación en WSL del investigador, ni corrida CFD o medición de energía/flujo**; G3/G4 abiertos. **Caso B etapa 3/7, 2/7 hitos = 29% técnico, NO tesis.** [Informe](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/C3D05_F14_WMAKE_REAL_20261120_ES.md).

# C3D-05 / Caso B — T0 térmico, Operación Granada

**Estado al 20-11-2026:** **etapa 3/7; 2/7 hitos técnicos completos = 29%**. G1 geometría CAD/STEP/procedencia PASS; G2 malla HEX8 y contacto metal–arena aceptados con advertencia de no ortogonalidad. G3–G7 ABIERTOS. El 29% NO corresponde al avance global de la tesis, calidad CFD o validación física.

**Regla permanente `PROJECT_PROGRESS_CONTRACT_20261119`:** el investigador NO debe ejecutar rondas de tests por pieza. Se entrega cada hito completo con QA interno, estado explícito y una sola ejecución WSL cuando sea necesaria. Consultar el [estado canónico](../../../../docs/PROJECT_STAGE_STATUS.json) y el [contrato Granada](../../../../docs/POLITICA_ENTREGA_INTEGRAL_Y_ESTADO_ES.md).

## Hipótesis del T0 y evidencia existente

Dos regiones tratadas temporalmente como **sólidos**, con energía sensible y propiedades constantes:

`rho * Cv * dT/dt = div(kappa*grad(T))`.

Interfaz `metal_to_mold` ↔ `mold_to_metal`: `coupledTemperature` y contacto ideal. Fronteras externas `metalTop` y `moldOuterUnclassified`: `zeroGradient` para un experimento NUMÉRICO de sistema cerrado, no para reproducir enfriamiento de fundición real. No hay movimiento de metal, aire, calor latente, cambio de fase, recalescencia, contracción, alimentación ni experimentos calibrados.

Malla original aceptada e **inmutable**: `~/OpenFOAM/C3D05_STEP_GMSH_HEX_SUBDIV_COARSE_02`, 270,788 HEX8 (92,200 metal; 178,588 molde), 12,636 caras de contacto por lado y 1,826 caras con no ortogonalidad mayor que 70°. La aceptación topológica no demuestra estabilidad del solver, independencia de malla ni exactitud térmica.

## Parámetros: separar modelo numérico de física experimental

El modelo FÍSICO sigue en [`T0_INPUTS.json`](T0_INPUTS.json) con propiedades/temperaturas nulas hasta disponer de valores SI respaldados, idealmente JMatPro/experimento. **No reemplazar esa plantilla por valores ilustrativos**.

La referencia de diagnóstico archivada C14 es **otra entrada**, generada fuera del repositorio por [`scripts/c14_numerical_reference.py`](scripts/c14_numerical_reference.py), con SHA-256 de cinco archivos originales C14. Incluye los valores archivados `rho_metal=6820`, `Cp_metal=827`, `mu=0.0055`, `Pr=0.14`, `rho_mold=1500`, `Cv_mold=700`, `k_mold=2`, `T_metal=1500 K`, `T_mold=300 K`; **`Cv_metal≈Cp_metal` es una hipótesis numérica y `k_metal=Cp*mu/Pr` es un cálculo del modelo fluido original, no valores medidos ni parámetros experimentales de hierro/arena**.

Las tres plantillas `fvSolution` provienen explícitamente del Caso C14; [manifiesto con SHA Git](C14_FVSOLUTION_PROVENANCE.json). Se conservaron parámetros pertinentes de C14 pero se excluyeron `p_rgh` y `U` porque T0 no incluye región fluida. El efecto real de correctores de energía y no ortogonalidad aún necesita evaluación nativa.

## Único punto de entrada (NUMÉRICO, NO CFD validado)

**`GRANADA_C3D05_T0_INTEGRAL_20261119` + `GRANADA_C3D05_NATIVE_ENERGY_20261120` + `GRANADA_C3D05_PATCH_Q_12636_20261120`**

El script [`scripts/run_c14_numerical_granada.sh`](scripts/run_c14_numerical_granada.sh) es el único flujo vigente del candidato numérico C14. Una vez que decidas ejecutar la prueba diagnóstica corta en tu WSL con Foundation14:

```bash
cd ~/OpenFOAM/MasterProject && git pull --ff-only && bash Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/scripts/run_c14_numerical_granada.sh --solve
```

**No se solicita este comando como una ronda de QA del desarrollador.** Está disponible para el hito local cuando corresponda. Se ejecutará solo por decisión del investigador, nunca desde GitHub.

En una sola invocación:
1. Relee los originales C14 con SHA/hipótesis y genera la referencia numérica exclusiva.
2. Valida malla topológica ya aceptada **sin rehacer STEP, Gmsh o checkMesh**, copia los `polyMesh` fuera de la fuente y parsea **10 diccionarios** con `foamDictionary`.
3. Calcula el equilibrio energético previo de dos sólidos desde los volúmenes registrados en `log.checkMesh.metal/mold`, sin inventar volúmenes.
4. Con `--solve`, lanza un experimento de **100 pasos de `deltaT=0.001 s`**, audita el log `foamMultiRun` y sus SHA.
5. Si el solver termina verificablemente, `foamPostProcess -region metal/mold` extrae `volAverage(T)` y volumen; calcula `E_r(t)=rho_r Cv_r V_r⟨T_r(t)⟩`, error de energía total relativo al intercambio inicial y pérdida metal/ganancia arena.
6. Después del balance volumétrico, compila un extractor **Foundation14 C++ en la carpeta aislada**: carga **ambas regiones simultáneamente** para respetar `mappedWall`, extrae `q_n=-k snGrad(T)` en **12,636 caras por lado** y empareja centros, áreas y normales sin asumir orden idéntico. Reporta residuos de flujo globales **y** por cara, comparados con variaciones de energía temporal. **Esta parte todavía no está compilada/ejecutada en la WSL real.**
7. Si existe una corrida completa con reporte y SHA concordantes, no vuelve a ejecutar el solver: retoma o compara el postprocesamiento. No sobreescribe entradas, meshes, logs ni reportes incompatibles.
8. **Fase 6/6 del ejecutor:** `scripts/finalize_t0_granada.py` vuelve a comprobar la cadena SHA de entradas, log, volúmenes y flujo bilateral, y genera un solo `T0_GRANADA_EVIDENCE_SUMMARY.json` con métricas y el 29% técnico. Este resumen jamás marca energía, interfaz, independencia de malla o experimento como validados.

## Reportes esperados, no observados aún

- `T0_PREPARATION_REPORT.json` y `T0_GRANADA_REPORT.json`: integridad de la preparación.
- `T0_CLOSED_ENERGY_REFERENCE.json`: objetivo ideal anterior a una corrida.
- `T0_NUMERICAL_RUN_STATUS.json`: clasificación del log nativo; sin aceptar energía por un mero `End`.
- `T0_NATIVE_ENERGY_HISTORY.json`: datos reales de energía por región **solo después de una corrida válida y su postprocesamiento**.
- `T0_NATIVE_FACE_FLUX/metal.csv` y `T0_NATIVE_FACE_FLUX/mold.csv`: flujo normal nativo por cara en 12,636 caras por región, todavía pendiente de extracción WSL.
- `T0_NATIVE_FACE_FLUX/bilateral_diagnostics.json`: pares por centro/área/normal, desequilibrios locales/globales y contraste con energía; **no es aceptación física**.
- `T0_NATIVE_FACE_FLUX/manifest.sha256` y `log.c3d05PatchFlux`: integridad y procedencia del paquete. Los CSV se generan en una carpeta temporal y **solo se publica el directorio completo tras validar ambas regiones**; una extracción incompleta no puede aparentar evidencia válida.
- `T0_GRANADA_EVIDENCE_SUMMARY.json`: expediente integral de preparación, solver, temperaturas, energía y 12,636 pares de flujo, con SHA y máximos errores observables; **solo existe tras una corrida y sus postprocesamientos completos, NO es validación física**.

Las tasas energéticas obtenidas de los volúmenes NO son flujos normales directos: el nuevo extractor toma `q()` nativo de OpenFOAM para ello, cuando existan campos de una corrida. **Continúan pendientes la ejecución del extractor C++ en WSL, la evaluación científica real de continuidad cara-cara, pruebas de sensibilidad `dt`/malla/correctores, propiedades físicas y validación QuickCup**. Ni el CI verde ni el equilibrio teórico cierran G3/G4.

## Evidencia, pruebas y documentación

- [Informe Granada C14](../../../../docs/granada/C3D05_C14_NUMERICAL_ONE_SHOT_20261119_ES.md).
- [Informe de energía real por campos F14](../../../../docs/granada/C3D05_T0_BALANCE_ENERGETICO_NATIVO_20261120_ES.md).
- [Diagnóstico de flujo nativo por 12,636 caras (código pendiente de verificación WSL)](../../../../docs/granada/C3D05_T0_FLUJO_INTERFAZ_12636_CARAS_20261120_ES.md), [extractor C++](native_flux/c3d05PatchFlux.C) y [pruebas de mapeo](tests/test_t0_patch_flux.py).
- [Regresiones sin CFD](tests/test_postprocess_native_energy.py) y [workflow CI](../../../../.github/workflows/c3d05-t0-granada-static.yml).
- [Configuración fuente oficial OpenFOAM14: `volFieldValue`](https://github.com/OpenFOAM/OpenFOAM-14/blob/master/src/functionObjects/field/fieldValues/volFieldValue/volFieldValue.H).

Para consultar la secuencia de preflights históricos (T0a/T0b, documentos de nueve diccionarios) sin confundirla con instrucciones actuales, existe la [copia de archivo histórico](../../../../docs/granada/C3D05_T0_README_HISTORICAL_BEFORE_SINGLE_FLOW_20261120.md). **No deben usarse esas instrucciones antiguas como flujo de trabajo presente**.
