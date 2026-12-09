# Caso C — FS-C08: integridad de aceptación y localización del arranque (08-12-2026)

Base exacta: 03aad028d2e1b8977f735577d485f242305d3b1b. Rama oficial postprimeravance/caso-c-contraccion. No se modificaron casos, mallas, BC, propiedades, K, Gamma, tolerancias o resultados históricos. No se ejecutó CFD ni wmake.

## Correcciones nativas
- El predictor de gas y el de presión admitían gasSource volumétrico, pero postSolve solo contabilizaba fronteras y la energía no tenía un presupuesto para ese aporte. Rechazar fuente no nula/no finita en ambos ensamblajes; se mantiene venteo por caras. Fuentes físicas futuras requieren balance conjunto de masa y energía.
- Reducir con max puede ocultar NaN; la normalización térmica por Cv puede desbordar. Rechazo explícito de residuo no finito en proyección, continuidad, EOS de gas, volumen final, temperatura y energía. No se relaja ningún gate.
- postSolve clasifica velocidad de mezcla por alphaGas >=0.99, <=0.01 y resto; registra conteo, volumen, RMS ponderado por volumen, máximo, celda y T/p/inventarios de extremos. Grupo vacío count=0/maxCell=-1. No representa velocidades independientes por fase ni umbral de transporte.

## Evidencia previa y decisión
Lote 12, dt fijo 1/0.5/0.25/0.125 us, Umax 75.278332/65.608821/36.642851/12.822502 m/s, pMax 207.815914/176.681719/141.862471/115.526940 kPa. Cociente Umax grueso/fino ~5.87; no hay independencia temporal. No se dispone de logs nativos crudos en el chat; son máximos reportados y no velocidad del metal necesariamente. No ampliar horizonte ni repetir lote histórico por defecto.

## Reentrada científica
Recuperar logs existentes y comparar tiempos comunes 1,2,3,4,5 us; FORCE_SPLIT, FRESH_MOMENTUM_DEFECT, MASS_BUDGET, extremos e inventarios. No inferir causalidad del momento congelado sin esos datos. La instrumentación nueva solo se observará en una ejecución aislada del candidato previa compilación y autorización del entorno. Cierre CHT requiere energía del molde y flujos interfaciales de ambas regiones, trabajo y cinética coherentes. Calibración CE/S/JMatPro pendiente. Rama histórica y PR #79 conservados. Estado: candidato C++ sin build nativo nuevo.

## Segundo paquete: flujo advectivo de energía con donante FV real
- El predictor llamaba u_l(T) incondicionalmente en cada celda, incluso gas sin flujo metálico. Ahora solo se exige temperatura de donante líquido si el flujo de masa líquido firmado sale de esa celda; la energía del inventario metálico real permanece evaluada sin umbral. Si existe transferencia desde una celda sin metal previo, sigue exigiéndose T actual válida.
- En frontera se usa exactamente el flujo de continuidad: q<0 toma T de entrada; q>0 toma energía del donante interior con el modo temporal seleccionado; q=0 no consulta propiedades. Se elimina SMALL como filtro de transferencia energética. Se conserva el sentido de flujo y no se inventan temperaturas o propiedades.
- Se cachean por separado los flujos advectivos de líquido/gas del operador FV, y postSolve usa dichos flujos en vez de reconstruirlos con T de frontera posterior. No se modifica el término de trabajo mecánico ni se duplica calor latente.
- Estas son modificaciones de transporte energético nativo; no equivalen a cierre global CHT o independencia temporal. Compilación Foundation14 y comparación con el baseline de 5 us pendientes. No se autorizó ampliar horizonte.