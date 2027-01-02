# C1 pressure-limited feeding network

Independent reduced FV model of feeding through a progressively impermeable mushy neck. It solves a pressure complementarity problem, not just an imposed flux: p >= declared floor, unmet volumetric demand >= 0, their complementary product is zero. Internal face transfers are equal and opposite; reservoir inflow + unmet demand = total imposed intrinsic shrinkage demand. Exact zero conductance disconnects the graph; a closed component has no assigned absolute pressure. No fictitious liquid supply, gas, permeability floor or porosity creation.

Darcy resistance in series uses area, path length, dynamic viscosity and permeability supplied explicitly. The pressure floor is a scenario parameter, NOT a calibrated nucleation/cavitation threshold. This small dense reference excludes inertia, storage, gas, capillarity and expansion and does not implement the native gas-only vent as a metal inlet. Next native work must derive conductance and inventory rates from the same discrete operator, not map the deficit directly to a cavity.

Run `python3 Analysis/analysis_tools/fs_c08_feeding_network.py --out /new/path` or supply `--config` with demand, edges, reservoirs, p_floor and dt. Example sweep and unit tests use synthetic coefficients, no calibration or CFD.
