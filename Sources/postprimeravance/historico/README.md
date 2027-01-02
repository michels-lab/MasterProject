# Inventario y orden histórico — 2026-12-01

Punto de recuperación: [archive/pre-postprimeravance-cleanup-20261201](https://github.com/michels-lab/MasterProject/tree/archive/pre-postprimeravance-cleanup-20261201).

## Mapa de carpetas existentes (main)
| Ruta | Clasificación | Disposición |
|---|---|---|
| Sources/cases_3d/C3D_04_rounded_multiblock_pilot | A, fuente histórica y actual | conservar ruta; trabajo nuevo en rama A |
| Sources/cases_3d/C3D_05_step_gmsh_conformal | B, referencia funcional | conservar ruta; trabajo nuevo en rama B |
| Sources/cases_3d/C3D_01_metal_mold; C3D_02_metal_sand_clean; C3D_03_doctor_multiblock_pilot; case3d-01 | 4 líneas 3D previas | archivo lógico; no ejecutar por defecto |
| cases_buoyancy | 12 configuraciones históricas | archivo lógico |
| cases_controlled_buoyancy | 34 configuraciones 2D, 11 archivos auxiliares | preservar B14/C14 y trazabilidad V3–V16 |
| cleanproy | caso legado | conservar entradas, resultados y logs |
| doctor_original | 2 carpetas originales | preservar sin cambios |
| freesurface | FS-C01 en main | FS-C08 reside en rama C; no confundir |
| analysis_results | 26 colecciones | resultados históricos, no borrar |
| reports | 2 colecciones | evidencia y gobernanza |
| Archive/backups/git_automation | respaldo histórico | conservar |
| Sources/thermodynamics/jmatpro | propiedades | dependencia común |
| analysis_tools; tools | utilidades | auditar referencias antes de mover |
| docs; docs/history; docs/tesis | documentación y tesis | mantener enlaces históricos |
| postprimeravance | entrada de trabajo nuevo | cuatro worktrees independientes |

El árbol recursivo remoto se devolvió truncado (45 775 entradas visibles). No equivale a inventario exhaustivo. El conteo de carpetas inmediatas sí procede del listado de contenidos. No se afirma auditoría científica de los archivos.

## Orden local
En el directorio padre del clon MasterProject, usar Sources/postprimeravance/ para fuentes nuevas, runs-postprimeravance/A–D/ para ejecuciones nuevas y organización-historica/ para inventarios locales. No mover worktrees registrados, enlaces simbólicos, resultados activos ni directorios CFD anteriores automáticamente. Las rutas antiguas pueden estar referenciadas en scripts, bitácoras, ParaView y manifiestos. El inventario local es el paso previo a cualquier traslado: identificar dueño, proceso activo, referencias, tamaño y destino; conservar hashes y un registro de migración.

## Estado
Fase 1/3: clasificación inicial y punto de recuperación. Fase 2: inventario real de cada equipo y dependencias de rutas. Fase 3: traslado selectivo verificado y actualización de referencias. No se han trasladado resultados ni cambiado física.