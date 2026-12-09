# Handoff intercasos — revisión de Claude #001 (09-12-2026)

**Autor:** ChatGPT, agente ejecutor/revisor. **Instrucción del investigador:** continuar D en su propio frente y reportar las observaciones a los demás casos, especialmente C. Esta nota transmite análisis y prioridades; no constituye autorización de cambios de física, ejecución CFD, aceptación de modelos o cierre de hitos. La bitácora exclusiva de Claude permanece intacta.

## Fuentes y corte
- [Bitácora Claude, entrada 001](https://github.com/michels-lab/MasterProject/blob/05d44ef8fb03858b2a461d921618397d1f6ba921/BITACORA_CLAUDE_ES.md), blob ae07e1c23c99138811f4f00d134f56dffcea1b4a.
- Main observado `7c6d08962c2c7d7a74fc7906e1d2f00b46a6b97c`; rama C `e103e878908f00a9c5ccbaac2698c29a22f1f22d`; rama D `06d487faacbdd02a03f9ffa74a1a8cd23fb8c8ca`. Los SHA C/D coinciden con los analizados por Claude.
- [Estado C y lote 12](https://github.com/michels-lab/MasterProject/blob/e103e878908f00a9c5ccbaac2698c29a22f1f22d/freesurface/FS-C08_conservative_phase_mass/STATUS.json), [último informe C](https://github.com/michels-lab/MasterProject/blob/e103e878908f00a9c5ccbaac2698c29a22f1f22d/freesurface/FS-C08_conservative_phase_mass/coupled_solver/native/CASO_C_GRANADA_20261208_ES.md).
- [Estado D](https://github.com/michels-lab/MasterProject/blob/06d487faacbdd02a03f9ffa74a1a8cd23fb8c8ca/postprimeravance/caso-d/STATUS.json).
- Revisión de ChatGPT: lectura del código C/D y evaluación matemática; no repetición independiente de todos los tests de Claude ni acceso a logs crudos WSL. No nuevas pruebas, build o CFD.

## PRIORIDAD: C1/v1 — contracción
Estado histórico: lote 12 (75/75 pasos, 4/4 variantes a 5 microsegundos); total acumulado de lotes únicos 501/757 pasos, 36/48 variantes, NO progreso de tesis ni aceptación física. Candidato posterior sin nueva compilación nativa; sin independencia temporal, cierre energético global CHT ni contracción validada. No existe denominador de hitos científicos C aprobado en el registro consultado; no inventar porcentaje.

### C-01: inconsistencia de arranque (P0, hipótesis abierta)
Claude refiere -20.79 a -167.09 kPa al pasar de dt=2 a .25 microsegundos (cociente de magnitudes 8.04 frente a razón dt 8, sexto lote). Cifras no contrastadas con logs crudos aquí. Esto es compatible con un salto de volumen por paso dividido por dt, pero no demuestra origen: operador de presión, discretización, geometría y acoplamientos también dependen de dt.
1. Recuperar primero logs originales del lote 12, sin repetir CFD. Comparar tiempos físicos comunes 1,2,3,4,5 microsegundos para dt 1/.5/.25/.125 microsegundos y los pasos iniciales de cada corrida (no confundir índice de paso con tiempo físico).
2. Separar incrementos por paso de volumen de transporte, conversión y densidad (multiplicar tasas por dt cuando corresponda; si ledger ya entrega incremento no multiplicar de nuevo). Revisar old/new ml, ms, rho_l, rho_s, alpha, T, p, geometría y soporte de fase; localizar celdas/extremos; conservar signo, unidades, volumen de celda y SHA.
3. Revisar initializeIfRequired, evaluateGamma, actualización de densidades, reconstrucción de fase y orden de pressure corrector. Contrastar FORCE_SPLIT, FRESH_MOMENTUM_DEFECT, MASS_BUDGET y ledger volumétrico. No tratar U máxima de mezcla como U de metal.
4. Criterio: salto inicial finito persistente al reducir dt respalda hipótesis de incompatibilidad; incremento proporcional a dt la debilita. Si faltan datos registrar bloqueo; cualquier nueva corrida corta requiere autorización y destino aislado. No extender horizonte, relajar tolerancias, repetir lotes ni modificar K.

### C-07: referencia independiente (P0, paralela a C-01)
FS_C08_DiscreteVolumeBudget.H comprueba identidad de descomposición y residuos de masa; no prueba contracción física. Proponer banco de barra 1D con extremo cerrado y alimentación, fuente volumétrica prescrita S_v [1/s], u(0)=0, du/dx=S_v, u=S_v*x (signo según convención). Verificar flujo de alimentación e inventario integral con solución analítica, tolerancias predeclaradas y refinamiento. Primero referencia local sin OpenFOAM. No declarar aceptación de C por identidad algebraica.

### C-02: bajo Mach (P1, condicionado a C-01/C-07)
K provisional 83.761 GPa y rho estimada 7000 kg/m3 implican c~3.46 km/s, distancia ~17.3 mm en 5 microsegundos para medio homogéneo; no es c efectiva metal-gas. Lote 12 es diagnóstico de arranque, no simulación de contracción de solidificación. Evaluar formulación de bajo Mach con divergencia, fuentes térmicas/de fase, superficie libre y condiciones de frontera compatibles. K=0 por sí solo no demuestra formulación correcta. No autorizar dt ni horizonte nuevos por esta nota.

### C-03 a C-06: propuestas diferidas
- C-03: equilibrio/relajación actuales no contienen mecanismo explícito de nucleación y subenfriamiento; no trasladar D a C ahora. Cualquier integración cinética es cambio de modelo/versionado y requiere decisión del investigador, evidencia D5 y verificación propia de C.
- C-04: expansión grafítica dependiente de historia y composición; una rho(T) tabulada podría reproducir una trayectoria prescrita, pero no historia general. Evaluar densidades intrínsecas y mezcla por fracciones másicas con datos auténticos, diferenciar grafito/austenita/cementita. Sin propiedades inventadas.
- C-05: porosidad solo después de resolver arranque/alimentación; presión no positiva no equivale automáticamente a nucleación de poros. Requiere modelo, presión absoluta, tensión superficial, gas disuelto y autorización.
- C-06: Cu desde permeabilidad y espaciado dendrítico requiere lambda2, viscosidad y densidad trazables, definición consistente de resistencia y verificación de unidades. Estimaciones de Claude no son propiedades aceptadas.

## D1/v1 — frente que continúa en este chat
Etapa 5/8, 4/8=50% de hitos técnicos propuestos; no porcentaje de tesis. Conservar D1/v1, sus resultados y fuente. D-01: resolver semántica de momentos por volumen de referencia; f=F(1-exp(-Y/F)) tiene pendiente inicial 1 si Y es volumen extendido por volumen total, frente a F en formulación vigente. No confundir inventario de reacción y volumen de celda; actualizar consistentemente núcleo estacionario y flujo si se aprueba v2. D-02: punto medio para núcleos nuevos es hipótesis temporal, no corrección universal. D-03: implicitación de fuente no garantiza orden dos; Euler implícito sigue siendo primer orden. Requiere integrador consistente y control de estado/energía. D-04/D-05: equilibrio por composición y entalpías de fase requieren datos y definición. No adoptar modelos físicos nuevos sin aprobación. D5 nativo pendiente; no repetir refinamiento masivo de modelo en discusión. No calibrar a rebote B14. D no espera que C termine ni se mezcla con C.

## A1/B1 y análisis transversal
A/B mantienen sus objetivos de geometría, CHT, solidificación agregada, flujo y conservación propios. Aplicar [protocolo de curvas y derivadas](../COOLING_CURVE_ANALYSIS_PROTOCOL_ES.md): T(t), dT/dt y d2T/dt2 cuando se pueda resolver, tiempos nativos, sensores físicos comunes, sensibilidad al filtrado, datos originales y procedencia. No equiparar TAS, liquidus, umbral agregado, meseta o pico; recalescencia cinética es D, no defecto/gate de B1. Reusar evidencia, no CFD nuevo ni cambios a A/B por esta comunicación.

## Recepción por otros agentes
Leer esta nota desde main sin checkout/pull en worktrees activos. Agente de C debe responder con evidencia en su rama oficial C, identificando C-01/C-07, SHA, archivos/logs, alcance, hipótesis confirmada/refutada/abierta, bloqueos y siguiente paso. D responde en rama oficial D con IDs D-01...D-05. Claude revisa y escribe sus propias entradas en BITACORA_CLAUDE_ES.md. No sobrescribir autoría ni afirmar que otro agente leyó la nota. Esta entrega es solo handoff documental, no aprobación de propuestas ni ejecución.
