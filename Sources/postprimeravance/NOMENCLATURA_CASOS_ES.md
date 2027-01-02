# Nomenclatura de casos nuevos — decisión del investigador, 2026-12-08

| Familia | Configuración | Versión | Worktree oficial | Raíz de trabajo local relativa a OpenFOAM/ |
|---|---|---|---|---|
| A | A1 | v1-blockmesh-conjugado | `postprimeravance/caso-a-blockmesh` | `runs-postprimeravance/A/A1/v1-blockmesh-conjugado/` |
| B | B1 | v1-gmsh-conformal | `postprimeravance/caso-b-gmsh` | `runs-postprimeravance/B/B1/v1-gmsh-conformal/` |
| C | C1 | v1-contraccion-conservativa | `postprimeravance/caso-c-contraccion` | `runs-postprimeravance/C/C1/v1-contraccion-conservativa/` |
| D | D1 | v1-recalescencia-cinetica | `postprimeravance/caso-d-recalentamiento` | `runs-postprimeravance/D/D1/v1-recalescencia-cinetica/` |
| F | F1 | v1-densidad-variable | `postprimeravance/caso-f-densidad-variable` | `runs-postprimeravance/F/F1/v1-densidad-variable/` |

F1 aprobado 2027-01-02; E1 sigue reservado sin rama. Worktree F1 separado pendiente localmente.

Contrato: `runs-postprimeravance/<familia>/<configuración>/v<N>-<descriptor>/{builds,runs}/<id-unico>`. Cada compilación/corrida nueva usa la raíz correspondiente; registrar SHA exacto, configuración, máquina y evidencia. No sobrescribir intentos ni usar alias históricos como destino de nuevas corridas. Crear carpetas solo cuando se necesiten. No cambiar ramas oficiales, worktrees, rutas fuente, símbolos del solver ni datos históricos por estética. Versiones anteriores quedan inmutables; v2, v3 son cambios versionados de la configuración, A2/B2/C2/D2 una configuración científica distinta. No renumerar C14/B14, C3D04/C3D05, FS-C08 o D0/D1 históricos. El nombre nuevo no reinicia hitos ni acredita compilación, CFD o validación. D1 sigue siendo candidato científico; no se aprueba su física por nomenclatura. B mantiene su rama candidata de análisis separada hasta decisión de integración. Los scripts existentes no se declaran migrados: todo nuevo comando debe usar explícitamente la raíz indicada y se debe auditar cada lanzador antes de ejecutarlo.

Registro legible por máquina: [CASE_NAMING.json](CASE_NAMING.json).
