> **ACTUALIZACIÓN CANÓNICA C3D-02 / 18-11-2026 — identidad científica conservada:** `C3D_02_metal_sand_clean` es la línea activa, con **ensayos de malla nativos ejecutados pero rechazados**, no `RUN_VERIFIED`. Los ensayos `v2-metal-only` (1 metal) y `v2-mold-only` (0 arena) tienen [registro propio](C3D_02_MESH_TRIAL_REGISTRY_20261118.csv). `Sources/doctor_original/cht` es una **referencia de geometría cuasi-2D en OpenFOAM13**, no el caso CFD 3D ni un reemplazo a los experimentos. [Resultados y procedencia](C3D_02_ABLACION_STL_V2_20261118_ES.md) · [análisis de referencia](C3D_02_REFERENCIA_DOCTOR_Y_OPCIONES_MALLADO_20261118_ES.md). No renombrar, mover ni borrar datos históricos.

> **Adenda de identidad 2026-11-12:** `case3d-01` y `C3D_01_metal_mold` siguen siendo referencias **históricas** del primer estudio geométrico. `C3D_02_metal_sand_clean` es la **nueva base de fuentes** para el trabajo 3D, no un CFD ni resultados adicionales. Preservar las referencias existentes y no eliminar la historia sin migración explícita. [Reinicio](C3D_REINICIO_20261112_ES.md).

# MasterProject — identidad del proyecto científico

> **C3D-01 al 10-11-2026:** las mallas 3D y diagnósticos se ejecutaron **solo en la laptop**. `subsetMesh -cellSet materialVolume` conservó **1,209,777 celdas; 151.230 cm³; 15 concavidades, 8 face-tets deficientes, 17 determinantes pequeños y 3 fallos `checkMesh`**. `splitMeshRegions -disconnected` produjo `region1` (molde probable, **825,994 celdas; 3 fallos**) y `region2` (metal probable, **383,783 celdas; 2 fallos**), pero informó **`No interfaces to add`**: no hay interfaz térmica acoplada ni solver CFD 3D ejecutado. `-cellZones 'metal'` permanece **sin ejecutar**. [Registro experimental](C3D_01_ESTADO_REAL_20261110_ES.md). El repositorio y la carpeta local mantienen su identidad MasterProject.


**Estado operativo 2026-11-10:** el usuario confirmó `~/OpenFOAM/MasterProject`, Git `main` y OpenFOAM Foundation 14. Los STL `metal.stl`, `mold.stl` y `mold_repaired.stl` están disponibles en GitHub. La línea Plan D ya cuenta con una primera malla **local y no aceptada** por fallos de calidad; [evidencia y límites](C3D_01_ESTADO_REAL_20261110_ES.md).


**Nombre actual y repositorio GitHub verificado (2026-10-21): `MasterProject`.** El nombre anterior era `QuickCup-Solidification`. GitHub confirmó el mismo ID `1381015792` en el URL nuevo y en el redireccionamiento anterior; no es un segundo repositorio.

## Qué es MasterProject

Proyecto de investigación de maestría sobre solidificación y transferencia de calor conjugada con OpenFOAM Foundation v14: sistemas metal/molde, ecuaciones de energía, entalpía-porosidad, flotación, geometría 2D/3D, análisis térmico, registro de sensibilidad B/C y validación con datos experimentales cuando existan.

El nombre del proyecto es distinto del nombre del espécimen, de un caso o de un directorio histórico. Un estudio etiquetado QuickCup, C14, C3D o V15/V16 **no se renombra ni se reinterpreta automáticamente**.

## Fuentes científicas que no cambian por el nuevo nombre

- `RUN_MASTER_PROTOCOL.md` y `RUN_CASE_REGISTRY.csv`
- `Sources/cases_controlled_buoyancy/` y `Sources/cases_3d/`
- `Analysis/analysis_results/`, `Analysis/analysis_tools/`, bitácoras y matrices experimentales
- Datos locales del investigador, propiedades JMatPro y archivos CAD que no deben subirse de forma indiscriminada
- Ramas, PRs abiertos, resultados y compromisos de validación científica

Las corridas CFD siguen siendo **exclusivamente locales** en la laptop del investigador. FoamLens y el repositorio de coordinación OpenFOAM son opcionales, no dependencias de MasterProject.

## Transición de repositorio

La carpeta Git y el nombre del repositorio son independientes de los nombres internos de casos/archivos. El cambio del nombre en GitHub **ya se completó**: `michels-lab/QuickCup-Solidification` → `michels-lab/MasterProject`. La estructura de los casos, las bitácoras y los resultados siguen intactos.

Una vez realizada la migración, actualizar git remote, enlaces, documentación visible y configuraciones de automatización sin destruir los registros anteriores. Los scripts de investigación y los PRs existentes mantienen su fuente de verdad aquí.
