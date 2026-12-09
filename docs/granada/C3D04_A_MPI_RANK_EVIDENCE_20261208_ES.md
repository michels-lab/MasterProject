# Caso A — Granada de diagnóstico MPI, 08-12-2026

Etapa 09/10, 8/10=80% operativo, sin cambio. Base A 3c66e6440298fc0d97a6b1978f46a616da6761e8; main consultado a5fa919769073a3c231c825673e8eaed692043d0. Main Repo: cb3d72262255c7fb8665bb34a83ff080504a9798, ACTION_QUEUE tarea rank interleaving no reclamada. Se recupera la regresión negativa e0d1409aef1e658a3dfa347d53d7cec2ad883dba de la rama anterior sin moverla. No nuevas ramas ni CFD. La herramienta existente mezclaba contexto de ranks o ignoraba Time prefijado; nueva lectura conserva contexto explícito por rank, líneas de origen, SHA de bytes analizados, y deja nulo el contexto no atribuible. Contexto último observado no equivale a iterado exacto. Pruebas sintéticas incorporadas, resultado CI pendiente al preparar el commit.

## Evidencia existente y siguiente puerta
- Diagnóstico 27-11: 51 pasos completos, fallo en paso 52 a 0.68 s, dt .02 s, Co previo .188631; T0 negativa en iterado fatal, no temperatura medida.
- Control fijo MPI8 .001 s llegó a .7 s; no repetirlo. La comparación favorece sensibilidad temporal, pero no descarta interacción de malla no ortogonal, fuente de fase, energía o PIMPLE.
- Ejecutar lector offline sobre logs preservados cuando estén accesibles: `python3 tools/case_a_failure_evidence.py /ruta/al/log.foamMultiRun`. No redirigir sobre archivo fuente. El log debe estar cerrado y no activo. No ejecuta solver.
- Comparar por coordenada y tiempo exactos, no índice de celda MPI ni interpolación. Anotar diferencias de definición de extremos, región, paso y soporte. No aprobar cambio de cap solo en A: la sensibilidad de producción exige política homogénea aprobada por investigador.
- Conservación discreta, independencia de malla/tiempo y QuickCup siguen abiertas. No cambiar malla, propiedades, solver ni corridas. La PC lab y WSL no son accesibles desde este turno. No se declara causa raíz física ni importación FoamLens.

English: rank-aware read-only log evidence and regression recovery; no native CFD, physics change, or milestone promotion. Native log reanalysis and CI remain pending at source commit.
