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
