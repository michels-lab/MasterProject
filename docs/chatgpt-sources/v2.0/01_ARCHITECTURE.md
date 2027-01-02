# MasterProject / OpenFOAM — Arquitectura científica y de datos

**Source 01/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

## Líneas oficiales

| Línea | Rama | Fuente/restricción |
|---|---|---|
| A | `Sources/postprimeravance/caso-a-blockmesh` | `Sources/cases_3d/C3D_04_rounded_multiblock_pilot`, C14 3D-A; recuperación adaptativa pendiente |
| B | `Sources/postprimeravance/caso-b-gmsh` | `Sources/cases_3d/C3D_05_step_gmsh_conformal`, C14 3D-B; referencia funcional, 270788 HEX8 en histórico |
| C | `Sources/postprimeravance/caso-c-contraccion` | base `research/fs-c08-conservative-phase-mass-20261123`; FS-C08, validar ramas/diferencias |
| D | `Sources/postprimeravance/caso-d-recalentamiento` | base main, física aún por definir |

`Sources/cases_controlled_buoyancy/` conserva familias históricas B/C V3–V16 y B14/C14; `Sources/cases_buoyancy/`, `cleanproy`, `doctor_original`, `Sources/cases_3d/` previas, `Sources/freesurface/`, `Sources/thermodynamics/jmatpro/`, `Analysis/analysis_tools/`, `Analysis/analysis_results/`, `tools/`, `reports/`, `docs/history/`, `docs/tesis/`. Consultar inventario por subárbol; la lista es mapa lógico, no auditoría de todos los archivos. No mover rutas por estética. Las ramas de casos contienen repo completo, seleccionar caso por tabla y contrato, no nombre de rama solamente.

## Modelo y unidades

OpenFOAM Foundation 13/14 según caso; verificar `foamVersion` y build real, no mezclar sintaxis OpenCFD. Modelo metal fluido y molde sólido CHT, propiedades dependientes de T, solidificación por formulación de entalpía/porosidad y fuente `solidificationMeltingSource` en casos pertinentes. Registrar nombres de campos, `dimensions`, región/association, base de propiedades, geometría, BC/IC, `fvSchemes`, `fvSolution`, `controlDict`, `fvModels`, `pRef`, g, zonas y solver. Temperatura K vs °C, coordenadas m vs mm, masa/energía/flujo en unidades coherentes. No reemplazar 2-solid T0 por CFD de fase; son modelos distintos. VOF y contracción requieren balance de masa y evidencia propia, no inferir de CHT.

Composición → exportación auténtica JMatPro/propiedades → curva/tabla validada y hash → diccionarios OpenFOAM → malla/zonas → run nativo → extracción → análisis → contraste QuickCup/experimento. La copia de `castIron`, `silica`, `fvModels`, g o pRef del C14 histórico conserva baseline, no crea una exportación de JMatPro. La fracción fase medida/derivada y la fuente de calor latente deben conservar definición física, no atribuir cada rebote térmico a recalescencia. Diferenciar relajación numérica de cinética.

## Datos y postprocessing

Fuentes y resultados nativos inmutables fuera del árbol activo. Guardar perfiles `.xy` con encabezados claros en `postProcessing/<region>/<familia>/<tiempo>/`, probes, reducciones, unidades, geometría, operación y procedencia dentro del caso importable. Distinguir punto, promedio seccional, radial, volumétrico. FoamLens primero, ParaView complementario. No reemplazar datos con HTML. Export CSV/metadata preserva clock nativo y no extrapola. Publicación compacta por manifiesto/partes/hash no equivale a campos completos; preservar WSL. No subir binarios de investigación inéditos por defecto.

## Referencias verificables

- [Sources/postprimeravance/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/postprimeravance/README.md) · [Sources/postprimeravance/README.md](https://github.com/michels-lab/MasterProject/blob/main/postprimeravance/README.md) (consulta viva)
- [Sources/postprimeravance/historico/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/postprimeravance/historico/README.md) · [Sources/postprimeravance/historico/README.md](https://github.com/michels-lab/MasterProject/blob/main/postprimeravance/historico/README.md) (consulta viva)
- [RUN_MASTER_PROTOCOL.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/RUN_MASTER_PROTOCOL.md) · [RUN_MASTER_PROTOCOL.md](https://github.com/michels-lab/MasterProject/blob/main/RUN_MASTER_PROTOCOL.md) (consulta viva)
- [JMATPRO_OPENFOAM_TRACEABILITY_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/JMATPRO_OPENFOAM_TRACEABILITY_ES.md) · [JMATPRO_OPENFOAM_TRACEABILITY_ES.md](https://github.com/michels-lab/MasterProject/blob/main/JMATPRO_OPENFOAM_TRACEABILITY_ES.md) (consulta viva)
- [POSTPROCESSING_FIELD_GUIDE_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/POSTPROCESSING_FIELD_GUIDE_ES.md) · [POSTPROCESSING_FIELD_GUIDE_ES.md](https://github.com/michels-lab/MasterProject/blob/main/POSTPROCESSING_FIELD_GUIDE_ES.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
