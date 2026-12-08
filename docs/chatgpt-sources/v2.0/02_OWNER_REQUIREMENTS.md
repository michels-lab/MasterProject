# MasterProject / OpenFOAM — Requisitos del investigador

**Source 02/07 · v2.0 · 8 de diciembre de 2026.**  
**Repositorio dueño:** [michels-lab/MasterProject](https://github.com/michels-lab/MasterProject).  
**Corte de referencia main:** `a8f64030046e634e7bf82c60a2d70aa3de07c014`.  
**Autoridad transversal:** [michels-lab/Michel-Software-Standards](https://github.com/michels-lab/Michel-Software-Standards), `5b2dc9edf63f615755dd190965491a6342a2f515`.  
**Uso:** guía durable; verificar autoridad y HEAD vivos. Las entradas históricas no son órdenes ni evidencia nueva.

## Diseño experimental y objetivos

Registro del primer avance: CE 3.9/4.2, S 0.05/0.13 % en peso, Mn controlado mediante termodinámica; dos fundiciones independientes por combinación (ocho). Diferenciar hipótesis, formulación, composición nominal y análisis químico real. Métodos Newton y Fourier y caracterización MO, MEB-EDS y MET en muestras seleccionadas; no declarar ejecución experimental sin datos. Comparar austenita proeutéctica, TAS y curvas de enfriamiento con criterios definidos antes de ajustar. Posiciones de termopar/probes, alturas y dirección deben verificarse en el caso exacto; no reutilizar coordenadas de otro modelo por coincidencia de nombres.

## Trabajo computacional

Preservar campos, propiedades, geometría, mallado y solver histórico. Para nueva variante documentar qué cambia, qué queda igual y por qué; no modificar física por arreglar almacenamiento o CI. Revisar `p_rgh`, energía, iteraciones/correctores y residual por caso; no imponer valores genéricos si no corresponden a versión/solver. `foamLog` y logs nativos, residual/continuidad/Co, temperatura y fase dentro de dominio físico. No remallar ni reejecutar CFD terminado solo para análisis/ZIP/manifiesto. Mantener campañas 200 s y resultados reportados 300 s separados.

## Productos científicos

Perfiles horizontales Ux/Uy/Uz/T/fase por y físicamente homologada; curvas de temperatura y fracción; comparación A/B y 2D con equivalencia espacial/temporal explícita; gráficos reproducibles con ejes, unidad, región, instante, provenance y escalas. No ocultar valores faltantes ni resolver intersecciones de malla por truncación silenciosa. Export HD de FoamLens es herramienta, no validación científica; conservar datos crudos y transformaciones. Para cálculo de masa/energía utilizar volumen/cara/flujo reales y signos consistentes; energía sensible, latente y flujo interfacial no intercambiables. Validar independencia espacial/temporal, incertidumbre experimental y alcance. No fabricar curvas JMatPro, Q, TAS ni resultados para tesis.

## Prioridad y entrega

Tras primer avance, desarrollar A/B/C/D en worktrees aislados y con bitácora propia. D no tiene física cerrada. Antes de simulación nueva, evidencia existente y fallos documentados; el investigador no debe repetir pruebas unitarias manuales para sustituir CI. No modificar Word original ni figuras históricas sin solicitud explícita. No subir información personal, claves, archivos inéditos o datasets a repos públicos. Mantener Markdown ES legible y referencias verificables; no tratar IA como asesor experimental ni certificar conclusiones de tesis sin contraste.

## Referencias verificables

- [docs/tesis/primer_avance_20261130/README.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/docs/tesis/primer_avance_20261130/README.md) · [docs/tesis/primer_avance_20261130/README.md](https://github.com/michels-lab/MasterProject/blob/main/docs/tesis/primer_avance_20261130/README.md) (consulta viva)
- [AGENTS.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/AGENTS.md) · [AGENTS.md](https://github.com/michels-lab/MasterProject/blob/main/AGENTS.md) (consulta viva)
- [NEXT_RESEARCH_ROADMAP_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/NEXT_RESEARCH_ROADMAP_ES.md) · [NEXT_RESEARCH_ROADMAP_ES.md](https://github.com/michels-lab/MasterProject/blob/main/NEXT_RESEARCH_ROADMAP_ES.md) (consulta viva)
- [JMATPRO_OPENFOAM_TRACEABILITY_ES.md](https://github.com/michels-lab/MasterProject/blob/a8f64030046e634e7bf82c60a2d70aa3de07c014/JMATPRO_OPENFOAM_TRACEABILITY_ES.md) · [JMATPRO_OPENFOAM_TRACEABILITY_ES.md](https://github.com/michels-lab/MasterProject/blob/main/JMATPRO_OPENFOAM_TRACEABILITY_ES.md) (consulta viva)

- [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/GLOBAL_RULES.md) · [GLOBAL_RULES.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/GLOBAL_RULES.md) (consulta viva)
- [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) · [standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/GRANADA_CONTINUOUS_BLOCK_PROTOCOL.md) (consulta viva)
- [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/PROJECT_PROGRESS_STANDARD.md) · [standards/PROJECT_PROGRESS_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/PROJECT_PROGRESS_STANDARD.md) (consulta viva)
- [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/5b2dc9edf63f615755dd190965491a6342a2f515/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) · [standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md](https://github.com/michels-lab/Michel-Software-Standards/blob/main/standards/AGENT_RECURRENCE_PREVENTION_STANDARD.md) (consulta viva)
