# C14 — balance energético a partir de reducciones nativas archivadas

Este análisis conserva la física de las corridas. Usa H=integral(rho*h), flujo saliente Q y diagnóstico latente L=integral(rho*L*(-ddt(alphaL))). R=H(t)-H(0)+integral(Q)-integral(L). Integración por trapecios sobre reloj guardado, sin interpolar, sin corregir muestra inicial. No es el cierre discreto de energía del solver: se omite historia subpaso, otros términos y fuente nativa exacta.

Resultados independientes preliminares del 02-01-2027, 2001 tiempos por corrida, 0–200 s:

| Caso | Q J | L J | Delta H J | R J |
|---|---:|---:|---:|---:|
| A fijo |147733.198545|74714.648523|-73184.6|-166.049978|
| B fijo |149329.478885|74802.855766|-74708.7|-182.076881|
| B adaptativo limitado |149319.732010|74881.397969|-74684.3|-245.965959|

En A/B fijos el residual cambia poco entre 10 y 200 s. El flujo guardado a t=0 es cero, seguido de kW a 0.1 s: la cuadratura inicial es una hipótesis verificable, no una corrección autorizada. El script conserva residual original, deriva posterior al primer intervalo, partición molde/superficie, componentes advectivo/conductivo y sensibilidad de cuadratura. No se infiere causa raíz única ni independencia de malla. El workflow reproduce las tres campañas y B sin tope de paso, pendientes de CI al publicar.

## Reproducción CI completa

[Run 53284095517](https://github.com/michels-lab/MasterProject/actions/runs/53284095517) aprobó 4/4 jobs, tres tests en cada uno, con 2001 tiempos por campaña. JSON por corrida en `reports/c14-energy/`, incluye SHA de cada reducción y artefacto.

| Caso | R(0.1 s), J | R(200 s), J | R(200)-R(0.1), J |
|---|---:|---:|---:|
| B-fixed | -178.111 | -182.077 | -3.966 |
| A-fixed | -165.605 | -166.050 | -0.445 |
| B-adaptive-uncapped | -177.594 | -249.144 | -71.550 |
| B-adaptive-capped | -177.603 | -245.966 | -68.363 |

La deriva posterior a 0.1 s es muy pequeña en los fijos y mayor en adaptativos B. Es una propiedad de los diagnósticos muestreados, no prueba de conservación del integrador. El cambio de cuadratura al seleccionar cada décima muestra (1 s) aumenta la discrepancia: la historia de subpaso es necesaria para cierre discreto. No se elimina el intervalo inicial ni se inventa flujo t=0. No se cambian los hitos.

## Contraste 2D/3D y formulaciones B14/C14

Se normalizan inventarios por volumen metálico nativo registrado por `volFieldValue`, comprobando identidad H/L/alpha; no se extrapola el modelo 2D a masa de la pieza real. C14 2D fijo: alphaL media a 200 s 0.1765152, Q=28911.1330045 J, L=20539.9543279 J, R=-33.0213234 J. C14 2D MPI adaptativo: alphaL=0.1770574, Q=28908.8501035 J, L=20537.0173824 J, R=-39.8672789 J. B14 2D fijo: alphaL=0.1828724, Q=29033.0452395 J, L=20594.1241691 J, R=1622.6210704 J. Las tres campañas tienen volumen nativo 1.6e-5 m3; C14 3D A/B registran volumen y área diferentes y alphaL cero a 200 s. No atribuir exclusivamente a dimensionalidad sin revisar área/volumen y BC. No confundir discrepancia de presupuesto sensible/latente con error discreto: B14 usa icoTabulated rho(T), C14 rhoConst 6820 kg/m3, beta de fvModels también distinto. Las reducciones H y L tienen mismo nombre pero no implican idéntico balance físico en densidad variable; presión, cinética, continuidad e inventario latente requieren auditoría separada. El workflow amplía a las diez corridas completas archivadas; CI pendiente en este commit.
