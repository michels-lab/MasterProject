# MasterProject / OpenFOAM — Contexto científico y autoridad

**Source 00/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

MasterProject es el repositorio dueño de la investigación de solidificación de hierros grises hipoeutécticos. Objetivo registrado en primer avance: evaluar efecto del contenido de S y carbono equivalente sobre temperatura de solidificación de austenita proeutéctica (TAS), con Mn controlado, JMatPro, CFD OpenFOAM, análisis térmico Newton/Fourier y caracterización microestructural. No mezclar proyecto científico con apps no científicas. FoamLens es postprocesador generalista; interoperabilidad no dependencia del solver ni autorización de modificar estudios.

## Autoridades

Investigador y decisiones metodológicas documentadas, `AGENTS.md`, `RUN_MASTER_PROTOCOL.md`, `GITHUB_EXECUTION_POLICY.md`, `VALIDATION_MATRIX_ES.md`, datos nativos y bitácora. El Main Repo rige ingeniería/coordinación general, no sustituye evidencia científica. Conservar texto ES/EN y documentos originales de tesis. El primer avance noviembre 2026, 22 páginas, transcripción y datos reportados se registran en `docs/tesis/primer_avance_20261130/README.md`; DOCX y figuras originales no disponibles según dicho registro. No reconstruir ni afirmar revisión facsimilar. Las cuatro configuraciones de 300 s reportadas allí son distintas de la campaña de 200 s y FS-C08.

## Clasificación vigente 1-dic

A BlockMesh, B Gmsh, C contracción, D recalentamiento. No confundir con B14/C14 histórico ni convertir D en física aprobada. Cada línea tiene rama/worktree oficial. Viejas rutas y runs quedan protegidos; no mover, borrar o actualizar checkout activo. Historial no se reescribe.

## Corte de estado (fuente 27-nov, leído 8-dic)

26/26 2D históricas; A 8/10=80% técnico, B 2/7=29%, no validación física. Laptop adaptativo 6/8 calculadas/publicadas, A cap/uncap falló .68/.70 s. Lab fijo cuatro casos 200 s, 4/4 CFD/auditorías/manifiestos según JSON/README; serial A y resto MPI8; no inferir resultados volumétricos descargados. 10/12 publicaciones combinadas, no porcentaje global de tesis. Consultar `docs/MAESTRIA_STATUS.json`, índice de manifiestos y commits inmutables; encabezados históricos de protocolos todavía dicen A manifiesto pendiente, superados por el registro de cierre. No se ejecutó CFD durante esta edición. Árbol recursivo GitHub truncado: no reclamar inventario exhaustivo.

## Referencias verificables

- [AGENTS.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/AGENTS.md) · [AGENTS.md](https://github.com/michels-lab/MasterProject/blob/main/AGENTS.md) (consulta viva)
- [README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/README.md) · [README.md](https://github.com/michels-lab/MasterProject/blob/main/README.md) (consulta viva)
- [Sources/postprimeravance/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/postprimeravance/README.md) · [Sources/postprimeravance/README.md](https://github.com/michels-lab/MasterProject/blob/main/postprimeravance/README.md) (consulta viva)
- [docs/MAESTRIA_STATUS.json](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/docs/MAESTRIA_STATUS.json) · [docs/MAESTRIA_STATUS.json](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json) (consulta viva)
- [docs/tesis/primer_avance_20261130/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/docs/tesis/primer_avance_20261130/README.md) · [docs/tesis/primer_avance_20261130/README.md](https://github.com/michels-lab/MasterProject/blob/main/docs/tesis/primer_avance_20261130/README.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
