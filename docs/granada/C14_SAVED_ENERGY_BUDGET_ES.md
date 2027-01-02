# C14 — balance energético a partir de reducciones nativas archivadas

Este análisis conserva la física de las corridas. Usa H=integral(rho*h), flujo saliente Q y diagnóstico latente L=integral(rho*L*(-ddt(alphaL))). R=H(t)-H(0)+integral(Q)-integral(L). Integración por trapecios sobre reloj guardado, sin interpolar, sin corregir muestra inicial. No es el cierre discreto de energía del solver: se omite historia subpaso, otros términos y fuente nativa exacta.

Resultados independientes preliminares del 02-01-2027, 2001 tiempos por corrida, 0–200 s:

| Caso | Q J | L J | Delta H J | R J |
|---|---:|---:|---:|---:|
| A fijo |147733.198545|74714.648523|-73184.6|-166.049978|
| B fijo |149329.478885|74802.855766|-74708.7|-182.076881|
| B adaptativo limitado |149319.732010|74881.397969|-74684.3|-245.965959|

En A/B fijos el residual cambia poco entre 10 y 200 s. El flujo guardado a t=0 es cero, seguido de kW a 0.1 s: la cuadratura inicial es una hipótesis verificable, no una corrección autorizada. El script conserva residual original, deriva posterior al primer intervalo, partición molde/superficie, componentes advectivo/conductivo y sensibilidad de cuadratura. No se infiere causa raíz única ni independencia de malla. El workflow reproduce las tres campañas y B sin tope de paso, pendientes de CI al publicar.
