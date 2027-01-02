> **ACTUALIZACIÓN CANÓNICA C3D-02 / 18-11-2026 — adenda posterior:** estos ensayos independientes del 12–15 de noviembre son historia preservada. El 18-11 se ejecutó una ablación distinta de STL v2 sobre una malla de DOS materiales: hierro v2 + arena antigua → **1 metal / 274,788 arena**; hierro antiguo + arena v2 → **85,350 metal / 0 arena**. Ambas rechazadas; los diagnósticos actuales están en [bitácora nueva](C3D_02_ABLACION_STL_V2_20261118_ES.md), junto al [estudio de la malla del doctor](C3D_02_REFERENCIA_DOCTOR_Y_OPCIONES_MALLADO_20261118_ES.md). No confundirlas con las dos mallas independientes históricas de este documento. CFD 3D no ejecutado.

## 15-11-2026 — Localización de defectos: exportación VTK REAL y análisis geométrico reproducible

El investigador ejecutó `bash scripts/inspect_extracted_mesh_quality.sh` tras descargar la implementación mediante `git pull`. Las opciones **`checkMesh -allGeometry -allTopology -writeSurfaces -writeSets`** fueron aceptadas por Foundation 14. El comando operó exclusivamente sobre **COPIAS** de la malla de hierro y de la arena ya extraída bajo `quality_evidence_01/`.

| Sólido | Celdas físicas | Volumen | Errores en checkMesh | Archivo(s) de defectos |
|---|---:|---:|---|---|
| Hierro | 85,332 | 47.9621 cm³ | **2,422 celdas cóncavas**, 1 check fallido | `metal/postProcessing/checkMesh/constant/concaveCells.vtk` |
| Arena | 274,788 | 103.409 cm³ | **22,737 cóncavas** y **1 celda de determinante bajo**, 2 checks fallidos | `mold/postProcessing/checkMesh/constant/concaveCells.vtk`, `underdeterminedCells.vtk` |

Existe además un **archivo `mold/postProcessing/checkMesh/constant/twoInternalFacesCells.vtk`** (una celda con dos caras internas no fronterizas), correspondiente a una advertencia de topología que no aparece como una tercera comprobación fallida. Esta anomalía podría coincidir o no con la celda de determinante bajo; aún se desconoce su ubicación espacial. `oldInternalFaces type=internal nFaces=97492` es un parche derivado de extracción, NO una interfaz de transferencia de calor con metal. La exportación VTK **NO repara la calidad**. El código de retorno 0 no significa aprobación cuando hay `Failed N mesh checks`.

**Siguiente experimento únicamente de LECTURA:** `scripts/analyze_bad_mesh_vtk.py` analiza los cuatro VTK ya disponibles. Es independiente de librerías VTK/ParaView; acepta legacy VTK ASCII y binario. Muestra rango de coordenadas de los vértices, distribución axial Y en cuatro bandas geométricas del molde (−65.5 a 0 mm), y proximidad de las dos anomalías puntuales de arena. **Los porcentajes son de VÉRTICES de las superficies exportadas, no de las celdas defectuosas**; por sí solos no son una métrica de incidencia por posición ni demuestran causa. Abre después las superficies VTK en ParaView sobre la malla original para localizar si la concavidad se concentra en extremos, aristas o contacto metal-arena.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
python3 scripts/analyze_bad_mesh_vtk.py
```

Este script es solo lectura y **no debe confundirse con mejora de calidad**. El siguiente bloque de optimización de `snappyHexMesh` deberá dirigirse a regiones problemáticas demostradas y retener comparación de volumen, calidad y correspondencia material–interface, sin nuevos cambios indiscriminados de densidad. Fuente opciones `checkMesh` Foundation 14: https://github.com/OpenFOAM/OpenFOAM-14/blob/master/src/functionObjects/utilities/checkMesh/checkMesh.H .

---

## 15-11-2026 — Extracción real de moldVolume confirmada; calidad aún rechazada

**Prueba local REAL `scripts/extract_mold_zone_copy.sh` terminada con OpenFOAM Foundation 14.** La extracción de la zona geométrica `moldVolume` desde `mold_zoned_l2_01` mediante `subsetMesh -cellZone moldVolume -noFields` se efectuó **exclusivamente en la copia** `~/OpenFOAM/C3D02_materials/mold_extracted_l2_01`. `checkMesh -allGeometry -allTopology` encontró:
- **274,788 celdas**, igual a las etiquetas de la zona. **Volumen 0.000103409 m³ = 103.409 cm³**, idéntico al volumen zonal medido anteriormente; CAD arena 102.8431 cm³ (**+0.550 %**).
- **1 región conectada**, `outerBox`: **0 caras**. El dominio de aire quedó excluido en la COPIA, no en la malla madre.
- **Calidad RECHAZADA: 22,737 celdas cóncavas (8.27 % del total) y 1 celda de determinante pequeño (<0.001)**, `Failed 2 mesh checks`, aunque el proceso `checkMesh` devolvió código 0. `Face tets OK` y `Cell volumes OK` no invalidan los dos fallos.
- **Parches derivados:** `outerBox type=patch nFaces=0` y `oldInternalFaces type=internal nFaces=97492`. Este último es **solo una frontera generada por subsetMesh, NO una interfaz térmica funcional**; `faceZone moldInterface` anterior no es un `mappedWall` recíproco.
- La malla del hierro previo alcanzó 85,332 celdas y volumen 47.9621 cm³ (CAD 47.9875), `outerBox=0`, pero tenía **2,422 cóncavas y un fallo exhaustivo**. **Ninguno de los dos sólidos está todavía listo para el solver.**

**Siguiente paso NUEVO: estudiar la distribución espacial de los defectos ANTES de tocar `snapControls` o inventar nuevos umbrales.** Se preparó `scripts/inspect_extracted_mesh_quality.sh` (por correr en laptop) que copia físicamente `metal` y `mold_extracted_l2_01` a `~/OpenFOAM/C3D02_materials/quality_evidence_01/{metal,mold}`, y ejecuta **`checkMesh -allGeometry -allTopology -writeSurfaces -writeSets`** cuando la instalación anuncia esas opciones. Se guardan logs de cada material y conjuntos de geometría problemática, generalmente VTK bajo `postProcessing`, permitiendo visualizarlos en ParaView sin tocar las mallas anteriores. El script muestra métricas, tipos de parches y rutas de evidencia. **Es diagnóstico, no suavizado, ni remallado, ni CFD.**

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/inspect_extracted_mesh_quality.sh
```

**Reglas de aceptación vigentes:** no declarar ni ejecutar CHT/CFD hasta resolver celdas cóncavas/determinantes y demostrar superficies térmicas pertinentes del hierro y de la arena, además de mapear o acoplar ambas geometrías. Las 97,492 caras del parche de extracción NO necesariamente coinciden con la superficie de contacto metal–arena. Guía de opciones `checkMesh`: [Foundation 14 fuente oficial](https://github.com/OpenFOAM/OpenFOAM-14/blob/master/src/functionObjects/utilities/checkMesh/checkMesh.H).

---

## 15-11-2026 — ÉXITO de volumen zonal; preparar extracción física en copia

**Salida nativa REAL proporcionada por el investigador:** ejecutó `bash scripts/measure_mold_zone_volume.sh` y `foamPostProcess` de OpenFOAM Foundation 14 informó para `cellZone moldVolume`: **274,788 celdas**, `volume = 0.000103409` m³ = **103.40900 cm³**. Frente al volumen CAD de arena `0.00010284309608` m³ = **102.84310 cm³**, desviación **+0.550 %**. Esto confirma volumen zonal coherente; no confundir con el **volumen global de 242.208 cm³**, correspondiente a toda la caja auxiliar. Fuente del resultado: salida Ubuntu del investigador de 15-11-2026, `foamPostProcess -constant` en shadow case temporal. El postprocesado preservó archivos anteriores.

**Nueva etapa preparada, sin ejecución local aún:** extraer **solo** las celdas de `moldVolume` en **una copia física separada** `~/OpenFOAM/C3D02_materials/mold_extracted_l2_01`. El script `scripts/extract_mold_zone_copy.sh` verifica insumos y fuentes, rechaza si la carpeta de destino ya existe, copia sin enlaces la carpeta `constant/polyMesh` y el `controlDict` del subcaso zonificado, y ejecuta **Foundation 14 `subsetMesh -cellZone moldVolume -noFields`** *solo en esa copia* (en esta versión `-overwrite` es un alias obsoleto y el comportamiento de sobrescritura es predeterminado, limitado a la carpeta pasada con `-case`). Luego ejecuta `checkMesh -allGeometry -allTopology` en la copia y compara **274788 celdas, volumen 103.409 cm³, cero caras `outerBox`, una región** con los valores esperados; además informa todos los fallos de calidad y parches.

**Precaución fundamental del código fuente Foundation 14:** `subsetMesh` no preserva automáticamente los tipos de frontera de la malla original. Las caras nuevas se asignan por defecto al parche `oldInternalFaces` (u otro indicado); **eso no es una interfaz CHT válida ni un `mappedWall` recíproco** con el hierro. Si `checkMesh` falla por celdas cóncavas, registrar resultado rechazado, no maquillar los umbrales. Malla original y STL sanos permanecen intactos. Nada de solver, `splitMeshRegions` ni fundición activa.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/extract_mold_zone_copy.sh
```

**Aceptación:** el volumen extraído debe coincidir con el volumen zonal previo (±0.1 % es **test de consistencia de extracción**, no precisión metrológica del CAD), celdas 274788, cero `outerBox`, un componente y `Mesh OK` sin fallos exhaustivos. Incluso en ese caso, **faltaría caracterización de parches/cobertura de contacto y construcción térmica**. Referencia del algoritmo real: [`subsetMesh.C`, Foundation 14](https://cpp.openfoam.org/v14/subsetMesh_8C_source.html).

---

## 13-11-2026 — CLASIFICACIÓN GEOMÉTRICA DEL MOLDE: ÉXITO DE ETIQUETADO, VOLUMEN AÚN NO MEDIDO

**Evidencia experimental real enviada por el investigador (Foundation 14), subcaso `mold_zoned_l2_01`:** la orden `test_mold_geometric_zone.sh` completó snappyHexMesh con `refinementSurfaces level (2 2)`, `snap false` y opciones `faceZone moldInterface;`, `cellZone moldVolume;`, `mode inside;`, `faceType internal;`. El log reportó `Found 1 closed, named surfaces. Assigning cells in/outside these surfaces to the corresponding cellZone`.

| Métrica | Resultado real |
|---|---:|
| Celdas globales | 568,135 |
| `cellZone moldVolume` (cellLabels) | **274,788** |
| `faceZone moldInterface` (faceLabels) | **97,492** |
| Volumen GLOBAL | **0.000242208 m³ = 242.208 cm³** (caja auxiliar íntegra) |
| Volumen CAD molde | **0.00010284309608 m³ = 102.8431 cm³** |
| `outerBox` | **15,164 caras** |
| Calidad | `Face tets OK`, **49,034 celdas cóncavas**, **1 check fallido** |
| Estado de extracción | **NO extraído** |

**Interpretación:** esta vez `snappyHexMesh` etiquetó 274,788 celdas de la zona interna, pese a retener aire en la malla global. Esto demuestra clasificación **en número de etiquetas**, no su volumen ni validez de una eventual extracción. `faceZone` no equivale a parche térmico `mappedWall`. `checkMesh exit=0` pese a `Failed 1 mesh checks` **NO es aprobación**; `snap false` significa que no existe una malla final con superficie ajustada.

**Siguiente etapa sin generar mallas:** medir el volumen de la **`cellZone moldVolume`**, no el volumen global, usando `volFieldValue` nativo de Foundation 14 (`cellZone moldVolume; operation none; fields ();`): su inicialización informa `number of cells = N` y `volume = V` mediante `fvCellZone::V()`. Se prepara `scripts/measure_mold_zone_volume.sh`, que ejecuta `foamPostProcess -constant -dict ...` en un **caso sombra temporal**, con un enlace de lectura a `constant/polyMesh` original. Cualquier posible carpeta `postProcessing` se escribirá **solo en el caso sombra**; ni geometrías ni casos originales se modifican.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/measure_mold_zone_volume.sh
```

Se informará el volumen en m³ y cm³ y la desviación contra 102.8431 cm³; ±5 % es solo un **filtro exploratorio de plausibilidad**, **no criterio de aceptación de mallado físico**. Si Foundation 14 rechaza el diccionario/tiempo sin campos, se dará el diagnóstico sin volver a remallar, para ajustar el postprocesamiento. **Todavía NO ejecutar `subsetMesh`, `splitMeshRegions`, CHT ni solver 3D** hasta conocer volumen y revisar la calidad/contorno de una extracción en una COPIA. Fuente técnica: [`volFieldValue` Foundation 14](https://cpp.openfoam.org/v14/classFoam_1_1functionObjects_1_1fieldValues_1_1volFieldValue.html), [`foamPostProcess` Foundation 14](https://cpp.openfoam.org/v14/foamPostProcess_8C.html).

---

## 13-11-2026 — Nivel 3 NO corrigió la fuga; cambiar de método de clasificación

**Evidencia del investigador, ejecución local `scripts/test_mold_level3_castellation.sh`**:
- `After introducing baffles : cells:2334123`; `Selected for keeping : 2334117`; `After subsetting : cells:2334117`. El recorte eliminó **seis celdas**; el método por conectividad volvió a retener esencialmente el exterior.
- `checkMesh`: 2,334,117 celdas finales, dos parches, un componente, `Total volume = 0.000242208` m³ = **242.208 cm³**. Esta cantidad coincide EXACTAMENTE con el volumen de la caja rectangular original: `0.058 × 0.072 × 0.058 = 0.000242208` m³. **No se aisló arena de volumen CAD ~102.8431 cm³**.
- `outerBox = 17543` caras. `Face tets OK`, 225,732 celdas cóncavas y `Failed 1 mesh checks`; `checkMesh rc=0` NO implica aprobación. `snap false` implica malla castellated sin ajuste y NO es calidad final.
- L2 y L3 fallaron en el MISMO mecanismo, aunque L3 generó unas cuatro veces más celdas; **NO continuar a niveles 4+** sin evidencia nueva. `surfaceCheck` ya aprobó integridad del STL; no hay razón para repararlo ciegamente.

**Ruta alternativa todavía dentro de snappyHexMesh (código preparado, aún NO ejecutado):** en el diccionario de Foundation 14 existen `faceZone`, `cellZone` y `mode inside` para superficies cerradas, conforme al diccionario oficial `OpenFOAM-14/etc/caseDicts/annotated/snappyHexMeshDict`: https://github.com/OpenFOAM/OpenFOAM-14/blob/master/etc/caseDicts/annotated/snappyHexMeshDict . El nuevo `scripts/test_mold_geometric_zone.sh` usa el mismo STL sano, el punto anterior comprobado y el **nivel L2** (sin añadir refinamiento), pero etiqueta explícitamente el volumen interior del molde como `cellZone moldVolume` y la superficie como `faceZone moldInterface`, con `mode inside`; `snap false` permite observar la etapa de clasificación sin el desplazamiento de vértices.

Se ejecuta UNA sola vez en `~/OpenFOAM/C3D02_materials/mold_zoned_l2_01`; nunca se sobrescriben metal ni los ensayos anteriores. Se reportan número de celdas globales, cantidad de etiquetas en `cellZone moldVolume` y `faceZone moldInterface`, volumen GLOBAL, caras `outerBox`, calidad preliminar y selección de celdas. **No asumir que la etiqueta por sí sola eliminó el exterior; identificar celdas en un zone NO produce una malla física aceptada, ni prueba volumen de material ni contacto CHT.** Si esta clasificación tampoco funciona, el siguiente enfoque es segmentación geométrica controlada sobre una COPIA de malla (p. ej. `surfaceToCell` y extracción con conjuntos regenerados en el mismo estado), sin reusar los conjuntos obsoletos de C3D-01.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/test_mold_geometric_zone.sh
```

[Guía Foundation 14](https://cpp.openfoam.org/v14/snappyHexMeshConfig_8C.html). G1, interfaz y CFD continúan BLOQUEADOS.

---

## 13-11-2026 — surfaceCheck Foundation 14 APROBADO; hipótesis siguiente: resolución insuficiente de castellation

**Resultado local real recibido:** `surfaceCheck -checkSelfIntersection constant/geometry/mold_repaired.stl` terminó con código 0 y reportó:
- 3,084 triángulos, 1,544 vértices, bbox del STL en mm `(0,-65.5,0)` a `(51.8,0,51.8)` (redondeado).
- `Surface has no illegal triangles.`, `Found 0 nearby points.`
- `Surface is closed. All edges connected to two faces.`
- `Number of unconnected parts : 1`, `Number of zones (connected area with consistent normal) : 1`.
- **`Surface is not self-intersecting`**.

La superficie es geométricamente válida **según las pruebas realizadas por surfaceCheck**. Esto NO certifica su resolución por la malla volumétrica. En los dos ensayos previos `mold` y `mold_offface_01`, la eliminación de celdas en castellated phase quitó **solo 1 de 568,135 celdas**, conservó `outerBox` (15,164 caras) y 242.142 cm³. La selección, no el movimiento de puntos durante `snap`, ya falló antes de la fase de ajuste de superficie. Se han descartado: cambiar solo `insidePoint`, asumir que el STL está abierto y atribuir la fuga a autointersecciones.

**Hipótesis aún NO demostrada:** el refinamiento superficial previo era `level (2 2)`, es decir malla inicial de 2 mm y celdas superficiales nominales de 0.5 mm. Si hay detalles del contorno que no forman barreras cerradas a 0.5 mm, un nivel más puede cambiar la conectividad. Para discriminar ese mecanismo sin confundir con los defectos de `snap`, se ha programado un **único** ensayo de arena con `refinementSurfaces level (3 3)`, celdas superficiales nominales de 0.25 mm, **`snap false`** y límite de 3,200,000 celdas de refinamiento. Se genera solamente `~/OpenFOAM/C3D02_materials/mold_level3_cast_01`; ni hierro ni mold previos se modifican. La prueba NO es CFD, NO es interfaz CHT, NO pretende certificar calidad de malla final.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/test_mold_level3_castellation.sh
```

El script muestra cuántas celdas se retienen ANTES de snapping, volumen total, parches `outerBox` y calidad preliminar. Si sigue reteniendo el exterior, no se harán más cambios aleatorios a los puntos interiores ni se asumirá que basta con aumentar indefinidamente la densidad; habrá que estudiar las intersecciones entre superficie y caras de celda y la resolución de tramos delgados. **La misma malla de hierro sigue volumétricamente bien aislada, pero con 2,422 cóncavas y un fallo `checkMesh`.**

---

> **Diagnóstico 12-11-2026: el recorte eliminó UNA SOLA celda.** Los dos logs de `snappyHexMesh` muestran, antes de recortar: `After introducing baffles : cells:568135`; selección: `Selected for keeping : 568134 cells`; y después: `After subsetting : cells:568134`. Por tanto la separación entre la arena y el exterior **no se produjo en la malla volumétrica**. Se retuvo ~99.9998 % de las celdas en ambas pruebas, pese a cambiar `insidePoint`. Esto es evidencia de conectividad/recorte, **no una identificación inequívoca de qué parte del STL o qué faceta la causa**.

**Corrección al diagnóstico:** `inspect_mold_leak.sh` anterior omitía por completo `surfaceCheck` porque exigía dos opciones simultáneas: `-checkSelfIntersection` y `-outputThreshold`. La instalación del investigador no anuncia ambas. El script ahora detecta solo `checkSelfIntersection`; cuando existe, ejecuta `surfaceCheck -checkSelfIntersection STL`, y si no, `surfaceCheck STL` para comprobar al menos la topología. **Se ejecuta desde un directorio temporal creado mediante `mktemp -d`**, porque versiones de Foundation pueden generar archivos `badFaces`, `problemFaces` y `selfInterPoints.obj`. La carpeta temporal se elimina en el trap al salir; ni STL ni mallas o logs históricos se sobrescriben. La salida de `surfaceCheck` nativa en Ubuntu **todavía no se ha recibido**, así que no declarar existencia/ausencia de autointersecciones.

**Comando único, sin remallar:**

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/inspect_mold_leak.sh
```

> **RESULTADO DEL ENSAYO `mold_offface_01` (12-11-2026): HIPÓTESIS DESCARTADA COMO SOLUCIÓN.** El investigador ejecutó el nuevo punto `insidePoint (0.0043 -0.0207 0.0259)` m, interior al STL reparado y separado de las caras regulares de `blockMesh`. **El resultado fue idéntico al ensayo original:** 568,134 celdas, 1 componente, 2 parches, volumen **0.000242142 m³ = 242.142 cm³** frente a CAD arena 102.8431 cm³, **15,164 caras `outerBox`**, 13,367 celdas cóncavas, 10 face-tets defectuosos y 2 fallos `checkMesh -allGeometry -allTopology`. El log confirmó `Selected for keeping : 568134 cells`. Por tanto, **la coincidencia del primer punto con una cara NO explica por sí sola la retención del exterior**. No crear más puntos candidatos ni aumentar el refinamiento sin estudiar cómo se cierran las superficies en el recorte de celdas.

**Inspección de geometría versionada, independiente de OpenFOAM:** `mold_repaired.stl` contiene 3,084 triángulos, 1,544 vértices únicos, 4,626 aristas (todas incidentes a dos caras), orientación de aristas consistente y un componente de superficie. Su volumen firmado es ~102.843097 cm³, consistente con el CAD histórico. **Eso demuestra cierre topológico en la triangulación, NO descarta autointersecciones ni una fuga de conectividad en la malla refinada.** Hay triángulos con aristas muy cortas y proporciones muy alargadas; también se observaron triángulos delgados en el STL del hierro, así que **no atribuir causalidad únicamente a esa propiedad**.

**Próximo paso NO DESTRUCTIVO:** `bash scripts/inspect_mold_leak.sh` sobre los logs ya generados y `surfaceCheck -checkSelfIntersection -outputThreshold 0` (solo si ambas opciones están disponibles en la instalación), sin `blockMesh`, sin `snappyHexMesh`, sin `subsetMesh`, sin modificar los STL ni la malla de hierro. Solo después de revisar las salidas decidir si el problema es autointersección, fuga durante rasterización de superficie, topología de `snappyHexMesh` o conviene generar el volumen de la arena con una herramienta alternativa. **Sigue sin existir CHT ni CFD 3D aprobado.**

> **RESULTADO LOCAL POSTERIOR — 12-11-2026, reanudación `retry1` ejecutada:** las dos mallas corrieron realmente, pero ninguna aprobó `checkMesh -allGeometry -allTopology`. **Metal:** 85,332 celdas; volumen **4.79621e-5 m³ = 47.9621 cm³** frente a STL 47.98749 cm³ (**−0.053 %**); `outerBox` 0 caras; `Face tets OK`; **2,422 celdas cóncavas y 1 check fallido**. **Arena:** 568,134 celdas; volumen **2.42142e-4 m³ = 242.142 cm³** frente a STL 102.8431 cm³ (**+135.4 %**); `outerBox` **15,164** caras; **13,367 cóncavas, 10 face-tets deficientes, 2 checks fallidos**. El hierro está aislado volumétricamente pero su calidad no está aprobada; la arena conserva exterior y no puede utilizarse para CHT.

**Hallazgo de configuración respaldado por `system/blockMeshDict`:** el `insidePoint` anterior de arena `(0.003 -0.0200 0.0259)` m tiene **x=3 mm**, exactamente una cara de la caja uniforme de paso x = (55−(−3))/29 = **2 mm**, con caras en −3, −1, 1, **3**, 5 mm, etc. OpenFOAM Foundation 14 requiere que `insidePoint` no coincida con una cara antes o durante refinamiento ([manual Foundation 14](https://doc.cfd.direct/openfoam/user-guide/snappyhexmesh)). Esto **podría contribuir** a la selección incorrecta, pero todavía no está demostrado como única causa. Mediante prueba geométrica independiente de rayos sobre `mold_repaired.stl`, el candidato **`(4.3 −20.7 25.9)` mm** = `(0.0043 -0.0207 0.0259)` m está dentro del molde; sus componentes no coinciden con los planos de la caja original ni con la subcuadrícula nominal de 0.5 mm. No es todavía un éxito de mallado.

**Siguiente ensayo único y localizado:** se añadió `scripts/try_mold_offface.sh`, que crea **solamente** `~/OpenFOAM/C3D02_materials/mold_offface_01` (sin modificar `metal/` ni `mold/` previos), usa el nuevo punto, ejecuta `blockMesh` + `snappyHexMesh` + `checkMesh` del molde una sola vez y rechaza el resultado si `outerBox>0`, volumen incompatible o fallos de calidad. Se conservan los logs anteriores. **No ejecutar** `resume_material_meshes.sh` otra vez, ni activar solver.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/try_mold_offface.sh
```

> **RESULTADO REAL 2026-11-12, primer intento con mallas independientes:** **ambos subcasos se detuvieron antes del refinamiento** en `snappyHexMesh` por `FOAM FATAL IO ERROR: keyword allowFreeStandingZoneFaces is undefined` dentro de `castellatedMeshControls`. `blockMesh` de metal y mold sí terminó, pero **no hay mallas físicas individuales generadas ni resultados `checkMesh` de este intento**. El fallo es exclusivamente una opción omitida del diccionario, no prueba de STL o material defectuoso. Se añadió `allowFreeStandingZoneFaces false;` a la plantilla y `scripts/resume_material_meshes.sh` para reanudar **sobre las mismas carpetas existentes**, conservar `log.snappyHexMesh`, crear `log.snappyHexMesh.retry1` y `log.checkMesh.retry1`, sin ejecutar de nuevo `blockMesh`. Ejecutar **una vez**:

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/resume_material_meshes.sh
```

**Si el script encuentra otro estado o reintento previo, aborta sin sobrescribir la evidencia.** El resultado posterior sigue sin equivaler a CHT/CFD verificado.

# C3D-02 — mallas independientes por material, segundo diseño (12-11-2026)

**Estado:** preparado en GitHub; **NO ejecutado en laptop**. No es una validación CFD ni un reemplazo de la bitácora del ensayo anterior.

## Por qué cambiar la estrategia

Primera prueba C3D-02: `snappyHexMesh` terminó, pero `checkMesh -allGeometry -allTopology` informó **589,701 celdas, volumen 242.130 cm³, 14,586 celdas cóncavas, 10 face-tets malos y dos verificaciones fallidas**. `outerBox` tenía 15,929 caras; conservó exterior pese a `insidePoints` en dos materiales. El log confirma:
- `Keeping all cells in regions containing any point in 2(...)`
- `Selected for keeping : 589701 cells`
- `cellZone metal` y `faceZone metalInterface`, pero solo un componente global conectado.

**Diagnóstico geométrico adicional por inspección de STL versionados (12-11, cálculo independiente por rayos triangulares, no ejecutado con OpenFOAM):** el punto `(25.9,-20,25.9) mm` está dentro de `metal.stl` y fuera de `mold_repaired.stl`; `(3,-20,25.9) mm` está dentro del molde reparado y fuera de metal. Por tanto los dos puntos eran coherentes con las geometrías, y cambiarlos arbitrariamente no es un plan técnico. Ambos STL son superficies cerradas comprobadas en el historial. Compartir algunos vértices CAD tampoco demuestra conformidad de la malla ni parche térmico.

## Nueva estrategia con menor ambigüedad

Crear dos mallas **independientes** bajo una sola carpeta de trabajo, sin tratar de conservar dos materiales mientras aún existe aire conectado:

| Carpeta dentro del workspace | STL cerrado | Punto interior [m] | Volumen CAD [m³] |
|---|---|---|---|
| `metal/` | `metal.stl` | `(0.0259 -0.0200 0.0259)` | `4.79874896432e-5` |
| `mold/` | `mold_repaired.stl` | `(0.003 -0.0200 0.0259)` | `1.0284309608e-4` |

Cada malla tiene una sola `geometry` de `snappyHexMesh`, una superficie cerrada `patchInfo wall` y **un** `insidePoint` (Foundation 14). Se usa el `blockMesh` auxiliar de 58×72×58 mm y refinamiento (2 2); ninguna entrada `cellZone` o `faceZone` se asigna arbitrariamente en esta etapa. Si el mallado funciona, cada subcaso representa físicamente un único material.

## Comando único

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/run_material_meshes.sh
```

El script crea una sola carpeta `~/OpenFOAM/C3D02_materials` con subcarpetas `metal/` y `mold/`. **No sobrescribe** nada si ya existe. Ejecuta `blockMesh`, `snappyHexMesh -overwrite`, `checkMesh -allGeometry -allTopology` independientemente en cada una y guarda logs por material. No usa `subsetMesh`, `topoSet`, `splitMeshRegions`, ni CFD.

## Aceptación conservadora

- **Calidad:** `checkMesh -allGeometry -allTopology` debe finalizar con `Mesh OK`, sin checks fallidos y con código de salida 0.
- **Exterior:** `outerBox` debe tener **0** caras (o no aparecer como patch); esta condición es necesaria, **no suficiente**.
- **Volumen:** tolerancia exploratoria ±10% para detectar fallos groseros, **no aceptación metrológica**. Se requiere una comparación geométrica más estricta antes de aprobar las mallas para transferencia térmica.
- **Contactos:** las dos mallas independientes **no poseen aún parches `mappedWall` recíprocos**. Debemos estudiar posición de las superficies, áreas, orientaciones y compatibilidad de mapeo térmico para `metal_to_mold` / `mold_to_metal` en una etapa posterior. El script **no fusiona ni publica un CFD**.
- **No borrar** `~/OpenFOAM/C3D02_mesh` (primera prueba), las fuentes CAD ni carpetas anteriores antes de consolidar evidencia.

**Referencia:** [bitácora de primer mallado](C3D_02_MALLADO_INICIAL_20261112_ES.md) · [manual OF14](../OPENFOAM_COMMAND_MANUAL_ES.md) · [caso fuente](../Sources/cases_3d/C3D_02_metal_sand_clean/README.md). Mantener RUN_CASE_REGISTRY.csv en `PREPARED_NOT_RUN`.
