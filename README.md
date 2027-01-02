# MasterProject

**Investigación y desarrollo de modelos OpenFOAM para los estudios térmicos y de solidificación de la tesis.** El repositorio conserva código, casos, evidencia y trazabilidad; los resultados numéricos no equivalen por sí solos a validación física o experimental.

## Estado de las líneas A/B/C/D/F

<sub>Resumen documental, no telemetría en vivo. El estado de cada línea se limita a la evidencia fechada enlazada; los registros históricos no se presentan como una actualización automática.</sub>

| Línea | Alcance | Estado documentado | Evidencia / siguiente revisión |
|---|---|---|---|
| **A** | BlockMesh · C3D04 | Revisión priorizada de pendientes; el fallo adaptativo permanece como bloqueo documentado. No se declara causa raíz ni validación física. | [Handoff A/B · 10-12-2026](docs/granada/HANDOFF_REVISION_AB_20261210_ES.md) · [Registro de hitos A](docs/C3D04_CASE_A_STATUS.json) (corte 27-11-2026) |
| **B** | Gmsh · C3D05 | Referencia funcional. El registro técnico disponible marca 2/7 hitos cerrados; T0, conservación, convergencia y validación física siguen abiertos en ese corte. | [Handoff A/B · 10-12-2026](docs/granada/HANDOFF_REVISION_AB_20261210_ES.md) · [Estado B](docs/PROJECT_STAGE_STATUS.json) (corte 27-11-2026) |
| **C** | Contracción | Prioridad de revisión C-01/C-07; las diferencias de la rama de investigación frente a las auditorías de `main` deben conciliarse antes de declarar estado consolidado. | [Handoff Claude · 09-12-2026](docs/granada/HANDOFF_REVISION_CLAUDE_001_20261209_ES.md) · [Clasificación oficial](Sources/postprimeravance/README.md) |
| **D** | Recalentamiento | Punto de partida documentado; física y alcance siguen por definir. No se infiere implementación ni validación. | [Handoff Claude · 09-12-2026](docs/granada/HANDOFF_REVISION_CLAUDE_001_20261209_ES.md) · [Clasificación oficial](Sources/postprimeravance/README.md) |
| **F** | Densidad variable · F1 | Referencia histórica B14 2D recuperada; banco de propiedades y compatibilidad de masa en desarrollo. Sin CFD F1 3D. | [Rama F1 y registro propietario](https://github.com/michels-lab/MasterProject/tree/postprimeravance/caso-f-densidad-variable/Sources/postprimeravance/caso-f) |

**Regla de lectura:** no hay un porcentaje global de tesis. Los porcentajes de hitos pertenecen a contratos independientes de cada caso y a cortes fechados; no deben compararse ni reutilizarse entre líneas.

## Cómo navegar

- **[Simulations](Simulations/README.md):** acceso por geometría y composición (2D, 3D-A, 3D-B; B14/C14).

- **[Índice de documentación](docs/DOCUMENTATION_INDEX.md):** manuales, protocolos, auditorías e informes técnicos.
- **[Clasificación A/B/C/D/F y worktrees](Sources/postprimeravance/README.md):** ramas oficiales, límites y reglas de operación.
- **[Historial cronológico completo](docs/HISTORIAL.md):** entradas históricas preservadas del README anterior.
- **[Estado técnico B](docs/PROJECT_STAGE_STATUS.json)** y **[estado técnico A](docs/C3D04_CASE_A_STATUS.json):** registros estructurados de sus respectivos alcances; respetar sus fechas y contratos.
- **[Protocolo de curvas de enfriamiento](docs/COOLING_CURVE_ANALYSIS_PROTOCOL_ES.md):** análisis T(t), dT/dt y, cuando sea resoluble, d²T/dt².

## Límites del repositorio

- No ejecutar CFD ni cambiar física como parte de tareas documentales.
- No confundir compilación, pruebas estáticas, ejecución del solver, publicación de manifiestos y validación física.
- Preservar resultados nativos, ramas, worktrees y evidencia histórica.
- Las nuevas entregas deben actualizar su registro propietario y el historial; esta portada cambia solo cuando cambie el resumen, el estado documentado o la navegación.

---

**Última reorganización documental:** 29-12-2026. Para la cronología previa, consulta [docs/HISTORIAL.md](docs/HISTORIAL.md).
