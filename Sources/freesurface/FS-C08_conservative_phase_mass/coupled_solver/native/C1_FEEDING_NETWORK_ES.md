# C1 pressure-limited feeding network

Independent reduced FV model of feeding through a progressively impermeable mushy neck. It solves a pressure complementarity problem, not just an imposed flux: p >= declared floor, unmet volumetric demand >= 0, their complementary product is zero. Internal face transfers are equal and opposite; reservoir inflow + unmet demand = total imposed intrinsic shrinkage demand. Exact zero conductance disconnects the graph; a closed component has no assigned absolute pressure. No fictitious liquid supply, gas, permeability floor or porosity creation.

Darcy resistance in series uses area, path length, dynamic viscosity and permeability supplied explicitly. The pressure floor is a scenario parameter, NOT a calibrated nucleation/cavitation threshold. This small dense reference excludes inertia, storage, gas, capillarity and expansion and does not implement the native gas-only vent as a metal inlet. Next native work must derive conductance and inventory rates from the same discrete operator, not map the deficit directly to a cavity.

Run `python3 Analysis/analysis_tools/fs_c08_feeding_network.py --out /new/path` or supply `--config` with demand, edges, reservoirs, p_floor and dt. Example sweep and unit tests use synthetic coefficients, no calibration or CFD.

## Inventario con densidad variable

`fs_c08_feeding_inventory.py` reformula la misma ecuación en kg/s. Para mantener volumen metálico anterior m0*v0 a temperatura final (v1), exige alimentación másica m0*(v0-v1)/(v1*dt). Cada flujo de cara se conserva en masa y cada celda usa su propio v1 para convertir déficit másico en déficit volumétrico. La expansión se rechaza, no se recorta. Una comprobación independiente del máximo donante líquido de tiempo n distingue capacidad cuasiestacionaria y paso explícito realizable. Las cinco pruebas con B14 utilizan las tablas versionadas y conductancias de cuello sintéticas; no determinan permeabilidad ni presión de cavitación reales. El déficit no se convierte en gas ni porosidad.

## Datos de topología desde estados nativos aceptados

El candidato `FS_C08_FeedingSnapshot.H` exporta células y caras, masas de fase anteriores/finales, densidades, Gamma*dt, T, p y flujos líquidos reales, solo en estados guardados después de las puertas existentes. Se activa en casos nuevos mediante `feedingTopologyDiagnostics on`; no se modifican resultados históricos. `fs_c08_feeding_topology.py` verifica esquema/completitud, hashes, componentes positivos y sensibilidad de umbral, transiciones por solape de celdas, balances locales y transferencias a través de límites de soporte. Exporta CSV y VTP; la cubeta -1 conserva celdas sin soporte líquido bajo el criterio, nunca elimina masa. Conectividad geométrica no implica movilidad hidráulica ni reserva de alimentación. Compilación/ejecución nativa de este exportador pendientes; no iniciar CFD desde GitHub.
