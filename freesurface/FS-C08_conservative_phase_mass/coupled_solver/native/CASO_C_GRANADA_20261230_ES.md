# C1 / v1 — diagnóstico de arranque, referencia analítica y campaña nativa aislada
Fecha: 30-12-2026. Rama: postprimeravance/caso-c-contraccion. Base exacta: 234e84c49c968b24224a473cbe0fec318e6eaf89.
Clasificación: **candidato fuente C++ + verificaciones locales; compilación Foundation14 del nuevo candidato y CFD pendientes**. La biblioteca de PC laboratorio registrada el 08-12 (fuente 9d4e8626) sigue siendo evidencia histórica, no la nueva biblioteca. No se altera FS-C07, malla, propiedades B14, K, tolerancias, fuente de fase ni resultados anteriores.

## C-01: separar las causas del arranque
El lote 12 histórico completó 75/75 pasos y 4/4 variantes hasta 5 µs. U máxima de mezcla 75.2783/65.6088/36.6429/12.8225 m/s para dt 1/.5/.25/.125 µs; no independencia temporal. El lote histórico de atribución (ad36f351) reporta contribución metalMaterial -20792.28 a -167089.68 Pa al reducir dt 2 a .25 µs (~8.04 veces). Esto apoya investigar una fuerza impulsiva, no demuestra cuál término material la causa; son registros de terminal, los logs crudos siguen en WSL.

El código anterior atribuía juntos T, conversión en equilibrio, presión y desajuste geométrico inicial. Ahora, en la primera linealización del mismo operador congelado de presión, se reparte exactamente:
- geometría inicial: V_old(m_l,m_s,rho_old) - alpha_old;
- presión a T anterior: V_old * expm1[-(p-p_old)/K], cero si K=0;
- temperatura a presión de prueba: V(m_old,rho_trial) - V_old*exp[-(p-p_old)/K];
- conversión: (m_l_old+m_s_old)/rho_eq_trial - V(m_old,rho_trial);
- fila evacuada: salto al rho_eq de referencia, separado de material real;
- transporte metálico, gas EOS y transporte/fuente de gas, como antes.
Los términos suman el residual global por celda. El orden presión→T→conversión es una convención explícita, no una separación termodinámica única. Se resuelven las ocho contribuciones con el mismo operador y se restaura la corrección completa y los flujos anteriores al line search. Se registran incrementos integrados con signo, L1, máximo local, índice y presión en la celda de mínimo dp. No se aplica una nueva ley física ni se ajusta K. El resumen presenta primer paso por dt (distinto tiempo físico), y comparación a tiempos físicos comunes 1,2,3,4,5 µs sin interpolación; no confundir incremento con tasa. Se rechaza explícitamente NaN en el replay de volumen, que antes podía ocultarse en max(); no se relajan gates.

## C-07: referencia manufacturada de alimentación
Barra 1D de área fija A, extremo cerrado x=0, densidades constantes de prueba, fuente Gamma prescrita. S=Gamma(1/rho_s-1/rho_l), du/dx=S, u(x)=S*x, flujo másico líquido F=rho_l*A*u. solidificación y rho_s>rho_l producen flujo entrante en x=L. Una contabilidad analítica independiente de masas por cara predice volumen ocupado constante y almacenamiento neto igual a alimentación. Se confronta con el presupuesto discreto usado por el solver. Control negativo sin alimentación pierde la igualdad; se verifican contracción, refusión, expansión y fuente cero en 3 particiones (uniforme, no uniforme, una celda). El banco es C++17, no OpenFOAM CFD ni hierro real. Aún falta ejecutar la referencia con presión/VOF y analizar orden de convergencia de la solución de CFD.

## CHT
Se añade diagnóstico de fronteras de las regiones fluid/mold basado exclusivamente en metadatos explícitos recíprocos de polyMesh/boundary (neighbourRegion/Patch o sampleRegion/Patch), sin suponer nombres ni interpolar. Se coteja cobertura de parches del mesh con los registros de cada paso aceptado, suma signedCHTHeatOut_W del fluido (operador almacenado) y signedNativeHeatOut_W del molde (q nativo); conserva signo, sumas e integrales absolutas. No supone equivalencia q/divq, no verifica mapa por cara/área, no cierra energía CHT global. Si no puede identificar pareja explícita, registra evidencia ausente sin cambiar el estado del solver.

## Campaña local
El lanzador anterior exigía un binario y log de PC laboratorio, por lo que no era portable a laptop. Nuevo lanzador compila una copia de fuente fijada por git archive en builds/build-* con wmake -j 4 libso, y verifica ldd -r. Conserva SHA256 de fuentes/material y de TODOS los archivos regulares de entrada 0/constant/system antes/después; no modifica históricos ni utiliza un lock global de todos los solvers. Cada variante serial usa runs/run-*/case y diagnostics. Primera referencia estricta dt=.5 µs x10. Con --refinement, si la referencia termina, ejecuta 1/.25/.125 µs x5/20/40 en el mismo horizonte de 5 µs, sin extender tiempo ni volver a lanzar el lote histórico. Fallos con log/estado; el informe C1_CAMPAIGN_REPORT.json queda en build. Sin auto-ajuste de propiedades o tolerancias. Si FS-C07 no existe en la laptop no se sustituye por C14/B14 u otra simulación.

## Evidencia de esta entrega
- C++17 ejecutado aquí con -Wall -Wextra -Werror -pedantic -O2: 12 escenarios startup + 12 combinaciones de alimentación independientes, PASS. Regresión existente 12 escenarios de volumen, PASS.
- 121 unittest de familia fs_c08 (incluyendo nueva auditoría y parser) + 6 del lanzador aislado: 127 OK; primero una copia parcial del repositorio omitía fixtures y fuentes históricas, tras recuperarlos por el mismo SHA se repitieron y pasaron todos. Pruebas de software/mock, NO native CFD.
- No existe wmake/foamMultiRun en este entorno. Se amplía la CI existente de compilación/dlopen Foundation14 a rama C; no se lanza CFD en GitHub. No afirmar CI ni compilación del candidato hasta cotejar job del SHA.
- C-01 diagnóstico raíz abierto; C-07 referencia analítica de aritmética disponible, prueba de CFD pendiente. No validación experimental, no nueva simulación, no independencia temporal ni cierre global nuevo. Acumulados históricos 501/757 pasos, 36/48 variantes sin cambio.

## Ruta científica propuesta (sin denominador adoptado)
Mantener C1/v1 como identidad; son hitos de trabajo, no una métrica de avance de tesis: (1) recompilar candidato exacto y enlazar; (2) referencia nativa de 5 µs y presupuesto; (3) localizar arranque con fuente separada; (4) comparación analítica de alimentación en solución CFD; (5) independencia espacial/temporal; (6) balance global CHT por operador e interfaz; (7) propiedades CE/S y calórica auténticas; (8) alimentación/horizonte relevantes; (9) contraste QuickCup. No sumar hitos sin evidencia exigida ni adoptar porcentaje sin acuerdo.

Próxima acción: ejecutar la campaña autorizada en WSL Foundation14 en el equipo donde esté FS-C07, mediante el comando único del usuario; entregar el resumen nativo, no pedir pruebas unitarias.
