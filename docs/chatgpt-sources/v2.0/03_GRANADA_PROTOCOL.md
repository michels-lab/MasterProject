# MasterProject / OpenFOAM — Granada científica: convergencia sin repetir CFD

**Source 03/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

## Paquetes de campaña

| Paquete | Entrega real | Gate de avance |
|---|---|---|
| A diagnóstico adaptativo | inspección de fallos .68/.70 s, residual/Co/dt y región, hipótesis controlada, mínimo reproducible | no alterar baseline físico sin decisión |
| B comparación | leer resultados existentes, homologar perfiles/series y energía 2D/A/B, provenance | no reejecutar solver por postprocess |
| C contracción | verificar rama FS-C08, build nativo, source/mesh/masa/fase, pruebas negativas | 75 pasos iniciales ≠ independencia ni validación |
| D recalentamiento | hipótesis, ecuación/BC y observable definido; plan de comparación | no simular física no aprobada |
| E J0/experimento | autenticidad CSV/JMatPro, química, unidades, curva y SHA; diseño contraste QuickCup | no cerrar J0 por copia C14 |
| F datos | inventario incremental, manifiestos/partes/compatibilidad FoamLens; verificación read-only | no mover ni repetir CFD, importar antes de afirmar compatibilidad |

Seleccionar frente con evidencia y autorización, no iniciar todos por reflejo. Si WSL/local solver inaccesible, analizar archivos disponibles o preparar control estático con fixtures sintéticos y dejar ejecución física pendiente. Para cada variante definir cambios aislados, control, criterios numéricos y científicos, condiciones de paro, logs, tiempos físicos, hardware y storage. No hacer `git pull`, checkout, reset, clean, remesh ni borrar resultados en worktree vivo. Dos intentos similares sin progreso → raíz causal, alternativa segura y handoff. Cerrar con hallazgo y qué aún no prueba. No presentar informe estático como nueva simulación.## Contrato común de ejecución (no sustituye al repositorio dueño)

1. Abrir `AGENTS.md` si existe, README, decisiones del dueño, instrucciones de subdirectorios, bitácora y progreso local. Consultar el Main Repo: `GLOBAL_RULES.md`, `APP_REGISTRY.md`, `AUDIT_STATUS.md`, `reports/ACTION_QUEUE.md`, `docs/GOVERNANCE_AND_REPORTING.md`, `docs/AGENT_OPERATING_PROTOCOL.md` y los estándares pertinentes. No importar archivos de implementación de otra app.
2. Fijar SHA de main y del objetivo, inspeccionar PR, diferencias, claims/handoffs y trabajos vivos; distinguir una rama candidata, un tag estable, un informe histórico y una ejecución real. Si cambió HEAD, volver a revisar solo las dependencias afectadas.
3. Seleccionar un flujo completo de alto impacto o normalmente 3–6 entregables sustanciales. Establecer superficies, contratos, criterios de aceptación, riesgos, pruebas, recursos y dueño de cada paquete. Priorizar P0 y convergencia. Si hay >12 PR abiertos, >8 de implementación o >3 líneas funcionales independientes, congelar nuevas ramas no críticas y converger según el protocolo maestro.
4. Implementar sobre ramas/worktrees independientes, usar herramientas existentes y comprobar la regresión que reproduce el fallo original. No reducir requisitos ni borrar datos para lograr verde. Evitar gastos, servicios y operaciones reales no autorizadas. Durante CI pendiente trabajar en otro paquete elegible que no choque con archivos ni recursos ocupados. Tras dos intentos equivalentes sin avance, cambiar estrategia y registrar causa.
5. Validar SHA exacto, pruebas negativas, integración y evidencias aplicables; registrar por separado estado fuente, CI, ejecución real, integración, distribución y aceptación física. No confundir un informe o commit con avance funcional. No afirmar agentes lanzados si solo se usaron roles de revisión mental o pruebas deterministas.
6. Cerrar con bitácora, evidencia, próximo punto de entrada, bloqueos y ruta global X/Y (cuando existe métrica válida). Para proyectos de investigación usar hitos por línea, no porcentaje inventado de tesis. Sincronizar reporte maestro si aplica, preservando cambios de otros agentes; si no se confirma main central, declarar MASTER_SYNC_BLOCKED y SHA/reentrada. La operación termina cuando se agota trabajo útil seguro o existe un límite real, no por un cronómetro ni una microentrega. No prometer ejecución de fondo no verificada.

## Referencias verificables

- [RUN_MASTER_PROTOCOL.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/RUN_MASTER_PROTOCOL.md) · [RUN_MASTER_PROTOCOL.md](https://github.com/michels-lab/MasterProject/blob/main/RUN_MASTER_PROTOCOL.md) (consulta viva)
- [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/GITHUB_EXECUTION_POLICY.md) · [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/main/GITHUB_EXECUTION_POLICY.md) (consulta viva)
- [NEXT_RESEARCH_ROADMAP_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/NEXT_RESEARCH_ROADMAP_ES.md) · [NEXT_RESEARCH_ROADMAP_ES.md](https://github.com/michels-lab/MasterProject/blob/main/NEXT_RESEARCH_ROADMAP_ES.md) (consulta viva)
- [VALIDATION_MATRIX_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/VALIDATION_MATRIX_ES.md) · [VALIDATION_MATRIX_ES.md](https://github.com/michels-lab/MasterProject/blob/main/VALIDATION_MATRIX_ES.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
