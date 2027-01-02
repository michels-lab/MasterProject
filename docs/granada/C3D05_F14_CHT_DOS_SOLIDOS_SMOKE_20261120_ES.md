# Operación Granada — Caso B: acoplamiento térmico transitorio de dos sólidos con OpenFOAM Foundation 14

**20 de noviembre de 2026.** Caso B: **etapa 3/7 y 2/7 hitos técnicos = 29 %** (NO porcentaje de tesis ni calidad física). G1 CAD y G2 malla aceptados; G3 materialización física y G4 ejecución/energía en la malla real **sin cerrar**.

## Problema de fondo

El [bloque anterior](C3D05_F14_POSTPROCESS_SMOKE_Y_EVIDENCIA_UNICA_20261120_ES.md) pasó **10/10 diccionarios de producción** y postprocesamiento `foamPostProcess` verdadero en dos regiones **desacopladas** de una celda. El [extractor C++](C3D05_F14_WMAKE_REAL_20261120_ES.md) también compiló y arrancó con Foundation 14 real. No obstante, estos PASS no verificaban la construcción simultánea de termodinámica multirregión, los parches `mappedWall`, la condición `coupledTemperature`, ni la integración en tiempo con `foamMultiRun`: exactamente el tramo previo al cálculo térmico 3D en la WSL.

## Nueva verificación nativa de mayor nivel

Se agregó [`smoke_native_foundation14_solver.py`](../../Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/tests/smoke_native_foundation14_solver.py) y su [workflow de CI](../../.github/workflows/c3d05-foundation14-two-solid-solver-smoke.yml):

- **OpenFOAM Foundation14 auténtico**, Ubuntu 24.04; no mock del solver.
- Dos regiones **sólidas separadas** `metal` y `mold`, una celda HEX8 de lado **0.01 m** cada una, geometría contigua a través de una pared común, con `blockMesh -region`. Los dos parches de interfaz son `mappedWall` recíprocos `metal_to_mold` ↔ `mold_to_metal`, declarados mediante `neighbourRegion` y `neighbourPatch`.
- **No se reemplazan parámetros**: los 10 archivos `controlDict`, `fvSchemes`, `fvSolution`, `physicalProperties` y temperaturas iniciales se generan con **el mismo** `prepare_t0.file_map()` que se usaría para la malla real, y `c14_numerical_reference.build()` remite a los archivos archivados de C14 con fuentes verificadas. La referencia C14 contiene `Cv≈Cp` y `k=Cp μ/Pr`, **no propiedades medidas de hierro/arena**.
- `foamMultiRun` tiene que construir ambas regiones, resolver el modelo `solid/solid` y avanzar del tiempo 0 al tiempo final del candidato **0.1 s** con sus opciones productivas. No basta con que los diccionarios sean legibles.
- La misma prueba comprueba **dos campos de temperatura finales** escritos y lee las historias `volAverage(T)` con el postprocesador original en las dos regiones. Requiere la serie completa, volumen `10^-6 m³` por región, campos iniciales iguales a la referencia C14 y valores finitos. Ningún resultado se confunde con las 270,788 celdas reales ni con curvas QuickCup.
- La prueba ocurre **solo en un directorio temporal** del runner. No puede leer ni modificar el STEP original, `~/OpenFOAM/C3D05_STEP_GMSH_HEX_SUBDIV_COARSE_02`, C14 archivado, los 12,636 contactos reales, ni `T0_INPUTS.json` con datos físicos pendientes.

## Criterio de aceptación

**Evidencia nativa de software:** PASS requiere tanto `foamMultiRun` real como campos de temperatura de ambas regiones, y `foamPostProcess` de ambos materiales. Si `mappedWall` o `coupledTemperature` fallan, se registra el error nativo y **NO se marca aprobado** hasta corregir su causa raíz.

**Evidencia científica:** aun cuando el smoke sea verde, **no constituye validación física**. Los dos cubos no replican la geometría, la severa no ortogonalidad (1,826 caras >70°) ni el comportamiento térmico/metalúrgico de la fundición QuickCup. Quedan pendientes la ejecución nativa **en la WSL del usuario**, verificación energética e interfacial real, sensibilidad de tamaño de paso y malla, propiedades JMatPro y validación experimental.

**Estado de esta entrega:** consultar [Actions](https://github.com/michels-lab/MasterProject/actions/workflows/c3d05-foundation14-two-solid-solver-smoke.yml) para verificar el resultado final; código y workflow se publicaron. No inferir PASS de que exista este documento.

## Resultado nativo observado (CI)

En [GitHub Actions #44840743988 — PASS](https://github.com/michels-lab/MasterProject/actions/runs/44840743988), **OpenFOAM Foundation14 auténtico** ejecutó `foamMultiRun` hasta `End` en `t=0.1 s` después de 100 pasos `deltaT=0.001 s`. Las dos mallas 1-celda se crearon con `blockMesh`, las temperaturas proceden de `foamPostProcess` real y se registraron **6 muestras por región**, con volumen **1×10^-6 m³** en cada una:

| Región | T inicial | T final nativa a 0.1s |
|---|---:|---:|
| Metal sólido simulado | 1500 K | **1499.2 K** |
| Arena/molde sólido simulado | 300 K | **304.297 K** |

El primer intento [#44840441535](https://github.com/michels-lab/MasterProject/actions/runs/44840441535) alcanzó correctamente el `End` del solver, pero el *harness* lo marcó rojo porque confundía la frase normal `Enabling floating point exception trapping (FOAM_SIGFPE)` con una excepción ocurrida. Se corrigió la expresión del detector: la advertencia de **activar detección** no es un `Floating point exception`. El rerun nativo completo PASS es evidencia superior a esa falsa alarma.

**Interpretación estricta:** se observó una **transferencia térmica direccional numérica** en una geometría mínima, no convergencia de la malla real. La entrada C14 no describe propiedades físicas medidas ni existen datos experimentales QuickCup validados. No se ha corrido la malla grande del investigador y **G3/G4 siguen abiertos, 2/7 hitos=29% técnico**.

### Segundo ensayo nativo reforzado: PASS

[**GitHub Actions #44841034109 — PASS**](https://github.com/michels-lab/MasterProject/actions/runs/44841034109) verificó explícitamente que el acoplamiento produjo transferencia de calor (no solo un `End`). Utilizó el **solver real `foamMultiRun` de Foundation14**, 100 pasos de `0.001 s`, dos regiones sólidas con `mappedWall`/ `coupledTemperature`, y leyó **6 estados por región** mediante `foamPostProcess` nativo.

- Metal sólido sintético: de **1500 K** a **1499.2 K**, `ΔT_metal = -0.8 K`.
- Molde/arena sólido sintético: de **300 K** a **304.29709 K**, `ΔT_mold = +4.29709 K`.
- Volúmenes reales calculados por `blockMesh`: **1×10^-6 m³ en cada región**.
- El mismo código productivo `t0_energy_reference.energy_target()` + `postprocess_t0_energy.compute_energy_history()` calculó `max |E_total(t)-E_initial|/Q_ref = 2.63001153×10^-7` sobre la historia de 6 instantes. Se mantiene el campo de aceptación científica en **FALSE**, porque es un experimento computacional mínimo, no un estudio de convergencia.

**Resultado:** están comprobados de manera independiente con Foundation14 real el contrato de diez diccionarios, la construcción del solver de dos sólidos, la condición térmica mapeada, el avance temporal, la escritura `T` de ambas regiones, la lectura nativa de volumen y temperatura, y el cálculo cuantitativo de energía. **No está probada la estabilidad de la malla 3D real, ni el flujo local 12,636 caras, ni la independencia de malla/paso, ni la física JMatPro/QuickCup.** Estado del Caso B: **etapa 3/7; 2/7=29% técnico**.

El primer ensayo [#44840441535](https://github.com/michels-lab/MasterProject/actions/runs/44840441535) generó un falso negativo del harness de diagnóstico por la frase estándar de activación de `FOAM_SIGFPE`; se corrigió la causa del falso error sin alterar el diccionario del solver.
