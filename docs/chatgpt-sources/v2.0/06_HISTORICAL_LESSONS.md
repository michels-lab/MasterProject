# MasterProject / OpenFOAM — Lecciones históricas

**Source 06/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

| Evidencia | Lección operativa | Prevención |
|---|---|---|
| Confusión 0.05/0.5 mm histórica | un orden de magnitud altera malla | verificar unidad, bounding box, tamaño, hash y discretización |
| C3D-02 ablación STL produjo 1 metal/0 arena | fallo geométrico, no propiedades | inspección malla/zonas e interfaz, conservar C14 |
| C14 copia `castIron`/`silica` | copia no exportación JMatPro nueva | J0 auténtico, source hash, unidades, tabla y metadata |
| A adaptativo cap/uncap falló a .68/.70 s | no 200 s ni resultado válido | conservar logs/inputs y diagnosticar Co/dt/region sin tapar fallo |
| B q espacial 6 tiempos, diferencia 14.3% | sparse integration y signo inicial | comparar soporte, balance discreto e incertidumbre, no concluir pérdidas sin prueba |
| Lab fixed A manifiesto faltaba SHA, DNS | publicación incompleta ≠ CFD fallido | retomar transfer sin rerun, cotejar manifest/partes y commit |
| FS-C08 75/75 arranque | no validación de masa ni contracción | ampliar etapas solo con gate y autorización |
| `git pull` sobre checkout vivo | afecta fuentes y postProcessing de varios casos | worktrees separados, fuentes/runs inmutables, inventario no destructivo |
| 200 s campaña vs 300 s tesis | mezclar resultados históricos | provenance por caso/config/intervalo; no transformar transcripción en ejecución |
| Rebote térmico/relajación numérica | no prueba recalescencia/cinética | hipótesis explícita y contraste experimental |
| Árbol truncado e informe histórico | inventario parcial no auditoría completa | ledger incremental por SHA, reabrir solo dependencias afectadas |

Consultar `docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md`, registros AUD ES/EN, índices de commits. Hechos chat-recovered son atribuciones, no logs recuperados. No reescribir historia ni editar tesis para coincidir con un resultado nuevo. Cada incidente: reproducir cuando autorizado, identificar dueño/capa, test negativo, corregir y validar mismo fallo, registrar evidencia/alcance y reentrada. La tabla no afirma todos los defectos activos.

## Referencias verificables

- [docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) (consulta viva)
- [docs/MAESTRIA_STATUS.json](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/docs/MAESTRIA_STATUS.json) · [docs/MAESTRIA_STATUS.json](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json) (consulta viva)
- [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/GITHUB_EXECUTION_POLICY.md) · [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/main/GITHUB_EXECUTION_POLICY.md) (consulta viva)
- [JMATPRO_OPENFOAM_TRACEABILITY_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/JMATPRO_OPENFOAM_TRACEABILITY_ES.md) · [JMATPRO_OPENFOAM_TRACEABILITY_ES.md](https://github.com/michels-lab/MasterProject/blob/main/JMATPRO_OPENFOAM_TRACEABILITY_ES.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
