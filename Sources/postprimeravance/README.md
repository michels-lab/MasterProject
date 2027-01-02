# PostPrimerAvance — 2026-12-01

Clasificación oficial desde el primer avance. No confundir A/B/C/D con los nombres históricos B14/C14.

| Caso | Rama | Base de trabajo |
|---|---|---|
| A | postprimeravance/caso-a-blockmesh | main, línea C3D04-A; fallo adaptativo pendiente |
| B | postprimeravance/caso-b-gmsh | main, Sources/cases_3d/C3D_05_step_gmsh_conformal; referencia funcional |
| C | postprimeravance/caso-c-contraccion | research/fs-c08-conservative-phase-mass-20261123; revisar diferencias con auditorías main |
| D | postprimeravance/caso-d-recalentamiento | main; punto de partida, física por definir |

Cada rama tiene un worktree local independiente. Los resultados y ramas anteriores se conservan. No ejecutar CFD ni cambiar física durante la reorganización. No considerar ejecución exitosa equivalente a validación física. Mantener resultados volumétricos fuera de Git y proteger resultados históricos. No fusionar ramas automáticamente. Las ramas contienen el historial y archivos del repositorio completo; el caso activo se determina por esta tabla.

## Instalación local
Desde WSL, en el clon MasterProject, ejecutar el script de esta carpeta. No mueve ni elimina worktrees previos. Usar la misma estructura en cada computadora.

## Inventario y ejecución local (sin mover datos)

Desde el clon principal, ejecutar `bash Sources/postprimeravance/setup-worktrees.sh`. El instalador revisa los cuatro destinos antes de crearlos, conserva worktrees existentes y muestra divergencia respecto de origin; no actualiza automáticamente ramas locales. Luego ejecutar `python3 Sources/postprimeravance/inventario-local.py --root "$(dirname "$PWD")/postprimeravance"` desde el clon principal. El JSON es un inventario preliminar de carpetas inmediatas y worktrees registrados; no certifica tamaños, hashes, procesos activos ni dependencias. Guardarlo localmente, no publicar rutas privadas. Pruebas Git desechables aprobadas; ejecución real en los equipos pendiente. No usar el inventario para borrar o mover automáticamente.

## Archivado histórico — PC laboratorio, 2026-12-08

`organizar-lab.py` opera exclusivamente en DESKTOP-I00527M y el clon canónico. Sin argumentos presenta un plan; `--apply` traslada únicamente 19 carpetas inventariadas, sin borrar datos, conservando las rutas antiguas con enlaces simbólicos y registrando acciones en JSONL. Excluye worktrees, Git anidado, enlaces internos, destinos ocupados y procesos accesibles que usen la ruta. Cerrar agentes, ParaView/FoamLens y solvers antes de aplicar. La detección no cubre todos los handles Windows ni dependencias relativas entre carpetas; revisar antes de reanudar cálculos. El clon de auditoría y exportación 300 s no se mueven. Instalación y retirada de duplicados ya verificadas; ejecución del archivador en PC pendiente.

## Cierre de infraestructura y reanudación científica — 08-12-2026

PC laboratorio: 4 worktrees oficiales, 4 duplicados retirados, 19/19 carpetas seleccionadas trasladadas, 518 enlaces verificados durante el traslado. Mantener aliases y exclusiones. Laptop diferida por falta de disco. La modalidad `--verified-links` permite dos clases auditadas de enlaces con comprobación de identidad y rollback; no certifica campos físicos. Continuación independiente y evidencia comparativa en [REANUDACION_CIENTIFICA_LAB_20261208_ES.md](REANUDACION_CIENTIFICA_LAB_20261208_ES.md). No repetir la instalación ni fusionar ramas automáticamente. No se ha realizado CFD nuevo.


## Nomenclatura obligatoria desde 08-12-2026

Consultar [A1/B1/C1/D1 y versiones](NOMENCLATURA_CASOS_ES.md) y [registro JSON](CASE_NAMING.json). Aplicar únicamente a casos nuevos; no mover ni renombrar resultados históricos.

## F1 — 02-01-2027
Nueva rama oficial `postprimeravance/caso-f-densidad-variable`, [fuente y estado](https://github.com/michels-lab/MasterProject/tree/postprimeravance/caso-f-densidad-variable/Sources/postprimeravance/caso-f). B14 histórico es referencia, no B1. Instalación local F1 pendiente; el instalador histórico de cuatro casos no se ejecuta ni se modifica en esta entrega.
