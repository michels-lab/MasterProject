# Caso A — Granada de diagnóstico MPI, 08-12-2026

Etapa 09/10, 8/10=80% operativo, sin cambio. Base A 3c66e6440298fc0d97a6b1978f46a616da6761e8; main consultado a5fa919769073a3c231c825673e8eaed692043d0. Main Repo: cb3d72262255c7fb8665bb34a83ff080504a9798, ACTION_QUEUE tarea rank interleaving no reclamada. Se recupera la regresión negativa e0d1409aef1e658a3dfa347d53d7cec2ad883dba de la rama anterior sin moverla. No nuevas ramas ni CFD. La herramienta existente mezclaba contexto de ranks o ignoraba Time prefijado; nueva lectura conserva contexto explícito por rank, líneas de origen, SHA de bytes analizados, y deja nulo el contexto no atribuible. Contexto último observado no equivale a iterado exacto. Pruebas sintéticas incorporadas, resultado CI pendiente al preparar el commit.

## Evidencia existente y siguiente puerta
- Diagnóstico 27-11: 51 pasos completos, fallo en paso 52 a 0.68 s, dt .02 s, Co previo .188631; T0 negativa en iterado fatal, no temperatura medida.
- Control fijo MPI8 .001 s llegó a .7 s; no repetirlo. La comparación favorece sensibilidad temporal, pero no descarta interacción de malla no ortogonal, fuente de fase, energía o PIMPLE.
- Ejecutar lector offline sobre logs preservados cuando estén accesibles: `python3 tools/case_a_failure_evidence.py /ruta/al/log.foamMultiRun`. No redirigir sobre archivo fuente. El log debe estar cerrado y no activo. No ejecuta solver.
- Comparar por coordenada y tiempo exactos, no índice de celda MPI ni interpolación. Anotar diferencias de definición de extremos, región, paso y soporte. No aprobar cambio de cap solo en A: la sensibilidad de producción exige política homogénea aprobada por investigador.
- Conservación discreta, independencia de malla/tiempo y QuickCup siguen abiertas. No cambiar malla, propiedades, solver ni corridas. La PC lab y WSL no son accesibles desde este turno. No se declara causa raíz física ni importación FoamLens.

English: rank-aware read-only log evidence and regression recovery; no native CFD, physics change, or milestone promotion. Native log reanalysis and CI remain pending at source commit.

## Verificación y contraste cuantitativo
El primer commit b3677e3cb8f4e2eca83799b66b3bcd94009ee15c obtuvo SUCCESS en Adaptive campaign static checks, run 48195016938, job 147932415913, incluidas 10 regresiones de Case A y suites previas. No equivale a CFD.
Se añadió el analizador reproducible de observaciones documentadas (no campos nativos): `python3 tools/case_a_observed_comparison.py docs/MAESTRIA_STATUS.json`. Ocho pruebas añadidas; CI del nuevo commit pendiente.
Fuente de cálculo: status blob 49da1a6b757caa4880156c6b1ec884b4e982305a. T de sonda0 (0.03982,-0.0398994,0.01198) m: en .5 s, fija 1466.40 K vs adaptativa 1344.92 K (-121.48 K); en .6 s, 1463.55 vs 1720.55 K (+257 K). .62/.64/.66 sin pares fijos. Cambio adaptativo .62→.64 = -1518.311 K; secante -75915.55 K/s (no tasa física instantánea). dt fallo 20 veces .001 s fijo. Co anterior .188631 inferior .25; no prueba causa exclusiva. La serie fija local y el control MPI8 son fuentes distintas; no comparar extrema global con sonda. No inferir un criterio de aceptación por el valor de la secante.

## Reparación del CI histórico (sin cambiar los hitos)
Run 48195016854/job 147932415334: sintaxis y regresiones de análisis real existente PASS, gate de estado FAIL en la aserción obsoleta stage07/6 de 10. El estado autorizado ya se encuentra en stage09/8 de 10 desde 24-11; se mantiene exactamente el JSON científico. El nuevo gate conserva comprobación de la corrida original 10 s, parámetros y controlDict originales, evidencia de cada hito terminado, prefijo ordenado, coherencia del contador/etapa y bloqueo de promociones físicas prematuras. Siete regresiones (incluye 6/10 histórico y 8/10 vigente) pendientes de CI exacta. No se acepta CFD nuevo ni se elimina ninguna condición física.

## Cierre observado
SHA de fuente 41a01d4317cbf09c79bdd1c9bcea229f8823d27c. Segundo CI (48195318130, job 147933453420) PASS: 10 regresiones MPI + 8 del comparador, ejecución real del comparador sobre el estado versionado y suites previas. Reparación del gate histórico (48195500344, job 147934084363) PASS con 7 regresiones. CI de fidelidad, paridad y estado PASS; ensayo desechable real Foundation14 (48195499988, job 147934081926) PASS, dos pasos C14 en malla 3D sintética, recuperación offline y cellZone negativa/positiva: NO nueva simulación de tesis en V4/T02. Resultados exactos:
- C3D04 A Original C14 3D Postprocessing Volume Parity: completed/success; https://github.com/michels-lab/MasterProject/actions/runs/48195501610
- C3D04-A C14 real 10s WSL evidence + read-only postprocessing gates: completed/success; https://github.com/michels-lab/MasterProject/actions/runs/48195500344
- Case A C3D-04 integrated stage contract (static only): completed/success; https://github.com/michels-lab/MasterProject/actions/runs/48195500117
- Case A C3D-04 - exact C14 fluid-solid scientific source fidelity (NO CFD): completed/success; https://github.com/michels-lab/MasterProject/actions/runs/48195500037
- Case A C3D-04 - original C14 fluid + mold + phase-change native F14: completed/success; https://github.com/michels-lab/MasterProject/actions/runs/48195499988
Sin tocar diccionarios, malla, solver de tesis o resultados nativos; 8/10 hitos (80%) sin cambio. Main Repo sincronizado primer registro 948ad9be9f1c19bf840af6bcc1a0e141eb9f2ece. Reentrada: logs preservados de A (no accesibles aquí) y comparativa offline; no repetir corridas. Este recibo documental no cambia los blobs de código probados.
