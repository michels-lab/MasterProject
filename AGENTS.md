## 02-01-2027 — Mandato permanente: recomendaciones de FoamLens derivadas de la tesis

Mantener el [registro vivo de recomendaciones](docs/FOAMLENS_RECOMENDACIONES_TESIS_ES.md) sincronizado con el otro repositorio (MasterProject / FoamLens) al identificar oportunidades científicas durante cualquier investigación o Granada. Registrar con ID, evidencia, alcance, criterio de aceptación y estado. **Todas son propuestas sin autorización de implementación hasta instrucción expresa de Michel que identifique su alcance.** Esta regla prevalece para estas recomendaciones sobre cualquier permiso genérico de Granada, backlog o release. No implementar, abrir PR funcional ni publicar por el hecho de registrarlas. Continuar el trabajo científico ya autorizado sin introducir funcionalidad FoamLens por inferencia. Mantener independencia de producto y procedencia científica. La autorización de registrar no autoriza cambios de software.

## 02-01-2027 — F1 aprobado
F1 desarrolla propiedades variables y continuidad independientemente de A1/B1/C1/D1. Usar su rama y raíz del registro CASE_NAMING; no abrir E1 ni modificar contracción por F1. B14 histórico se conserva. No autoriza CFD ni doble flotación o calor latente.

## 02-01-2027 — Decisión del investigador: C1 y D1 independientes, integración futura E1

Aplicar el [contrato C–D/E1](docs/CASE_CD_INTEGRATION_CONTRACT_ES.md) y su [registro de decisión](docs/CASE_CD_INTEGRATION_STATUS.json) en todo desarrollo de contracción y recalescencia. Mantener ramas/worktrees C1 y D1 independientes; diseñar interfaz de fases másicas, carbono, tasas y energía común; en futuro modo acoplado D1 es autoridad de fase y C1 de volumen/masa/presión, sin duplicar fuente latente ni cambio de volumen. E1 es reserva conceptual, sin rama ni ejecución aprobadas. No fusionar, cambiar física ni cerrar hitos por esta decisión.

## 09-12-2026 — Requisito permanente del investigador: un solo bloque de comandos

Cuando se entreguen instrucciones para ejecutar en terminal (PowerShell, Bash/Ubuntu/WSL u otra), agrupar en **un único bloque copiable por intervención** todos los comandos compatibles de la misma fase, terminal y equipo. Identificar claramente la terminal, equipo, permisos y directorio requeridos. Evitar micropruebas separadas, comandos repetidos, prompts y salidas mezclados con comandos. Usar encabezados de diagnóstico dentro del bloque, comprobaciones previas, dependencias ordenadas y parada ante fallos críticos. No mezclar sintaxis de terminales distintas; si una operación requiere otra terminal, confirmación, revisión de resultados o una barrera de seguridad, detenerse en esa frontera y entregar el siguiente bloque solo cuando corresponda. No convertir diagnósticos de solo lectura en reparaciones automáticas ni agrupar acciones destructivas sin autorización. Esta preferencia se aplica a todas las conversaciones de MasterProject y no cambia las reglas científicas ni de seguridad.

## 08-12-2026 — Nomenclatura obligatoria de casos nuevos A/B/C/D

Toda nueva configuración y versión sigue [el contrato](Sources/postprimeravance/NOMENCLATURA_CASOS_ES.md) y [registro](Sources/postprimeravance/CASE_NAMING.json). Mantener worktrees, histórico y evidencia sin cambios; no crear nuevas ejecuciones fuera de la raíz de su caso y versión. El nombre no prueba validación ni autoriza CFD.

## 08-12-2026 — Mandato permanente del investigador: curvas de enfriamiento y derivadas

Desde este corte, todo estudio térmico o de solidificación de MasterProject (2D, A/BlockMesh, B/Gmsh, C/contracción y D/recalescencia, cuando corresponda) debe incluir análisis explícito de T(t) y dT/dt; añadir d²T/dt² cuando la resolución y el ruido permitan interpretarla. El requisito aplica a datos simulados y experimentales existentes y futuros, no autoriza CFD nuevo ni modifica modelos aprobados. Si no hay serie térmica apta, documentar el bloqueo, nunca fabricar una curva. Consultar [protocolo científico](docs/COOLING_CURVE_ANALYSIS_PROTOCOL_ES.md) antes de interpretar eventos, comparar variantes o cerrar una entrega térmica. Conservar datos crudos, tiempo nativo, método de derivación y sensibilidad al filtrado; no equiparar automáticamente un pico numérico, liquidus prescrito, TAS experimental, meseta y recalescencia.

## 01-12-2026 — PostPrimerAvance y orden histórico

La clasificación vigente es A BlockMesh, B Gmsh, C contracción, D recalentamiento; consultar Sources/postprimeravance/README.md y Sources/postprimeravance/historico/README.md. Para desarrollo nuevo usar las cuatro ramas y worktrees oficiales; las rutas WSL previas descritas abajo pasan a ser históricas y protegidas. No mover ni eliminar worktrees existentes, entradas de solver, resultados o enlaces hasta inventariar dependencias y comprobar inactividad. Usar destinos independientes en runs-postprimeravance/A–D para ejecuciones nuevas. No crear carpetas de ejecución dispersas ni ramas por cambios menores. No alterar la física durante la limpieza. La nueva clasificación no cambia los hitos científicos históricos.

## 27-11-2026 — Auditoría incremental por archivo y versión

Para mantenimiento integral, consultar primero [registro incremental](docs/review/README.md) y su ledger JSONL. Comparar cada ruta y blob SHA en un commit explícito; no repetir una revisión completa vigente del mismo alcance. Inventario, lectura parcial, comprobación de metadatos y validación científica son niveles distintos. Reabrir si cambia el blob o una dependencia relevante; conservar evidencia histórica y resultados nativos. No marcar archivos pendientes como revisados ni ejecutar CFD para una auditoría documental.

## Historical provenance maintenance — 2026-11-27

Use docs/DOCUMENTATION_INDEX.md and docs/HISTORIAL.md as historical entrypoints. Treat each JSON status as authoritative only for its declared scope and date; older snapshots are not automatically current A/B/C/D status. Use docs/MAESTRIA_STATUS.json and frozen history indices under docs/history/ and docs/HISTORICAL_INVENTORY_20261127.json for their documented provenance scopes. Preserve historical source files and branch tips; update current state and run registry with verified manifests in every delivery. Historical index is a dated snapshot, not a reason to rewrite immutable branch history. Never infer experimental validation from manifest or commit count.

## Mandatory history synchronization — 2026-11-27

For every research delivery, update the owning dated log (preserve previous history), owning JSON status and relevant integrated history in the same documentation operation. Update docs/MAESTRIA_STATUS.json only when the delivery falls within its declared scope. Append chronological project-wide entries to [docs/HISTORIAL.md](docs/HISTORIAL.md), never to README.md. README.md is a curated entrypoint: update it only when the A/B/C/D summary, verified status, key navigation or project purpose changes. Include date, actual evidence, configuration, failures/recovery, provenance, scope and next milestone. Distinguish lab fixed, laptop serial/MPI, pilot/full, solver completion, audit, publication and physical validation. Require a complete manifest before claiming publication. No global thesis percentage. Preserve native results, do not publish personal transcripts or credentials. Mark unobserved runs pending. Maintain Spanish/English owning records where present. Verify links and JSON after changes.

## 24-11-2026 — Regla transversal de postprocesamiento para toda la tesis: FoamLens primero

Por instrucción expresa del investigador, todos los casos 2D, 3D-A, 3D-B, contracción y futuros casos de tesis deben conservar sus datos de análisis dentro del caso OpenFOAM, con estructura importable por FoamLens. OpenFOAM genera datos; FoamLens es el entorno principal de análisis científico; ParaView es complementario; CSV y metadatos preservan trazabilidad; HTML independiente es opcional, nunca sustituto de los datos persistentes. Guardar perfiles espaciales `.xy` con encabezados explícitos de coordenada y variables, agrupados en `postProcessing/<region>/<familia>/<tiempo>/`; conservar probes y reducciones temporales con sus unidades, coordenadas, operación y procedencia, distinguiendo puntos de promedios. Para comparaciones homologar coordenadas físicas y tiempos, conservar resolución nativa, no extrapolar ni rellenar zonas fuera del dominio, distinguir perfiles lineales, estadísticas radiales, promedios seccionales y volumétricos. Cuando se añadan análisis, publicar formatos compatibles con el lector real de FoamLens sin repetir CFD ni muestreo ya disponible, preservar los campos originales y verificar la importación antes de afirmar compatibilidad efectiva. No exigir pruebas unitarias manuales al investigador. Referencia de implementación: `Sources/cases_3d/C3D_04_rounded_multiblock_pilot/c14_physics/publish_c14_a_foamlens_sweeps.py` (importación real pendiente al establecer esta regla).

## MANDATORY — Concurrent WSL CFD source isolation (2026-11-23)

The investigator runs three independent OpenFOAM projects simultaneously: **C3D04 Case A**, **C3D05 Case B**, and **FS contraction**. No agent may issue or silently execute a generic git pull/checkout/merge/reset/clean on ~/OpenFOAM/MasterProject or on a worktree that could be supplying a live solver. **Always use project-specific development worktrees**, and preserve immutable OUT-OF-TREE native solver inputs/results. A git pull on main updates tracked source and tracked postProcessing for ALL cases, not just the named case.

Approved WSL development layout: A=~/OpenFOAM/C3D04_A_WORKTREE (work/c3d04-a-isolated); B=~/OpenFOAM/C3D05_B_WORKTREE (work/c3d05-b-isolated); contraction=~/OpenFOAM/FS_C02_WORKTREE (existing research/fs-c02-metal-air-vof-20261117). The existing FS worktree and FS_C01/05/06/07_RUNS must NEVER be reset, moved, pruned, recreated or merged into A/B. **FS_C02_WORKTREE may legitimately be detached HEAD via git switch --detach FETCH_HEAD**; accept it read-only if ancestry to origin/research/fs-c02-metal-air-vof-20261117 and the committed FS-C06 source marker verify. NEVER reattach or switch it just to satisfy the installer. Source isolation does not authorize re-running CFD or changing C14/material/mesh physics.

The single approved fail-closed one-shot installer is tools/isolate_active_openfoam_cases.py. **It creates only missing A/B worktrees with --no-track and verifies the existing contraction worktree; --plan is strictly read-only.** Safest initial execution is via git fetch plus git show origin/main:... | python3 - (see docs/WSL_CONCURRENT_CASE_WORKTREES_20261123_ES.md) without pulling the live checkout. If the historical FS checkout is missing/mismatched, STOP; never fabricate its state. CI tests cannot attest the actual laptop or an active CFD process. Every future CFD command must specify its case-specific worktree AND an independent native-run destination; never update a branch during a solver that reads it. If status unknown, use fetch+diff (non-checkout) and not pull.

---

## Mandatory project contract — PROJECT_PROGRESS_CONTRACT_20261119

For ALL MasterProject 2D/3D cases, consult `docs/POLITICA_ENTREGA_INTEGRAL_Y_ESTADO_ES.md` and `docs/PROJECT_STAGE_STATUS.json` before any work and report case, stage, progress N/Y with properly bounded %, evidence/blocker and next full integrated milestone in EVERY update. No iterative one-off WSL tests or fake validation; integrate root-cause fixes, internal tests and synchronized ES/EN logs. Preserve accepted mesh/STEP. Only user's laptop runs OpenFOAM. This overrides any older piecemeal flow.

## MANDATORY project reporting and integrated delivery rule (2026-11-19)

**Direct instruction from the project owner, persistent across conversations and agents.** Never omit project **stage and progress** when responding about MasterProject. Always inspect the owning case status first and explicitly say "**Etapa N/Total · Avance D/Total = P% de hitos**", what was concretely done, blockers, and the next integrated milestone. Explain the metric; it is NOT a percent of physical validation or time remaining. For **Caso A C3D-04**, the canonical machine-readable register is [`docs/C3D04_CASE_A_STATUS.json`](docs/C3D04_CASE_A_STATUS.json), and its mandatory scoped instructions live in [`Sources/cases_3d/C3D_04_rounded_multiblock_pilot/AGENTS.md`](Sources/cases_3d/C3D_04_rounded_multiblock_pilot/AGENTS.md). Other cases must use their own truthful register; NEVER borrow Caso A's percentage.

**Do NOT impose serial one-issue/one-new-script/one-WSL-command feedback loops** or rerun completed geometry investigations. Deliver full engineering milestones with integrated internal QA, one optional end-to-end execution only when needed, and a self-diagnostic, preserving all native scientific evidence. A test or code commit is NOT the same as an OpenFOAM run or a validated model. This requirement supersedes older text suggesting a single terminal command *per small check*: the intended unit is a **meaningful integrated phase**, not a micro-test.

This is a release/reporting contract: omitting the stage/progress or reverting to piecemeal testing is a project delivery defect, requiring correction of the process rather than apology alone.

## Mandatory agent prevention — root-cause and evidence (2026-10-21)

Owner instruction: do not merely correct a recurring mistake; improve the agent/process rule and add a regression/verification that catches the same failure again. Applicable to ALL assistance, maintenance, QA, audits and task-automation roles; an agent instruction is not evidence that a separate AI agent has executed. For shared software-source governance see https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md. This repository remains its OWN source of truth; do not move sensitive or product-specific contents across repo boundaries.

1. Before acting, inspect the latest repository HEAD, source notes, pending branches/claims and current evidence. Never infer completion from old summaries, a different repo's status or a green workflow on another SHA.
2. Root cause: reproduce or precisely identify the recurring mistake, its owning file/process, and the previous control that missed it. Correct that cause; add a negative regression/static check when meaningful. Documentation alone does not resolve operational or functional problems.
3. Truth and provenance: give dates and actual citations/source paths; separate observed facts, estimates, suggestions, decisions, real outcomes and unknowns. Do not invent tests, actions, user approvals or background jobs. Reconcile README, owning project log/bitácora and any shared index after change.
4. Scientific safeguards: never fabricate OpenFOAM cases, convergence, real temperatures, physical measurements, solver output or experimental validation; numerical reproducibility and actual local runs are separate from static checks.
5. Respect repository purpose and access controls. No paid services/subscription, new connectors, deployments, provider/account modifications, hidden data uploads or relationship/content actions unless explicitly approved. Missing permission or validation is BLOCKED/PENDING, not PASS.
6. For multi-repo operations, report the whole result in ONE consolidated user-facing summary including actual modifications, evidence, blockers and next corrective owner; do not force the user to open every repository just to know what happened.

This is a preventive process contract. Existing project-specific agent rules below remain in force.

# Local agent entrypoint

Read README.md for the current project map, then the owning project log and relevant case status. Use docs/HISTORIAL.md only when chronological context is needed; do not append routine progress entries to README.md. Keep this repository's scientific/personal scope separate. Agent behavior must be evidenced; no hidden execution or guessed results.
