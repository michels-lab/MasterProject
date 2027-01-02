# MasterProject / OpenFOAM — QA científica, entregas y publicación de evidencia

**Source 05/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

## Escalera de evidencia (cada paso independiente)

| Nivel | Mínimo | No demuestra |
|---|---|---|
| Inventario estático | ruta/blob SHA, estructura y dependencias | ejecución o física |
| Configuración/malla | diccionarios, unidades, `checkMesh`, topology, zonas, interface, calidad y conteos | solver convergente |
| Build/run nativo | edición OpenFOAM, ejecutable/hash, log real, tiempos y `End`/cobertura | conservación/validación |
| Auditoría numérica | Co, residual, dt, estabilidad, masa/energía, rangos T/fase | independencia ni experimento |
| Independencia | variación controlada malla/dt, métricas y tolerancia justificadas | calibración experimental |
| Validación física | química, propiedades verificadas, curvas/termopares/uncertainty, comparación QuickCup | universalidad fuera del dominio |

No omitir un nivel por falta de herramientas. Verificar y documentar `checkMesh` y parches; la malla B HEX8 aceptada como referencia funcional no prueba equivalencia termodinámica con A. Diferenciar flujo interfacial por cara, total W, integración J, energía sensible y latente. En histórico B 6 tiempos `q(t=0)=0` y trapecio dieron discrepancia ~14.3%, no prueba de pérdida del solver; refinar soporte temporal o calcular balance discreto sin inventar. No cerrar J0 sin exportaciones auténticas. En FS-C08 75 pasos/4 variantes iniciales no prueban contracción global, masa ni independencia.

## CI y análisis reproducible

Workflows observados: `c14-three-model-comparison.yml`, `compact-campaign-200s-static.yml`, `adaptive-campaign-static.yml`, `wsl-concurrent-cfd-worktrees-safety.yml`, `c3d04-a-c14-physics-fidelity.yml`, `c3d05-b-c14-3d-phase-source.yml`, `granada-energy-phase-evidence.yml`, `uva-foamlens-sweeps-integrity.yml`, `quickcup-research-audit.yml`. Inspeccionar paths y tests actuales; static fixtures no ejecutan CFD. No afirmar PASS sin run/job/conclusion exactos. Importar resultados reales en FoamLens antes de afirmar compatibilidad; metadatos e imágenes HD opcionales no sustituyen tablas.

## Publicación de resultados

Manifest por caso/variante con input/solver/branch SHA, run time, policy dt/serial/MPI, estado, rango físico, cobertura, lista exacta de partes/tamaños/SHA, contenido incluido/excluido, audit y límites. Comprobar manifest remoto completo sin repetir solver; distinguir verificar metadata de descargar/rehash binarios. No publicar campos volumétricos ni data inédita sin autorización. Conservar archivos de origen WSL, resultados históricos y versiones fallidas. Publicación científica aquí significa evidencia de resultados en su canal autorizado, no release de app ni artículo científico aceptado. Registrar logs, estado JSON, índice y bitácoras, verificar links. No calcular porcentaje global de tesis.

## Referencias verificables

- [VALIDATION_MATRIX_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/VALIDATION_MATRIX_ES.md) · [VALIDATION_MATRIX_ES.md](https://github.com/michels-lab/MasterProject/blob/main/VALIDATION_MATRIX_ES.md) (consulta viva)
- [RUN_MASTER_PROTOCOL.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/RUN_MASTER_PROTOCOL.md) · [RUN_MASTER_PROTOCOL.md](https://github.com/michels-lab/MasterProject/blob/main/RUN_MASTER_PROTOCOL.md) (consulta viva)
- [docs/MAESTRIA_STATUS.json](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/docs/MAESTRIA_STATUS.json) · [docs/MAESTRIA_STATUS.json](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json) (consulta viva)
- [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/GITHUB_EXECUTION_POLICY.md) · [GITHUB_EXECUTION_POLICY.md](https://github.com/michels-lab/MasterProject/blob/main/GITHUB_EXECUTION_POLICY.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
