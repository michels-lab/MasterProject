# Uva + Granada — auditoría de contenido de campaña compacta 200 s
Fecha: 2026-11-30. Base main 9f2904d7e02d7ff518ee22019ff98f714bf9d90d. A etapa 9/10, 8/10=80%; B etapa 3/7, 2/7=29% de hitos técnicos; sin cambio de puertas científicas.

## Correcciones
- topFlow: se verifica cabecera nativa de siete columnas, contrastada con C14 2D archivado postProcessing/metal/topFlow/0.1/patch(metalTop).xy; filas numéricas finitas, coordenadas únicas, no vacío y conjunto estable entre los 2000 tiempos positivos. No se presupone orden de caras, identidad con polyMesh ni cierre de flujo.
- Campos volumétricos: lectura acotada de 64 KiB por archivo; comprueba FoamFile, formato ASCII, clase escalar/vectorial, nombre de objeto y presencia de declaraciones dimensions e internalField. Se conserva la cobertura de 201 tiempos incluyendo t0, sin inventar campos faltantes. No se leen todas las celdas ni se verifica el valor de cada dimensión.
- Reducciones escalares: ancho de dos columnas (tiempo y valor), además de cadencia y finitud. Se aplica comprobación de rutas a probes, tablas y nuevos controles; errores quedan explícitos en el informe.
- Cinco regresiones sintéticas incorporadas a la suite existente (15 métodos totales). Workflow existente compact-campaign-200s-static.yml cubre los archivos modificados. CI pendiente de verificación.

Commits: 4bc452a2e492719a651a3ed0a5703abb84cd03a7, b58d5ac60f2ac843aeb2a4230299d65f9a7f80aa, 2d5ae0bcab2d437bf0f0a0c833a9d8bcb14b7fba.

## Límites y siguiente hito
Se reforzó la auditoría del ejecutor compacto, no se reauditaron resultados históricos, no se ejecutó CFD, no se modificaron mallas ni física. La cabecera no demuestra integridad del arreglo volumétrico, correspondencia celda a celda ni validez científica. El formato y coordenadas estables de topFlow deben contrastarse con salidas reales de todas las geometrías antes de afirmar compatibilidad. Próximo bloque: verificar integración con ejecutores adaptativos/MPI y manifiestos publicados, contrastar cobertura de tiempos fijos/adaptativos sin interpolar; diseñar auditoría de contenido volumétrico independiente y de coste acotado.
