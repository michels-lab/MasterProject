# MasterProject / OpenFOAM — Coordinación: WSL, worktrees, máquinas y evidencia

**Source 04/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

## Aislamiento

Usar `Sources/postprimeravance/README.md` como tabla oficial A–D. `bash Sources/postprimeravance/setup-worktrees.sh` es instalador documentado; verificar script y permisos primero, solo crea faltantes/observa divergencias, no actualiza activos. `python3 Sources/postprimeravance/inventario-local.py --root ...` preliminar, no certificar tamaños/actividad/dependencias. Los ejemplos antiguos de `~/OpenFOAM/C3D04_A_WORKTREE`, `C3D05_B_WORKTREE`, `FS_C02_WORKTREE` quedan históricos protegidos. Detach HEAD legítimo puede ser evidencia; no reattach para satisfacer script. `tools/isolate_active_openfoam_cases.py --plan` histórico read-only, no usar para reemplazar layout nuevo sin revisar. Runs nuevos independientes `runs-postprimeravance/A–D/` bajo el directorio de trabajo acordado; salidas nativas no en checkout. No matar procesos ajenos ni sobrescribir resultados; verificar proceso, locks, disco y MPI antes de iniciar. Etiquetar máquina y fuente sin publicar rutas privadas.

## Roles

| Rol | Responsabilidad | Restricción |
|---|---|---|
| Investigador | decisión física, autorización campaña, experimento | no inferir aprobación de resultados de CI |
| CFD | modelo, mesh/BC/solver, reproducción aislada | no modificar caso histórico aceptado |
| Postproceso | análisis de datos existentes, import FoamLens y provenance | no reejecutar ni alterar campo crudo |
| QA/escéptico | unidades, invariantes, pruebas negativas, conservación y contraejemplos | separar estático, nativo y experimental |
| Steward | inventario SHA, manifiestos y evidencia de publicación | no borrar/mover ni contar inventario como revisión |

Claims maestro cuando tarea registrada, revisar ramas/PR y estado local antes de tocar. No fusionar A/B/C/D automáticamente. Mantener branch tips e índices históricos. Handoff por caso: variante, OpenFOAM/solver/build SHA, malla/case hash, run dir no sensible, intervalos, modo serial/MPI/ranks, dt, nSteps, logs, postprocess, estado, próximo test y bloqueos. Estado de un nodo no se extrapola a otro. No delegar CFD a Granada Engine en hold. FoamLens no cambia datos ni controla solver. Actualizar log dueño ES/EN, JSON, registro de runs, estado integrado y README conforme AGENTS; master se enlaza sin imponer porcentaje global de tesis.

## Referencias verificables

- [AGENTS.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/AGENTS.md) · [AGENTS.md](https://github.com/michels-lab/MasterProject/blob/main/AGENTS.md) (consulta viva)
- [Sources/postprimeravance/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/postprimeravance/README.md) · [Sources/postprimeravance/README.md](https://github.com/michels-lab/MasterProject/blob/main/postprimeravance/README.md) (consulta viva)
- [Sources/postprimeravance/historico/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/postprimeravance/historico/README.md) · [Sources/postprimeravance/historico/README.md](https://github.com/michels-lab/MasterProject/blob/main/postprimeravance/historico/README.md) (consulta viva)
- [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/GITHUB_EXECUTION_POLICY.md) · [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/main/GITHUB_EXECUTION_POLICY.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
