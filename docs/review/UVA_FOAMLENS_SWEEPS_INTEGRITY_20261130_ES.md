# Uva + Granada — integridad de exportación FoamLens C14 Caso A
Fecha: 2026-11-30. Base main d2ee5dae83e928f7d669209381c96853d5526f8f. Caso A etapa 9/10, 8/10 hitos técnicos (80%); no puertas científicas nuevas.

## Hallazgos y cambios
- El exportador podía aceptar un manifiesto existente con inventarios SHA vacíos, cobertura global de tiempos sin cobertura por familia, y componentes de ruta tomados directamente de CSV.
- Se exige inventario completo y exacto (2932 productos de perfil/serie, 6 entradas fuente, más manifest.json), identidad de caso y salida, hashes y archivos regulares sin enlaces; se rechazan encabezados CSV duplicados, filas truncadas y componentes de nombre inseguros.
- Se comprueban 101 tiempos por cada una de las 12 combinaciones altura/ángulo, 5 líneas verticales, 3 grupos radiales y 3 series seccionales, coordenadas finitas y ordenadas, y una fila por tiempo en series seccionales.
- Cabecera explícita de variables como primera línea, metadatos en comentario posterior; se conservan NaN para valores faltantes y las coordenadas de origen. No remuestreo ni interpolación.
- Ocho regresiones sintéticas y workflow específico publicados. Ejecución CI y lectura efectiva en FoamLens pendientes.

Commits: 3a653d2c5e8f40a4dc73d719f900af35fe7715c6, fd181a4f31a2263b3304777326767a7f7b5089b9, 1ccbe572cad3944469b44712be7f3867cb3d0f3c.

## Alcance y siguientes pasos
No se ejecutó exportación real, CFD ni muestreo. La cobertura de archivos no demuestra exactitud física ni importación por la aplicación. La publicación en un caso de visualización existente sigue siendo una operación explícita local, no se modificaron resultados. No se garantiza defensa frente a mutación hostil concurrente. Se inspeccionó el tramo de auditoría de compact_campaign_200s.py: topFlow y volúmenes se cuentan por existencia; validación de contenido y procedencia temporal de campañas 200 s queda pendiente en el siguiente bloque. No se cambia el contrato de la campaña sin evidencia.
