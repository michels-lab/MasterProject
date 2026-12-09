# FS-C08 — Granada: actual property support and discrete contraction budget

Base: 49c748043ff230437aa92c07baec94754b28bcf4. Rama oficial, histórico FS-C07/FS-C08 intacto. No se modifica K, calor latente, material, malla, frontera, ni tolerancias.

## Causa y corrección nativa
1. replayTrialFromFlux actualizaba densidades antes de resolver la advección; una celda recién llenada podía mantener referencia inerte de gas mientras Gamma y Svol se calculaban. Se actualiza después de la solución de masa y antes de Gamma; cualquier metal positivo exige T real dentro de las tablas. Se validan masas y densidades incluso en referencia de celda vacía.
2. La densidad de equilibrio del Jacobiano se evaluaba en cada celda incluyendo gas sin metal a T fuera de tabla. Solo una fila sin metal puede usar Tref para su Jacobiano; si entra masa la comprobación física normal sigue siendo obligatoria. No es permiso de extrapolar la aleación. Se rechazan inventarios inválidos y coeficientes de movilidad no finitos/negativos antes de ensamblar presión; se mantiene movilidad cero.
3. El solver inicializa las historias de gas y energía desde t=0; se rechaza explícitamente reinicio a tiempo no nulo. La mezcla que entra a momento no puede tener masa negativa, densidad inválida ni inventario total nulo.
4. Presupuesto discreto exacto por celda: A = -dt div(F_l), G = dt Gamma. Con v=1/rho, deltaV = A v_l^new + G(v_s^new-v_l^new) + m_l^old(v_l^new-v_l^old)+m_s^old(v_s^new-v_s^old), más defecto medido. Para una celda completamente vaciada se atribuye transporte a densidad anterior; no se inventa T metálica final. Se guardan densidades oldTime del estado aceptado. Se publican integrales de cada término y residuos L1 y locales, no solo cancelación global. Densidad combina efecto T/p; no equivale a separar ambos mecanismos o validar la contracción.
5. El balance requiere el esquema Euler que usa el replay y la proyección. El log es diagnóstico; no eleva un PASS de continuidad a independencia ni validación experimental.

## Evidencia
Núcleo C++17 independiente compilado con g++ -std=c++17 -Wall -Wextra -Werror -pedantic -O2. Ejecutable devolvió PASS: 12 escenarios (incluida reproducción std::max con NaN), valores sintéticos, no material de tesis. SHA256 local header 06e90b6ccaf4d702b09726c6e41d129fb99ad3323f9247640fd0ce9d83ffb2ff; test 7bcd3ec97ad1266817ad458016f51d5890755925f57d98a2c481dcccc47747d4. No wmake instalado en el contenedor. Se corrige también la trazabilidad de la entrega previa: su afirmación de un test C++ ejecutado no estuvo respaldada por una salida de herramienta en esa sesión; este test sí se ejecutó en esta sesión y no valida código previo completo.

No nueva CFD ni cierre CHT. Siguiente: recuperar logs originales del lote 12 y compilar candidato de forma aislada según política del investigador. No aumentar horizonte.
