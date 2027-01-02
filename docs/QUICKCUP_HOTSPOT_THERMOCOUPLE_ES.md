# QuickCup: seguimiento del punto caliente y selección del termopar

No modificar los campos, la física ni los casos originales. El máximo axial no es el máximo volumétrico; una región dentro de 0.5 K del máximo es una banda de diagnóstico, no un único punto. El último líquido se define con umbral explícito de fracción líquida (por defecto 0.01); la ventana de datos puede quedar censurada.

## Ejecutar los 101 estados archivados (0–10 s)

Desde la raíz del repositorio (ruta anterior a la reorganización, añadir Sources/ si ya se integró):

```bash
python3 tools/quickcup_hotspot.py profiles \
  --case cases_3d/C3D_04_rounded_multiblock_pilot/C14_3D_A_faithful \
  --end 10 --step 0.1 --out /tmp/quickcup-hotspot-A-101
```

## Campo volumétrico de la corrida guardada (A y B, 200/300 s si existe)

Usar una copia independiente del caso reconstruido, estático, ASCII y con todos los estados deseados. No ejecutar solver ni remallar. Con Foundation 14 cargado, generar C y V en un tiempo de esa copia (no en la evidencia original); consultar `foamPostProcess -list` para confirmar disponibilidad de writeCellCentres y writeCellVolumes:

```bash
foamPostProcess -case "$COPY" -region metal -time 0 -func writeCellCentres
foamPostProcess -case "$COPY" -region metal -time 0 -func writeCellVolumes
python3 tools/quickcup_hotspot.py volume --case "$COPY" \
  --geometry-time 0 --expected-cells 8960 --end 10 --step 0.1 \
  --out /tmp/quickcup-volume-A-10s
```

Ajustar número de celdas y calendario a cada caso real, no extrapolar datos faltantes. Para B la referencia 10 s tiene 92200 celdas metal, pero verificar el caso específico. Comprobar que phaseChangeSource:alpha1 es fracción líquida. Candidatos por defecto sobre el eje x=z=25.9 mm, fondo y=-40 mm; cambiar según CAD. La salida contiene máximos, centroides ponderados por volumen, fracción líquida media, intervalo observado de último líquido, mapeo de candidatos a centros de celda, RMSE temporal y SHA256 de entradas. El centro de celda más próximo es una aproximación, no interpolación del termopar. No se afirma validación experimental ni solidificación completa fuera de la ventana.

## Evidencia preliminar, muestra de 21 tiempos

Caso A C14 fiel, base 99412528b67538d53815f443cc180cdbe49dfed9. Perfil axial de 80 muestras por estado, cada 0.5 s, temperatura interpolada linealmente. Máximo a 2 s: 29.25–29.75 mm; a 4 y 4.5 s: 38.75 mm; a 10 s: 34.25 mm. En 0–10 s, RMSE aproximado 8.590 K a 20 mm, 2.215 K a 35 mm, 1.554 K a 36 mm, 1.346 K a 37 mm, 2.063 K a 38 mm. Mejor entre diez alturas ensayadas: 37 mm, no óptimo experimental. En 5–10 s el menor RMSE es 36 mm (0.264 K). Al final, fracción líquida volumétrica media 0.897245: no se conoce el último punto en solidificar.

Próximo criterio: comparar A/B con ventana completa de solidificación, temperatura máxima, región caliente, último líquido, curvas de enfriamiento, sensibilidad de posición y restricciones de inmersión y protección del sensor. No se cambia la ubicación física antes de esa evaluación.

## Comparación ampliada A/B: 202 estados, 14 alturas

Fuente A: commit 99412528b67538d53815f443cc180cdbe49dfed9, archivo C14_3D_A_faithful/postProcessing/metal/verticalProfiles. Fuente B: commit 8f8135876275434363f8cd37a32f73190417f578, analysis_results/C3D05_B_C14/corrected-20261124-162048/postProcessing/metal/verticalProfilesB3D; recuperación de muestreo con geometría corregida, no nuevo solver. Cada perfil tiene 80 muestras, misma línea x=z=25.9 mm, de y=-39.75 a -0.25 mm, 0–10 s cada 0.1 s. Total 16160 muestras. Las temperaturas publicadas tienen precisión limitada; no confundir décimas de milímetro o centésimas de K con incertidumbre física.

En A el máximo axial alcanza 38.75 mm a 3.8–4.9 s; en B a 3.6–4.7 s. Ambos terminan con máximo axial a 34.25 mm (A: 1471.05 K; B: 1471.51 K). En estados con empate se conserva el intervalo de altura, no un máximo ficticiamente único.

Resultados reproducibles: [tabla A/B](../reports/quickcup-hotspot/axial_AB_ranking.csv). RMS integrado por trapecios, ponderación igual entre ambos modelos, error máximo sobre estados guardados. Entre 14 alturas, 36.5 mm minimiza RMS conjunto (1.3194 K), 37 mm minimiza peor error (2.725 K), frente a 8.3315 K RMS conjunto y 22.555 K peor error a 20 mm. El intervalo 36.5–37 mm corresponde a 3–3.5 mm bajo la superficie nominal, demasiado cerca para aprobar sin verificar inmersión, tolerancia de llenado, protección y tamaño de unión. No es una recomendación de fabricación. La similitud A/B es corroboración cualitativa, no independencia formal de malla. El análisis se limita a 0–10 s, no a solidificación completa.

El workflow comprueba los 202 estados contra la tabla y conserva trayectorias y huellas de entrada. Para ejecutar B localmente utilizar el checkout histórico y `--profile-group verticalProfilesB3D` en modo profiles.

## Extensión de campaña: fase completa y derivadas (2027-01-02)

Herramienta adicional `tools/quickcup_hotspot_campaign.py` y CI de solo lectura para los archivos científicos fijos A/B de 0–200 s (SHA de archivo y partes verificados antes de leer), y B adaptativo 200–300 s como continuación separada. Usa 17 líneas nativas, coordenadas de manifiesto, candidatos y fracción líquida. Guarda T(t), dT/dt (Lagrange de tres puntos con reloj real), curvatura cruda (sensible al redondeo) y pendientes de regresión local 0.4/1 s. No atribuye eventos a TAS o recalescencia. Reporta último líquido **muestreado** con umbrales 0.01/0.001 y primer promedio volumétrico cero observado; no último punto volumétrico ni validación física. 200–300 s: coordenadas de referencia adaptativa verificadas contra muestras; no se afirma identidad completa de la corrida ni se empalma automáticamente con archivo fijo. Resultados por CI pendientes de observar en este commit.

### Evidencia verificada directamente de series y perfiles publicados

[Cuatro campañas a 200 s](../reports/quickcup-hotspot/phase_timing_200s.csv): la sonda central registra cero líquido 12.0–14.9 s antes del promedio volumétrico, en las series de 0.1 s. No es el tiempo exacto de solidificación física. [Continuación B 200–300 s, 11 perfiles centrales de 80 muestras](../reports/quickcup-hotspot/late_axial_B_300s.csv), SHA bb59318cc722ec904dbf49d5b57881044d059861: el máximo axial retorna a 23.25–23.75 mm a 200 s y 21.75 mm a 300 s; fase muestreada cero. El óptimo de la ventana 0–10 s no se extrapola a la fase final ni al enfriamiento del sólido. La CI inicial de campaña detectó recorte horizontal nativo: por ejemplo, B a 200 s tiene 68/70/72 muestras en los diámetros horizontales x/z de alturas 10/20/30 mm. Se preserva únicamente soporte real sobre la rejilla original; no rellenar posiciones fuera del metal, ni admitir huecos interiores o una línea vertical incompleta. Reejecución pendiente en el nuevo SHA.

## Campaña Gmsh completa: evidencia ejecutada 2027-01-02

[CI 53258590265](https://github.com/michels-lab/MasterProject/actions/runs/53258590265), jobs B fijo y continuación B aprobados en `908380bd`. [B fijo 0–200 s](../reports/quickcup-hotspot/campaign_B_fixed_200s_summary.json): 2001 estados, 1300 muestras por estado (17 líneas), 200001 muestras de sonda nativa. Último líquido muestreado a 129.3 s: altura 27.25 mm para alpha>0.01, 26.25–27.75 mm para alpha>0.001. Primer promedio volumétrico cero a 129.4 s. Ranking hasta ese tiempo: 30 mm RMSE 3.217 K, 25 mm 3.316 K, 20 mm 10.618 K, 37 mm 13.384 K. En 0–200 s gana 25 mm (2.701 K); diferencia máxima entre máximo de las 17 líneas y axial 6.16 K a 4.9 s. [B adaptativo continuación 200–300 s](../reports/quickcup-hotspot/campaign_B_continuation_300s_summary.json): 1001 estados, 1300 muestras por estado, 5001 registros de sonda, alpha media y muestreada cero en la ventana; 25 mm RMSE 0.219 K, 20 mm 0.241 K. No empalmar fijo/adaptativo como una misma corrida. Ambas salidas contienen T, dT/dt, pendientes 0.4/1 s y curvatura cruda con cautela por redondeo; no son identificación de eventos metalúrgicos ni validación física. Priorizar 25–30 mm para contrastar con A completo y volúmenes locales. Aún no aprobar cambio físico de sensor.

## Tecnología por corrida, no ubicación final del termopar

El motor `tools/thermal_probe_engine.py` no depende de un solver ni de una geometría QuickCup fija. `tools/thermal_probe_native.py` lee campos nativos reconstruidos ASCII, con posiciones fijas en coordenadas SI, malla estática o C/V por estado. [Configuración ilustrativa](examples/thermal_probe_native_example.json): adaptar calendario, región, campos, fase, distancia de mapeo y resolución a cada corrida. No es una configuración de fabricación ni un parámetro físico del solver.

```bash
python3 tools/thermal_probe_native.py --case "$COPY" \
  --config "$CONFIG" --out "$NEW_RESULTS"
```

Los centros C y volúmenes V se generan con las utilidades de postprocesamiento de la instalación OpenFOAM en una copia independiente, no en la evidencia original. Confirmar nombres, tiempo y orden de celdas; para malla variable generar ambos para cada estado, incluso si cambia el número de celdas. No se ejecuta CFD. El calendario explícito `discover_states` rechaza tiempos faltantes y nombres numéricos ambiguos; alternativamente `states` especifica label, time_s y cells. La selección de candidatos usa exactamente uno de: `candidates` (coordenadas explícitas), `candidate_grid` (min/max/step xyz en m) o `candidate_support` (centro real por voxel de la malla metálica inicial). Se limita el número de candidatos; no se confunde esa resolución con precisión física. El mapeo al centro de celda más cercano dentro de un radio explícito no demuestra contención de la unión del sensor. Si un punto sale del soporte o no tiene datos, queda excluido de rankings que exigen cobertura completa.

- A/B: región metal, campo T y fracción líquida relativa al metal declarada explícitamente.
- C: máscara de ocupación metálica independiente. Si la fuente almacena alpha.metal.solid como fracción del volumen total de celda, declarar `solid_volume_fraction_of_cell`; se calcula 1-alphaSolid/alphaMetal solamente dentro del soporte metálico elegible, rechazando sobreasignaciones físicas. Para fracción líquida de celda existe `liquid_volume_fraction_of_cell`. Verificar el significado del campo real, no deducirlo del nombre. No se declara validado el solver de contracción.
- D: admitir el nombre real del campo de fracción líquida y su base masa/volumen. Por ejemplo, el candidato D5 documenta `<nombreModelo>:alpha1` derivado de fracciones másicas gamma y eutéctica; verificar su publicación y reloj antes de usar. El promedio ponderado por volumen de una fracción másica no es una integral de volumen líquido. No se declara validada la cinética.

Salidas: `hotspot_trajectory.csv/.vtp`, `probe_curves.csv` (T, fase, coordenadas y distancia real de mapeo para todos los candidatos), `candidate_metrics.csv`, `candidate_thermal_curves.csv` (T, primera/segunda derivada, pendientes 0.4/1 s, mejores tres por criterio y candidatos solicitados; sin derivadas sobre huecos), `candidates_*.vtp` por ventana, `last_sampled_liquid.vtp` cuando existe, y snapshots de banda caliente `hot_*.vtp` si se solicita. El JSON conserva ranking RMS, peor error, cronología de último líquido, Pareto no ponderado y cobertura. Las posibles subidas térmicas se filtran por amplitud, duración, pendiente y presencia de líquido: diagnóstico numérico, no identificación metalúrgica automática de recalescencia. La tolerancia de redondeo de fase es 1e-12, se informa conteo y magnitud, no se relajan errores mayores.

La herramienta de perfiles `quickcup_hotspot_campaign.py` usa ahora el mismo motor sobre coordenadas reales de las 17 líneas; conserva duplicados específicos de líneas, no inventa cobertura volumétrica. Se pueden configurar ventanas, umbrales, stride espacial y candidatos adicionales para exportación de curvas con `--probe-config`. Los resultados no fijan una ubicación para otras corridas ni sustituyen el diseño experimental.

## Verificación de la tecnología sobre tres campañas reales

[CI 53260827136](https://github.com/michels-lab/MasterProject/actions/runs/53260827136), fuente `2cddff0d9e24ea555b3ffb47b6aa5286c8b04dc4`, cuatro jobs aprobados. [A 0–200 s](../reports/quickcup-hotspot/spatial_A_fixed_200s_summary.json), [B 0–200 s](../reports/quickcup-hotspot/spatial_B_fixed_200s_summary.json), [B adaptativo 200–300 s](../reports/quickcup-hotspot/spatial_B_continuation_300s_summary.json). Se procesaron 5,003 estados (ventanas separadas, sin empalmar corridas), 1,300 muestras/estado (6,503,900 muestras); las 1,300 posiciones muestreadas, no necesariamente únicas en coordenadas, tuvieron cobertura completa en cada ventana de los tres análisis. Pareto con tres criterios, sin fijar pesos ni ubicación. A: 449 correcciones de redondeo acotadas, máximo 3.36049e-16, no modificación de archivos de entrada. Último líquido muestreado A a 131.9 s y B a 129.3 s para umbral 0.001, intervalos de altura 24.75–27.25 mm y 26.25–27.75 mm; promedio volumétrico guardado cero 132.0 y 129.4 s respectivamente. A presenta diferencia máxima fuera del eje 21.3 K a 14.1 s y B 6.16 K a 4.9 s: no reducir el diagnóstico a la línea axial. Los rankings de las primeras ventanas difieren de los de solidificación completa y sus criterios pueden discrepar. Los JSON y artefactos son un resultado de prueba por corrida, **no una selección de sensor físico**. El motor nativo y sus adaptadores de geometría variable/VOF se prueban con fixtures sintéticas; no se han procesado aún volúmenes locales reales completos. No se modifican hitos científicos ni se ejecuta CFD.

Para animar la banda caliente en ParaView, abrir `hot_region.pvd` (volumen nativo, si `vtk_stride>0`) o `spatial_candidates/sampled_hot_region.pvd` (solo puntos de líneas; `hot_vtk_stride` configurable, predeterminado 10 estados). Cada archivo .vtp conserva el tiempo real en la colección; no representa una superficie continua ni se inventan celdas entre líneas.

Para comparar corridas independientes, `python3 tools/thermal_probe_compare.py --run A=/ruta/A/spatial_candidates/summary.json --run B=/ruta/B/spatial_candidates/summary.json --window full --frame-id MARCO_COMUN_VERIFICADO --out /ruta/nueva/comparacion`. Requiere mismo marco cartesiano declarado y extremos de ventana idénticos. Conserva métricas por corrida, diferencias y dispersión espacial, excluye coincidencias ambiguas/no biyectivas o cobertura incompleta. No suma errores ni decide ubicación física. CI compara A/B fijos 0–200 s; las ventanas de fin de fase distintas se analizan por separado. No comparar fracciones con distinta base física sin una revisión de definición.

## Extractor nativo Foundation 14: contención real

El backend recomendado para análisis de campos completos es `thermalProbeExtract` en `tools/native_thermal_probe`. Lee una malla y sus campos nativos por estado con `meshSearch::New(mesh).findCell(point)`: un punto sin celda o con ocupación metálica insuficiente no se puntúa. El valor sigue siendo constante por celda (no un modelo de unión finita ni interpolación); la interfaz VOF dentro de una celda mixta no se reconstruye para determinar la inmersión exacta. La rama ASCII/centro próximo se mantiene explícitamente como aproximación.

Construir fuera de cualquier worktree activo, con Foundation14 cargado:
```bash
BUILD="$(mktemp -d)"
mkdir -p "$BUILD/bin"
cp -a tools/native_thermal_probe "$BUILD/src"
export FOAM_USER_APPBIN="$BUILD/bin"
wmake "$BUILD/src"
python3 tools/thermal_probe_native.py --case "$FROZEN_CASE" --config "$CONFIG" \
  --extractor "$BUILD/bin/thermalProbeExtract" --out "$NEW_RESULTS"
```

En configuración nativa quitar `max_mapping_distance_m` (no se usa radio) y no se requiere C/V ni `geometry_label`. El reloj se obtiene de los directorios guardados solicitados; recuentos de celdas explícitos opcionales se verifican si se entregan. `mesh_mode=per_state` reconstruye el registro de malla para cada instante, no transporta IDs de una malla a otra. Para `static` rechaza cambios de polyMesh. Usar una copia congelada reconstruida, nunca un caso con solver activo. Se verifican hashes de campos usados, system/constant, mallas por estado y ejecutable antes/después; dependencias externas de includes requieren custodia adicional. No se ejecuta solver ni funciones de postprocesamiento automáticas. La prueba nativa sintética inicial aprobó en CI 53262597169, sin nueva CFD de tesis. No se ha probado aún contra los campos reales de WSL.

## Respuesta térmica de unión virtual (candidato)
`thermal_curve_sensor.py` compara curvas de coordenadas físicas homologadas y ventana idéntica; usa integral exacta del cuadrado de la diferencia de las reconstrucciones lineales, rechaza huecos y extrapolación. Modelo de sensor de primer orden con tau explícito, integración exacta para rampas sobre reloj nativo, condición inicial T de metal. No modela conducción de vástago ni determina tau real. CSV y perfiles XY por familia tau; importación efectiva FoamLens pendiente.
