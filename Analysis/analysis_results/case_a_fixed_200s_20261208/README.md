# Evidencia derivada Caso A, 8-dic-2026

Tres JSON recuperados del stdout del job 147941233225, [run 48197567369](https://github.com/michels-lab/MasterProject/actions/runs/48197567369), fuente 8685f6597eefeba9a4ba8b87ee4f29e286801ce6, artefacto 16234517435. Los objetos se parsearon y serializaron como JSON; no se declara identidad byte a byte con el ZIP. Los tres se verificaron por campos de control antes de guardar. Datos de entrada: blobs y commits fijados dentro de cada resultado. No se descargaron archivos binarios de la corrida de 200 s, no se ejecutó CFD ni se alteraron campos originales. Reporte: [análisis científico](../../../docs/granada/C3D04_A_FIXED_200S_PREVIEW_20261208_ES.md).

- CASE_A_FIXED_200S_PREVIEW.json: balance parcial y sensibilidad de muestreo, fase, sonda, estabilidad.
- CASE_A_FIXED_200S_OVERLAP.json: comparación exacta de 17 familias de 10 s y 200 s.
- CASE_A_COURANT_ALIGNMENT.json: etiquetas derivadas foamLog frente a CoCell guardado, solo 10 s.
