# D5 — fixed-density fluid source candidate

## Discrete contract
Reaction occurs once per time step from old-time temperature and persistent phase state, yielding nonnegative reaction-only heat Q_i [J/kg]. The same frozen reacted old state is transported again for each PIMPLE correction using the current signed internal mass flux. For each transported scalar x (including eight moments and independent gamma/eutectic mass fractions):

(m_i+dt*out_i)x_i^{n+1} - dt sum_j(in_{ji} x_j^{n+1}) = m_i x_i^{reacted}

The graph is closed, mass-balanced cell by cell, fixed volume/rho, CFL <= 0.8. Positive Gauss-Seidel weights, 64 sweeps and a scaled residual check. The sensible-energy equation must use Euler and Gauss upwind with the same rho/phi. Its source is rho*Q_i/dt; subtracting the independently advected latent inventory L*f from sensible energy then cancels the reaction source exactly in the common transport operator (up to solver residual). Thermal diffusion, pressure work and kinetic energy remain native solver terms; the graph's eleventh entry is a diagnostic conserved scalar, not a replacement energy solver. The source does not recalculate phase from mixed moments.

The porosity sink is -rho*Cu*(1-alpha)^2/(alpha^3+epsilon)*U, alpha=1-fGamma-fEutectic (bounded only for drag roundoff); Cu [1/s], epsilon dimensionless. Native fluid owns gravity/pressure; no duplicate buoyancy. This is an effective co-moving suspension closure, not a validated dendritic slip/permeability model; lagged phase for momentum and the PIMPLE flux chronology require native checks. Strong continuity gate may reject intermediate predictor flux: do not loosen it to get green; move the update to a pressure-corrected stage if needed.

## Reproducible local regression
C++14 (same language generation as F14 wmake): g++ -std=c++14 -O2 -Wall -Wextra -Werror -pedantic test_fluidTransport.cpp -o /tmp/d5transport && /tmp/d5transport. PASS in Linux container. Graph mixing with heterogeneous masses and reversed flow; eleven extensive inventories, equal-temperature mixing, matched sensible/total energy, repeated PIMPLE input idempotence, 14,000 no-flow steps matching original D1 (max phase difference 1.44328993201e-15), seven invalid inputs rejected, algebraic drag dissipative. New graph counterexample yields 9770.33460478 J/kg false latent if mixed M3 directly reconstructed. This differs from prior 50/50 parcel example. No native fluid solve.

## Native candidate contract
caseDFluidRecalescence.C is an uncompiled candidate against actual F14 fluid/thermophysicalPredictor, fvmDdt/fvmDiv and fvModel interfaces. Ten MUST_READ/AUTO_WRITE fields named model:gammaM0..3, eutecticM0..3, fGamma, fEutectic; alpha1 and latentRate are derived. Require fixed density, stationary serial closed domain, no coupled mass patches, no dynamic mesh, no second latent source, sensible thermodynamic properties, Euler and Gauss upwind, documented Cu and epsilon. No physical default parameters. Repeat outer corrections from previous-time snapshot, actual rho/phi; do not use until native compile, isolated fluid benchmark, pressure-flux timing, momentum/energy conservation, restart and negative gates pass. A/B/C and existing D0/D1 sources unchanged.

## Analytic transport convergence control

`test_d5_transport_convergence.cpp` compares a transported sinusoidal phase inventory to the exact semidiscrete periodic-upwind solution at fixed mesh and to continuum advection under coupled mesh/time refinement. Constant-temperature two-population mixtures above equilibrium have no reaction; all steps must preserve phase mass, sensible-minus-latent inventory and temperature. The resulting CSV separates backward Euler time error from upwind spatial diffusion. It is a verification of the transport kernel only, not native CFD, material calibration or mesh independence of QuickCup.

## Active reaction/advection benchmark

`test_d5_active_coupling.cpp` advances both kinetic inventories and sensible-minus-latent enthalpy on a closed periodic graph with external extraction. The moving material reference uses the stationary D1 kernel at two finer time steps and integer-cell characteristic shifts, independently of the graph transport. It records phase and T errors, reaction/enthalpy inventory residuals, fixed-position temperature, backward first/second derivatives (0.5 s sampling), and a cooling-only control. Windows are synthetic, not assignments of TAS or experimental phase events. No production solver changes or native execution. Exact CI is required before acceptance.

## Native coupled fixture candidate

`coupled` deliberately starts both populations below equilibrium with heterogeneous moments and nonzero circulation. The native audit must prove both reactions and actual energy-assembly mass flux occurred concurrently, not merely in separate runs or at different times. `coupled-restart` compares T and all ten persistent scalar fields with uninterrupted output. The existing zero-flow thermal energy gate is not reused to claim full energy closure in flowing metal (pressure and kinetic work remain to audit). WSL execution only, exact CI pending.

## Closed flowing-metal/mold synthetic reference

The ring fixture uses prescribed balanced mass flux and explicit conservative thermal exchange with a stationary mold. It is not a momentum solver. `d5_cht_flow_reference.cpp` saves phase-specific reaction energy before advection, sensible advection, conduction and contact energy on a fixed 0.5 s interval; `d1_spatial_events.py` independently checks the saved interval ledger and exports fixed-cell curves, time trajectories with tied maxima, phase crossing brackets, events and probe ranks. All quantities are synthetic; no physical thermocouple choice, native CFD or FoamLens import claim. The thermal inventory excludes mechanical work because flow is prescribed; native full energy audit remains open.

## Phase-specific latent and mechanical energy diagnostic

`gammaLatentRate` and `eutecticLatentRate` are derived from reaction increments before transport, not from mixed phase differences. Both are audited against the independent reference and their sum against latentRate. `native_energy_audit.py` records endpoint sensible enthalpy, kinetic energy, minus pressure-volume, and negative latent inventories for the closed adiabatic rhoConst fixture. Foundation14 fluid thermophysicalPredictor (blob c71e3e95000317f0a08468ca33020a415a9d63de) includes explicit kinetic and pressure terms; final saved U/p may differ from the assembly values. This is a diagnostic, not a full discrete assembly closure or native acceptance. No new CFD authorized.

## Matched-coordinate CHT sensitivity

Three physical positions are interpolated inside cell-centre support only; all variants retain the same 0.5 s clock. The interpolated thermal budget is independently checked, and RMS phase/temperature differences, event magnitudes/times and censored last-liquid brackets are exported. Thirteen synthetic one-factor variants vary nuclei sites, activation barrier and growth independently by factors 0.5/2, for each of the two phases, without changing the geometry, flow, heat capacities or latent heat. This is sensitivity, not an identifiable or calibrated material model.

## Native spatial instrumentation adapter

`d1_native_spatial.py --case CASE --config CONFIG.json --out FRESH_EXTERNAL_DIRECTORY` reuses `tools/thermal_probe_native.py` for static metal-only C/V geometry and fixed probes. The JSON must declare `model_name`, `phase_capacities`, mass basis, derived `model:alpha1`, explicit native states or schedule, mapping radius, and candidate support. All analyzed saved states must contain T, fGamma, fEutectic, alpha1 and three source fields; start at the first complete saved state if the initial directory lacks derived source fields. Actual mesh provenance and C/V ordering remain operator requirements. A sampled source is instantaneous and cannot be integrated through unsaved solver steps; no native event causal certificate is inferred from coincident saved positive rate and source. No CFD or physical placement.

## Separated refinement after sensitivity finding

The `refine` mode holds dt=.003125 s for 8/16/32/64 cells and holds 16 cells for dt=.0125/.00625/.003125/.0015625 s. The common 16-cell .003125 case is reused. All three physical probes are compared against the finest discrete comparator separately, including event amplitudes and phase timing. No threshold-based closure or claim of asymptotic convergence is made. The preceding measured mesh/time differences exceed the explored parameter effects; do not calibrate them away.

## Native flowing CHT fixture candidate

`fluid_cht_flow_fixture.py` extends the zero-flow fixture to 4+4 cells with initial circulation and heterogeneous two-phase moments. The isolated WSL runner adds two cases (uninterrupted and restart), checks the actual assembly flux and phase heat every saved solver step, verifies mold sensible gain, records combined endpoint energy, compares T/p/U and ten persistent metal fields. The contact is thermally coupled and mass impermeable. Direct assembled interface heat flux and mechanical work closure remain unverified; a static fixture is not a native solve. D5 remains open.
