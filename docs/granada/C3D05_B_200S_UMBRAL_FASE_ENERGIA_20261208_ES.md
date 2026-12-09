# Caso B — sensibilidad de umbral, fase local y balance parcial por ventanas (08-12-2026)

Etapa 3/7 · 2/7=29% técnico, sin cambio. Base main a5fa919769073a3c231c825673e8eaed692043d0, rama oficial B 3c66e644, 57 commits detrás, sin commits exclusivos. No actualizar worktrees ni fusionar automáticamente. Se analizaron 24 series Git de las tres campañas C14-3DB de 200 s (48,024 filas de serie, 2,001 por archivo); no son muestras independientes ni archivos volumétricos completos. Fuentes inmutables y blobs en `analysis_tools/case_b_200s_preview.mjs`. Los hashes de malla declarados (12) y source_sha256 coinciden entre los tres reportes; diferencias en input_sha256 limitadas a controlDict, functions, researchDiagnostics, lineProfiles, additional3DProfiles, compactNearTop y decomposeParDict. No certifica bytes de malla ni control temporal homogéneo. Sonda en (0.0259,-0.02,0.0259) m. Los adaptativos registran dt efectivo máximo ~0.02 s, fijo 0.001 s; maxCo observado cap .257422, uncap .268245 (no inferir fallo por encima de .25). No comparar wall time entre máquinas.

## Cruce, fase, comparación

| observable (s) | fijo | cap | uncap |
|---|---:|---:|---:|
| T<1424 K | 65.1 | 59.2 | 59.2 |
| T<1423 K | 107.8 | 81 | 81 |
| T<1422.99 K | 109.3 | 86.8 | 86.8 |
| T<1422.9 K | 110.8 | 96.5 | 96.5 |
| T<1422 K | 113.9 | 107.1 | 107.1 |
| T<1420 K | 114.5 | 111.8 | 111.8 |
| T<1400 K | 120.7 | 120.7 | 120.7 |
| alpha local<0.5 | 113.1 | 112.7 | 112.7 |
| alpha local=0 registrado | 114.5 | 116.9 | 116.9 |
| alpha medio<0.5 | 41.9 | 42.3 | 42.3 |
| alpha medio=0 registrado | 129.4 | 130 | 130 |

Primer cruce = cruce sostenido en los umbrales estudiados, con resolución publicada 0.1 s. Igualdad a 1423 K: fijo 136 muestras (94.2–107.7 s); adaptativos 63 (74.7–80.9 s). Al primer T<1423 K, alpha local fijo .79829, cap/uncap .799716; alpha media .04531794/.1841351/.184135. Por tanto el cruce NO equivale a fin local ni global de solidificación. RMSE fase local cap/uncap vs fijo .03681170/.03681226; RMSE fase media .00237287/.00237291; T RMSE .774674/.774603 K. La media oculta discrepancias locales. No atribuir causa exclusivamente a dt ni redondeo; no identificar recalescencia ni TAS experimental.

## Energía de metal (cribado, J)

R=DeltaH_sensible+trap(P_frontera)-trap(P_latente), signo saliente positivo. Solo reducciones publicadas; no balance discreto, sin almacenamiento/molde exterior ni términos faltantes. Q de interfaz metal_mold no equivale a pérdida externa del conjunto.

| intervalo s | R fijo | R cap | R uncap |
|---|---:|---:|---:|
|0–1|-176.917|-174.939|-177.082|
|1–10|1.636|-30.554|-31.577|
|10–40|-1.487|-36.877|-36.872|
|40–80|-0.144|-0.777|-0.791|
|80–120|-5.339|-2.887|-2.891|
|120–160|0.129|-0.531|-0.531|
|160–200|0.045|0.599|0.600|
|0–200|-182.077|-245.966|-249.144|

Primer segundo: 97.2% de la magnitud del R total fijo, ~71% de adaptativos. No interpretar como causalidad. Reducciones frontera y tapa+interfaz difieren como máximo .0009 W por muestra (consistencia de reportes). Al submuestrear la misma serie sin interpolar, R cambia:

| cadencia s | fijo | cap | uncap |
|---|---:|---:|---:|
|.1|-182.077|-245.966|-249.144|
|.2|-343.528|-439.143|-443.393|
|.5|-851.419|-900.663|-905.480|
|1|-1636.150|-1722.697|-1722.747|

La dependencia de cuadratura es observable; no es una prueba de convergencia del solver. Priorizar potencias a cada paso inicial y energía de molde; si ausentes, registrar explícitamente y no reconstruir.

## Implementación y QA

Nuevo CLI de solo lectura, Node estándar, salida nueva exclusiva fuera de preview, SHA de blob Git de ocho archivos por modo, validación estricta de cabeceras, coordenadas, selección, malla regional declarada, finitud, cobertura y fase. `node analysis_tools/case_b_200s_preview.mjs --self-test`. 15 comprobaciones directas del núcleo JS (fixture sintético) ejecutadas PASS; núcleo ejecutado también contra ocho blobs fijos reales con aserciones de R y cruce. Cálculos de ambos adaptativos ejecutados previamente con el algoritmo equivalente en V8 sobre sus blobs; CLI Node en WSL, filesystem/crypto y CI exacta aún NO ejecutados. `node analysis_tools/case_b_200s_preview.mjs fixed /ruta/analysis_preview /ruta/nueva.json` (o cap/uncap con su publicación correspondiente). No instalar dependencias ni correr CFD. No afirmar compatibilidad FoamLens sin importación real. Las vistas previas remotas contienen metal, no evidencia suficiente para cierre metal+molde.

## Decisión y reentrada

Escéptico: diferencia de cruce dependiente de umbral no es evidencia de convergencia. Usuario: usar resultados existentes y una sola intervención de extracción local, no repetir CFD. Arquitectura: distinguir sonda, promedio, potencia y almacenamiento; conservar SHA y timestamps. Son tres perspectivas de un asistente, no agentes independientes. Mantener G3–G7 abiertos. Siguiente: en PC laboratorio, seleccionar los tres runs independientes, inventariar y verificar hashes de logs, diccionarios y postProcessing del molde y la fase; comprobar cadencia real y términos de energía nativos, comparar curva experimental auténtica si disponible. Sin nueva CFD salvo autorización y diseño controlado. MASTER_SYNC_BLOCKED: MasterProject no figura en registro central .michelslab/apps.json ni projects del progreso; no crear un porcentaje global de tesis ni registrar un proyecto no declarado en el esquema de apps. Reentrada: acordar/adoptar un registro científico central separado por línea con evidencia del commit y gates, sin duplicar datos de investigación.

### QA de cierre del mismo turno

El núcleo exacto recuperado del blob `2c2974339065f094bda6a7a5503ca96a4e467f95` ejecutó las tres campañas reales (24 blobs), con JSON separados fixed/cap/uncap en `analysis_results/evidence_catalog_20261127/`; las dos adaptativas se persistieron en `859bddf62f37ded340c837368d20957f1222ac51`. El núcleo de cálculo no cambió. Se corrigió la interpretación de nombres POSIX con barra invertida mediante basename/sep de Node. Fuente final probada localmente por hash de blob `7aef6a391ba78c827ed929c434c5a6180de5d20d`; prueba `9d4845cbb087790934dca992d68a8f596290d8c7`. Node v22.16.0 `--check` PASS; `python test_case_b_200s_preview.py -v` 8/8 PASS, incluye self-test exacto de 15 comprobaciones, rechazo de pins reales con datos sintéticos, mutación, symlink externo, salida dentro del preview, modo inválido, ruta POSIX y no sobrescritura. Los casos positivos usan copia temporal con pins sintéticos explícitos; no hay ejecución CLI con datos reales en WSL ni CI. No hubo acceso directo al laboratorio ni a archivos binarios. Los resultados científicos siguen siendo cribados de datos publicados. No se promueve a main ni se abre PR de integración en esta campaña; mantener B oficial y worktrees intocados. MASTER_SYNC_BLOCKED: central sin registro de MasterProject, último HEAD observado `583e5c9a71902de2a4b57a708b2918369a0d8929` (cambió durante el turno); reentrada con registro científico adoptado y SHA de entrega.

### Conciliación final de gobierno

El bloqueo inicial se resolvió durante esta operación: el Main Repo incorporó `research_case_progress` para Caso A, lo que permite agregar Caso B sin alterar `projects` ni `.michelslab/apps.json`. Actualización central verificada en `main`: [`b0423b535ef7301ee4fa3f80d761787ed98cde52`](https://github.com/michels-lab/Michel-Software-Standards/commit/b0423b535ef7301ee4fa3f80d761787ed98cde52), registro `MasterProject/case-B` con fuente científica candidata `158ac75efa890615f02c55468c7efc0dd6e6dadb`, etapa 3/7 y 2/7=29%. Los estados anteriores `MASTER_SYNC_BLOCKED` describen el corte previo, no el final. No se integró la candidata ni se ejecutó CFD.
