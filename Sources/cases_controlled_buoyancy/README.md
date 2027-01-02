> **27-11-2026 — Estado vigente:** campaña laptop adaptativa 6/8 calculadas y publicadas, 0 recuperaciones 2D pendientes, 2 variantes A fallidas; A 8/10=80% y B 2/7=29% hitos, no validación física. FS-C08 lote 12: 75/75 pasos de arranque. La campaña fija del laboratorio permanece separada. [Historia científica](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Estado vigente](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json). Los estados anteriores son históricos.

> **24-11-2026 | ESTADO VIGENTE — SINCRONIZACIÓN MAESTRÍA:** Campaña histórica 26/26 corridas completas, sin perfiles faltantes. C14 verificado, referencia para contrastar A y B. C15/C16 no se declaran ejecutados. Nueva comparación 2D/B: 404 métricas de estaciones comunes en 101 tiempos; no equivale a independencia de malla. [Registro integrado](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/MAESTRIA_ESTADO_INTEGRADO_20261124_ES.md).

# Controlled Buoyancy Comparison Cases

This directory contains the **clean, controlled B/C comparison series** for the QuickCup solidification study.

Historical development cases remain under `Sources/cases_buoyancy/` and must not be overwritten.

## Purpose

The historical B/C series was found to contain additional differences unrelated to the intended buoyancy comparison, notably:

- historical B2–B5: `metalTop h = 10 W/(m²·K)`
- historical C2–C5: `metalTop h = 50 W/(m²·K)`
- different `startFrom` settings

This controlled series removes those confounding differences.

## Controlled case matrix

| Pair | Purpose | Root numerical setting |
|---|---|---|
| `B3_reference` / `C3_reference` | Reference configuration | `nOuterCorrectors 2` |
| `B4_energy2` / `C4_energy2` | Energy-corrector sensitivity | `nOuterCorrectors 2`, `nEnergyCorrectors 2` |
| `B5_outer3` / `C5_outer3` | Outer-corrector sensitivity | `nOuterCorrectors 3` |

Common root settings include:

```text
nCorrectors              2;
nNonOrthogonalCorrectors 1;
```

## Common settings across B and C

Within each controlled pair, the following are intentionally identical:

- geometry and mesh
- initial temperature
- initial velocity and pressure fields
- `phaseChangeSource:alpha1 = 1.0`
- phase-change parameters
- metal/mold interface
- mold properties
- timestep and write controls
- gravity
- laminar/momentum configuration
- numerical experiment corresponding to the 3/4/5 pair

### Common top boundary

Both branches use:

```text
metalTop
{
    type            externalWallHeatFluxTemperature;
    h               uniform 10;
    Ta              constant 300;
    value           $internalField;
    emissivity      0.3;
}
```

Therefore the controlled convection coefficient is:

`h = 10 W/(m²·K)`

### Common run start

All controlled cases use:

```text
startFrom       startTime;
startTime       0;
```

Cases should be run from a clean state.

## B formulation — temperature-dependent density

The B branch uses:

```text
equationOfState icoTabulated;
```

with temperature-dependent density.

The tabulated material definition includes:

```text
T0   1473;
rho0 6820;
```

and in `constant/metal/fvModels`:

```text
beta 0;
```

This disables the explicit Boussinesq contribution inside `solidificationMeltingSource`.

## C formulation — constant density + Boussinesq source

The C branch uses:

```text
equationOfState rhoConst;
rho             6820;
```

and:

```text
beta            1.13e-04;
rhoRef          6820;
```

Thus the controlled C reference density is **6820 kg/m³** in both the equation of state and the buoyancy source.

## Pairwise SHA validation

After creating the controlled series, every pair was audited by Git blob SHA.

For:

- `B3_reference ↔ C3_reference`
- `B4_energy2 ↔ C4_energy2`
- `B5_outer3 ↔ C5_outer3`

the **only differing tracked input files** are:

```text
constant/metal/fvModels
constant/metal/materials/castIron
```

Those two differences are intentional and define the alternative buoyancy formulations.

If any additional input file differs in a future revision, that difference must be reviewed before interpreting B-vs-C results as a controlled comparison.


## Current run status

| Pair | Run status | Log status | Analysis |
|---|---|---|---|
| `B3_reference` / `C3_reference` | Completed to 10 s | Solver logs + central probes committed to Git | Solver and central thermal/phase comparison complete; velocity-field comparison pending |
| `B4_energy2` / `C4_energy2` | Completed to 10 s | Solver logs + central probes committed to Git | Solver and central thermal/phase comparison complete |
| `B5_outer3` / `C5_outer3` | Completed to 10 s | Solver logs + central probes committed to Git | Solver and central thermal/phase comparison complete |

The B3/C3 controlled logs were committed in Git commit `d6c307c8`.

## Recommended run order

Run:

```text
B3_reference
C3_reference

B4_energy2
C4_energy2

B5_outer3
C5_outer3
```

For each fresh simulation:

```bash
./Allclean
./Allrun
```


### B3/C3 reference-run solver metrics

The committed `log.foamMultiRun` files were parsed over the complete 0–10 s run (10,000 steps, `deltaT = 0.001 s`).

| Metric | B3_reference | C3_reference |
|---|---:|---:|
| End time | 10 s | 10 s |
| Time steps | 10,000 | 10,000 |
| Peak metal Courant number | 0.175912 at 0.283 s | 0.0700709 at 2.510 s |
| Last reported metal Co max | 0.0606638 | 0.0241928 |
| Final cumulative continuity | 1.66260e-4 | 1.78349e-4 |
| Final `h` residual | 8.73216e-11 | 2.46231e-11 |
| Final `e` residual | 3.73694e-10 | 3.76994e-10 |
| Final `p_rgh` residual | 3.88108e-8 | 2.68792e-8 |
| Execution time | 249.556 s | 224.372 s |
| Clock time | 258 s | 225 s |
| Fatal errors | 0 | 0 |
| Warnings | 0 | 0 |

Both reference cases completed normally. The central `T(t)` and `phaseChangeSource:alpha1(t)` probe histories have now also been reviewed; the solver metrics above should therefore be interpreted together with the thermal/phase results below.


## B3/C3 reference-run results

Both controlled reference cases completed successfully to **10 s** with `End`.

| Metric | B3_reference | C3_reference |
|---|---:|---:|
| Final simulated time | 10 s | 10 s |
| CPU time | 249.556 s | 224.372 s |
| Clock time | 258 s | 225 s |
| Maximum Courant number | 0.175912 | 0.0700709 |
| Final Courant number | 0.0606638 | 0.0241928 |
| Final mean Courant number | 0.0154644 | 0.00934688 |
| Final cumulative continuity error | 1.66260e-4 | 1.78349e-4 |

At the final time, both cases show strongly reduced energy residuals and pressure corrections reaching final residuals below approximately `1e-7` in the final pressure solve.

Interpretation at this stage:

- both runs are numerically stable over 0–10 s;
- B3 reaches a substantially higher Courant number than C3;
- B3 requires approximately 11% more CPU time than C3;
- continuity accumulation is of the same order in both cases.

These solver differences must not be interpreted as definitive physical superiority. Central temperature and phase fraction have now been compared, but velocity-field/profile analysis and comparison with experimental thermal curves are still required before judging which formulation better represents the physical system.


### Central thermal/phase probe comparison

The central probe is located at `(0.02 0.02 0.005) m`. Both files contain 10,001 samples from 0 to 10 s at 0.001 s spacing.

| Metric | B3_reference | C3_reference |
|---|---:|---:|
| Initial temperature | 1500 K | 1500 K |
| Initial liquid fraction | 1.000000 | 1.000000 |
| First downward crossing of liquidus, 1473 K | 6.666 s | 3.386 s |
| First departure of `alpha1` from 1 | 6.668 s | 3.388 s |
| Time to `alpha1 = 0.99` | 9.619 s | 3.654 s |
| Minimum central temperature over 0–10 s | 1467.45 K at 10 s | 1456.25 K at 4.822 s |
| Minimum central liquid fraction over 0–10 s | 0.978184 at 10 s | 0.932983 at 4.878 s |
| Final temperature at 10 s | 1467.45 K | 1461.60 K |
| Final liquid fraction at 10 s | 0.978184 | 0.954394 |

Additional controlled-pair observations:

- C3 reaches the liquidus approximately **3.280 s earlier** than B3.
- The maximum absolute central-temperature difference is approximately **33.42 K** at **4.644 s** (`B3 = 1489.92 K`, `C3 = 1456.50 K`).
- The maximum absolute central liquid-fraction difference is approximately **0.0670** at **4.878 s**.
- C3 reaches a local temperature minimum of **1456.25 K** at 4.822 s and then rises to **1461.60 K** by 10 s, a rebound of about **5.35 K**.
- C3 liquid fraction reaches **0.932983** at 4.878 s and then increases to **0.954394** by 10 s, which is direct evidence of **local remelting in the model** after the minimum liquid fraction.
- B3 also shows a smaller transient phase reversal: after first crossing 1473 K at 6.666 s, `alpha1` falls to about **0.997042** at 7.045 s, returns to **1.0** at 7.460 s, and the central temperature crosses back above 1473 K at about 7.447 s before crossing downward again near 9.069 s.
- At 10 s, B3 is **5.85 K hotter** at the center and has a liquid fraction higher by about **0.02379**.

These non-monotonic center histories must **not** be labeled physical recalescence from the probe alone. In this equilibrium enthalpy-porosity model, convection/mixing and local remelting can produce temperature rebounds. Velocity fields/profiles and experimental thermal curves are required to determine the mechanism and physical validity.


### B4/C4 energy-corrector convergence result

B4/C4 repeat the controlled B/C comparison with `nEnergyCorrectors = 2` instead of the B3/C3 reference value of 1. All four runs reached 10 s with `End`, with no `FOAM FATAL` entries or warnings.

| Metric | B3_reference | B4_energy2 | C3_reference | C4_energy2 |
|---|---:|---:|---:|---:|
| Peak metal Courant number | 0.175912 | 0.176643 | 0.0700709 | 0.0700709 |
| Final metal Co max | 0.0606638 | 0.0602696 | 0.0241928 | 0.0241928 |
| Final cumulative continuity | 1.66260e-4 | 1.67018e-4 | 1.78349e-4 | 1.78349e-4 |
| Execution time | 249.556 s | 240.667 s | 224.372 s | 225.476 s |
| Thermal solves (`h`) | 20,000 | 40,000 | 20,000 | 40,000 |
| Mold-energy solves (`e`) | 20,000 | 40,000 | 20,000 | 40,000 |

The doubled energy-corrector setting does in fact double the number of `h` and `e` solve calls. The observed wall/CPU times, however, do not scale monotonically in these single runs: B4 was about 3.6% faster than B3, while C4 was about 0.5% slower than C3. This timing variability should not be interpreted as an intrinsic performance advantage without repeated runs under controlled machine load.

Central-probe convergence is much clearer:

| Comparison | Maximum absolute ΔT | Maximum absolute Δalpha_l |
|---|---:|---:|
| B3 vs B4 | 0.19 K | 5.22e-4 |
| C3 vs C4 | 0.01 K | 1.0e-6 |
| B4 vs C4 | 33.42 K | 0.067017 |

Key event times remain essentially unchanged:

- B3 liquidus crossing: 6.666 s; B4: **6.678 s**.
- C3 liquidus crossing: 3.386 s; C4: **3.386 s**.
- B3 `alpha_l = 0.99`: 9.619 s; B4: **9.636 s**.
- C3 `alpha_l = 0.99`: 3.654 s; C4: **3.654 s**.
- C4 reproduces the C3 minimum center temperature of **1456.25 K at 4.822 s** and minimum `alpha_l = 0.932983 at 4.878 s`.
- At 10 s, B4 gives **1467.53 K** and `alpha_l = 0.978506`; C4 gives **1461.60 K** and `alpha_l = 0.954394`.

Therefore increasing `nEnergyCorrectors` from 1 to 2 produces negligible changes in the controlled central thermal/phase histories relative to the much larger B-vs-C formulation difference. The B/C separation and the C-series rebound/remelting behavior are robust to this energy-corrector change over the tested 0–10 s interval.

This does not yet establish physical validity. Velocity-field/profile analysis and experimental comparison are still required, and B5/C5 remain the planned outer-corrector convergence test.


### B4/C4 energy-corrector comparison

B4/C4 increase root `nEnergyCorrectors` from the B3/C3 reference value to **2** while preserving the controlled B/C physical formulations.

The solver logs confirm that the second energy corrector was actually executed:

| Case | `h` solves | `e` solves | `p_rgh` solves |
|---|---:|---:|---:|
| B3_reference | 20,000 | 20,000 | 40,000 |
| B4_energy2 | 40,000 | 40,000 | 40,000 |
| C3_reference | 20,000 | 20,000 | 40,000 |
| C4_energy2 | 40,000 | 40,000 | 40,000 |

Despite doubling the energy solves, the central thermal/phase solution changes only minimally.

| Comparison | Maximum | Location/time |
|---|---:|---:|
| `|T_B3 - T_B4|` | **0.19 K** | 7.456 s |
| `|alpha_B3 - alpha_B4|` | **5.22e-4** | 7.413 s |
| `|T_C3 - T_C4|` | **0.01 K** | 4.607 s |
| `|alpha_C3 - alpha_C4|` | **1e-6** | 3.819 s |

Key B4/C4 center metrics:

| Metric | B4_energy2 | C4_energy2 |
|---|---:|---:|
| First downward 1473 K crossing | 6.678 s | 3.386 s |
| First departure of `alpha1` from 1 | 6.681 s | 3.388 s |
| `alpha1 = 0.99` | 9.636 s | 3.654 s |
| Minimum center temperature | 1467.53 K at 10 s | 1456.25 K at 4.822 s |
| Minimum center liquid fraction | 0.978506 at 10 s | 0.932983 at 4.878 s |
| Final temperature at 10 s | 1467.53 K | 1461.60 K |
| Final liquid fraction at 10 s | 0.978506 | 0.954394 |

The B4/C4 controlled difference remains large: maximum central-temperature separation is **33.42 K** at 4.637 s, and maximum central liquid-fraction separation is **0.067017** at 4.878 s.

Solver-log metrics:

| Metric | B4_energy2 | C4_energy2 |
|---|---:|---:|
| Peak metal Courant number | 0.176643 | 0.0700709 |
| Final metal Co max | 0.0602696 | 0.0241928 |
| Final cumulative continuity | 1.67018e-4 | 1.78349e-4 |
| Execution time | 240.667 s | 225.476 s |
| Clock time | 248 s | 226 s |
| Fatal errors / warnings | 0 / 0 | 0 / 0 |

Interpretation: increasing `nEnergyCorrectors` from 1 to 2 does **not materially alter the controlled central thermal or phase histories**. The large B-vs-C difference therefore persists under the additional energy correction. The single-run timing values should not be treated as a clean cost benchmark because machine load and run-to-run variability were not controlled or replicated.


### B5/C5 outer-corrector convergence result

B5/C5 increase the root `nOuterCorrectors` from the B3/C3 reference value of 2 to **3**, while returning `nEnergyCorrectors` to the reference/default value. Both cases completed 10,000 time steps to 10 s with `End`, no `FOAM FATAL` entries and no warnings.

| Metric | B3_reference | B5_outer3 | C3_reference | C5_outer3 |
|---|---:|---:|---:|---:|
| Peak metal Courant number | 0.175912 | 0.175874 | 0.0700709 | 0.0700712 |
| Final metal Co max | 0.0606638 | 0.0602937 | 0.0241928 | 0.0241931 |
| Final cumulative continuity | 1.66260e-4 | 1.65205e-4 | 1.78349e-4 | 1.78172e-4 |
| Metal `h` solves | 20,000 | 30,000 | 20,000 | 30,000 |
| Mold `e` solves | 20,000 | 30,000 | 20,000 | 30,000 |
| Execution time | 249.556 s | 291.137 s | 224.372 s | 272.125 s |
| Clock time | 258 s | 298 s | 225 s | 273 s |

The third outer correction was therefore active: B5/C5 execute 30,000 metal-`h` and mold-`e` solves over the 10,000-step run, compared with 20,000 in B3/C3.

Central probe sensitivity to the extra outer corrector is very small:

| Comparison | Maximum | Time |
|---|---:|---:|
| `|T_B3 - T_B5|` | **0.22 K** | 7.443 s |
| `|alpha_B3 - alpha_B5|` | **6.48e-4** | 7.399 s |
| `|T_C3 - T_C5|` | **0.01 K** | 2.649 s |
| `|alpha_C3 - alpha_C5|` | **4e-6** | 9.607 s |

Key B5/C5 center metrics:

| Metric | B5_outer3 | C5_outer3 |
|---|---:|---:|
| First liquidus crossing, 1473 K | 6.683 s | 3.386 s |
| `alpha_l = 0.99` | 9.633 s | 3.654 s |
| Minimum center temperature | 1467.52 K at ~10 s | 1456.25 K at 4.822 s |
| Minimum `alpha_l` | 0.978433 at 10 s | 0.932984 at 4.876 s |
| Final temperature | 1467.52 K | 1461.60 K |
| Final `alpha_l` | 0.978433 | 0.954397 |

B5/C5 preserve the large controlled B-vs-C separation: maximum center-temperature difference is **33.42 K** and maximum center liquid-fraction difference is approximately **0.067016**. C5 reproduces the C-series warming/remelting behavior, while B5 preserves the much smaller B-series transient reversal.

Relative to B3/C3, B5/C5 increase single-run execution time by approximately **16.7%** for B and **21.3%** for C without materially changing the central thermal/phase solution.

### Numerical convergence conclusion for the 3/4/5 series

Across the tested controlled sequence:

- doubling `nEnergyCorrectors` from 1 to 2 changes the central solution negligibly;
- increasing `nOuterCorrectors` from 2 to 3 also changes the central solution negligibly;
- the large B-vs-C thermal/phase difference persists in B3/C3, B4/C4 and B5/C5;
- the C-series rebound/remelting behavior is reproduced under both numerical-sensitivity changes.

For the present 0–10 s controlled simulations, the **B3/C3 reference solver configuration (`nOuterCorrectors = 2`, reference/default energy correction)** is therefore the efficient numerical baseline: the more expensive B4/C4 and B5/C5 settings do not provide a material change in the monitored center solution.

This is a numerical-convergence conclusion, not a physical-validation conclusion. Velocity profiles/fields and comparison with experimental cooling curves remain necessary before selecting between the B and C physical buoyancy formulations.

## Quantities to compare

Record at minimum:

- CPU / wall-clock time
- maximum Courant number
- continuity behavior
- solver residual behavior
- central `T(t)`
- central `phaseChangeSource:alpha1(t)`
- liquidus crossing time
- solidus crossing time
- temperature rebounds together with phase-fraction behavior

The purpose of the 3/4/5 sequence is to determine whether additional energy or outer correctors materially change the physical solution or mainly increase computational cost.

## OpenFOAM horizontal line profiles

The thesis advisor requested velocity and temperature profiles extracted directly from OpenFOAM rather than ParaView.

A `sets` / `lineUniform` function object is now configured identically in all six controlled cases. It samples the `metal` region on two horizontal lines at the mid-plane `z = 0.005 m`:

- **20 mm height:** `y = 0.020 m`, corresponding to the geometric mid-height of the 40 mm metal domain.
- **30 mm height:** `y = 0.030 m`, 10 mm below the top metal surface at `y = 0.040 m`.

Both profiles span `x = 0.00025` to `0.03975 m`, remaining inside the metal and matching the first/last x-cell-center positions of the 0.5 mm mesh. Each line uses **80 uniformly distributed sample points** and `axis x`.

Fields sampled directly:

- `U(x)` — vector velocity; raw output preserves `Ux`, `Uy` and `Uz`,
- `T(x)`,
- `phaseChangeSource:alpha1(x)` — liquid fraction.

Velocity magnitude is derived from the sampled vector components as

`|U| = sqrt(Ux^2 + Uy^2 + Uz^2)`.

For this quasi-2D model, `Uz` should be negligible, but it is retained in the raw sampled vector rather than assumed to be zero.

The profiles use `writeControl writeTime`; they therefore produce spatial profiles at the case's stored output times. The configuration is post-processing only and does not alter solver physics.

**Runtime status:** complete for all six controlled cases. Each case contains 202 profile files (101 saved times × 2 heights) over 0–10 s.

 
### Verified buoyancy implementation in B and C

Source-level audit against OpenFOAM Foundation v14 shows that the B and C series do **not** represent "no buoyancy" versus "double buoyancy". They use two different, non-equivalent buoyancy mechanisms:

- **B series:** `icoTabulated` gives temperature-dependent density. Because the case uses `p_rgh`, OpenFOAM's buoyant pressure correction contributes the density-gradient term `-ghf*snGrad(rho)`. In the `solidificationMelting` model, `beta=0`, so its explicit thermal-buoyancy source is zero. Therefore B has buoyancy through the variable-density pressure formulation.
- **C series:** `rhoConst` makes the native `snGrad(rho)` buoyancy term vanish (apart from numerical roundoff), while `solidificationMelting` uses `beta=1.13e-4` and adds the explicit source `rhoRef*g*beta*deltaT`. Therefore C has buoyancy through the phase-change model source, not twice.

These two approaches are not mathematically equivalent in the present setup. In particular, the B density table is strongly non-linear. Between 1423.15 K and 1473.15 K it changes from 6900 to 6820 kg/m3, corresponding to an effective local thermal expansion coefficient of roughly 2.3e-4 1/K, about twice the constant `beta=1.13e-4 1/K` used in C. Above liquidus, between 1473.15 K and 1573.15 K, the same table corresponds to roughly 1.2e-4 1/K, much closer to C.

Also, the C source uses the `solidificationMelting` model's internal `deltaT`, which is measured relative to the phase-equilibrium relation and depends on liquid fraction, rather than simply applying a global linear `T-Tref` Boussinesq relation. This is another reason the two formulations can produce markedly different flow and thermal histories.

### B3/C3 spatial-profile interpretation

The completed horizontal profiles show that the B-vs-C difference is not explained by a simple overall velocity-magnitude difference. The flow topology and vertical thermal stratification differ materially.

Representative center-line values at x ≈ 19.75 mm:

| Time | Height | B3 Uy (m/s) | C3 Uy (m/s) | B3 T (K) | C3 T (K) |
|---|---:|---:|---:|---:|---:|
| 3.4 s | 20 mm | -0.01437 | +0.00962 | 1490.19 | 1473.18 |
| 3.4 s | 30 mm | -0.02419 | +0.00357 | 1489.63 | 1497.32 |
| 4.8 s | 20 mm | -0.01104 | +0.01821 | 1489.50 | 1456.46 |
| 4.8 s | 30 mm | -0.01492 | +0.00299 | 1485.99 | 1483.24 |
| 6.7 s | 20 mm | +0.00016 | +0.01564 | 1473.74 | 1458.17 |
| 6.7 s | 30 mm | -0.02188 | +0.00705 | 1476.39 | 1463.42 |
| 10 s | 20 mm | +0.00183 | +0.00960 | 1468.30 | 1461.75 |
| 10 s | 30 mm | -0.01908 | +0.00985 | 1470.97 | 1462.80 |

At 3.4–4.8 s the B3 center column is predominantly downward at both sampled heights, while C3 is upward at both heights. At 4.8 s C3 also shows a strong center vertical thermal stratification: approximately 1456.46 K at 20 mm versus 1483.24 K at 30 mm, while B3 is much less vertically separated (1489.50 K versus 1485.99 K).

The maximum B3/C3 vertical-velocity difference at the sampled positions reaches approximately 0.0293 m/s at 4.8 s on the 20-mm line and approximately 0.0295 m/s at 6.7 s on the 30-mm line. At 4.8 s the maximum temperature separation on the 20-mm profile is approximately 33.05 K.

The C-series therefore redistributes momentum and heat very differently in space. The larger B-series global Courant number must not be interpreted as uniformly stronger or more thermally effective convection at the center. B3 exhibits stronger upper-layer/downward velocities at several sampled times, whereas C3 develops a persistent upward center flow and, during the early phase-change interval, substantially stronger vertical thermal stratification.

Spatial numerical sensitivity is also small relative to the B-vs-C formulation difference. C3/C4/C5 profiles are nearly identical at the checked times. B4/B5 show small but measurable spatial changes relative to B3 (up to roughly 0.6–0.7 K in temperature and ~0.0015 m/s in Uy at the checked locations/times), without changing the qualitative circulation pattern or the B-vs-C conclusion.

These profiles support a transport-based explanation for the earlier C-series center cooling/phase change, but they do not by themselves establish that either buoyancy formulation is physically correct. Experimental cooling curves and, ideally, comparison of full velocity/temperature fields are still required.

## Versioned simulation logs

Simulation and runtime logs are intentionally **not ignored** in this repository.

Logs are treated as part of the numerical/scientific record because they can preserve evidence such as:

- successful or failed solver completion,
- Courant-number evolution,
- solver residuals,
- continuity behavior,
- iteration history,
- warnings and runtime diagnostics,
- CPU and wall-clock timing.

This policy applies generally to OpenFOAM and project runtime logs, not only to `log.foamMultiRun`.

Large generated solution fields, calculated time directories, meshes, post-processing output, media and temporary build artifacts remain ignored unless deliberately selected for versioning.

Editor-specific temporary logs such as `.vscode/*.log` may remain ignored because they are not part of the simulation record.

After completing a controlled run, relevant logs should be committed so the numerical history can be audited later.


## Maintenance rule

This README is a **living description of the current controlled model**.

Whenever a relevant change is made to the controlled series — including physics, material properties, boundary conditions, solver settings, mesh, timestep controls, probes, post-processing, case naming, or comparison methodology — both of the following must be updated:

1. `PROJECT_AUDIT_LOG.md`  
   Records the chronological change, reason, evidence, impact and status.

2. `Sources/cases_controlled_buoyancy/README.md`  
   Records the **current accepted configuration and workflow** after the change.

The Audit Log preserves history. This README describes the current state.

No model change should be treated as part of the controlled thesis configuration until both documents reflect it.


### Advisor-change audit — resolved

The temporary advisor-session edits that had entered B3 and C5 were isolated and then removed from the historical reference cases. B3 and C5 now again match their intended controlled-series configurations. The current accepted sequence is documented below.

### V6 and V7 controlled tests

The final controlled sequence is:

- **B6_adaptiveDt / C6_adaptiveDt** — clean V5 base with `adjustTimeStep yes` as the only intended numerical change. They keep `nOuterCorrectors 3`, initial `deltaT=0.001 s`, `maxCo=0.25`, and `maxDeltaT=0.1 s`.
- **B7_outer4 / C7_outer4** — clean V5 base with `nOuterCorrectors 4` as the only intended numerical change. They retain fixed `deltaT=0.001 s` with `adjustTimeStep no`.

The B/C physical formulations remain unchanged:
- B: `icoTabulated`, `beta=0`.
- C: `rhoConst=6820`, `beta=1.13e-04`.

This keeps V6 as a time-step-sensitivity test and V7 as an outer-corrector-sensitivity test, one numerical variable at a time.

### Standard foamLog post-processing

For V3 through V7, `Allrun` now executes `foamLog log.foamMultiRun` automatically after `foamMultiRun`. The resulting case-level `logs/` directory is considered standard derived post-processing data and is intentionally tracked in Git when generated.

Typical series include Courant number, continuity errors, solver initial/final residuals, iteration counts, execution/clock time, and density/enthalpy/pressure diagnostics when present in the solver log.

`Allclean` explicitly removes `logs/` so a clean rerun cannot accidentally mix parsed diagnostics from different runs.


### C5 parsed logs regeneration note

The previously restored historical `C5_outer3/logs/` directory was removed from the repository. C5 parsed diagnostics must now be regenerated directly from the tracked `C5_outer3/log.foamMultiRun` with `foamLog log.foamMultiRun`, matching the standardized post-processing workflow used for the other controlled cases.


### Vertical centerline profiles

A second sampling function object, `verticalProfiles`, is now present in every controlled V3–V7 case.

It adds:

- `line_x20mm`
- `x = 0.020 m`
- `z = 0.005 m`
- `y = 0.00025 → 0.03975 m`
- 80 uniformly distributed points
- `axis y`

The sampled fields are identical to the horizontal profiles:

- `U`
- `T`
- `phaseChangeSource:alpha1`

The purpose is to resolve transport **along the gravity direction** and through the geometric center/probe location. The existing horizontal lines show how quantities vary from left to right at fixed heights; the vertical centerline shows how `Uy`, temperature and liquid fraction vary from the bottom to the top of the metal.

This is a post-processing-only addition. It does not change the mesh, material properties, boundary conditions, phase-change model, timestep, or solver settings.


### Full solidification diagnostics package

All controlled V3–V7 cases now include a common OpenFOAM Foundation v14 post-processing package in `system/researchDiagnostics`.

The package is post-processing only and does not change the governing equations or physical/numerical settings.

#### Raw fields added to the central probe

The center probe at `(0.020 0.020 0.005) m` now records every timestep:

- `U`
- `T`
- `p_rgh`
- `rho`
- `phaseChangeSource:alpha1`

#### Flow structure

Generated at case write times:

- `vorticity`
- `flowType`
- `magSqrDevGradU`

#### Thermal-gradient diagnostics

- `gradT = grad(T)`
- `magGradT = |grad(T)|`
- `dTdt = dT/dt`
- `coolingRate = -dT/dt`

Positive `coolingRate` means local cooling; negative values mean local heating.

#### Density-gradient / buoyancy diagnostics

- `gradRho = grad(rho)`
- `magGradRho = |grad(rho)|`

This is especially useful for contrasting the B and C buoyancy formulations. The B family uses temperature-dependent density, whereas the C family uses constant `rho`; therefore `gradRho` is expected to carry physical information in B and be approximately zero in C.

#### Phase-change rates

- `dAlphaLdt = d(alpha_l)/dt`
- `solidificationRate = -dAlphaLdt`

Sign convention:

- `solidificationRate > 0`: local solidification
- `solidificationRate < 0`: local remelting

OpenFOAM's `solidificationMeltingSource` explicitly stores the old-time liquid-fraction field, allowing the runtime `ddt` function object to evaluate the derivative.

#### Latent-heat release/absorption

All V3–V7 cases use:

`L = 2.286e5 J/kg`

A native v14 uniform field named `latentHeat` is created with the correct `J/kg` dimensions, and the package evaluates:

`latentHeatRateVol = rho * L * solidificationRate`

with dimensions `W/m3`.

Sign convention:

- positive: latent-heat release during solidification
- negative: latent-heat absorption during local remelting

The corresponding domain integral `metalLatentHeatPower` is written in watts.

#### Spatial Courant number

The native v14 `CourantNo` function object generates:

- `CoCell`

A `metalMaxCourant` summary also records the maximum value and its location at every write time.

#### Integrated / summary diagnostics

The package additionally writes:

- `metalMeanLiquidFraction`
- `metalSensibleEnthalpy`
- `metalMeanCoolingRate`
- `metalMeanSolidificationRate`
- `metalLatentHeatPower`
- `metalMaxCourant` with location
- `metalMaxThermalGradient` with location
- `metalMaxDensityGradient` with location
- advective, conductive and total energy powers across `metalTop`, `metal_to_mold`, and their combined boundary set

#### Spatial profiles

Both horizontal profiles and the vertical centerline now sample:

- `U`
- `T`
- `p_rgh`
- `rho`
- liquid fraction
- `vorticity`
- `flowType`
- `magSqrDevGradU`
- `gradT`, `magGradT`
- `dTdt`, `coolingRate`
- `gradRho`, `magGradRho`
- `dAlphaLdt`, `solidificationRate`
- `latentHeatRateVol`
- `CoCell`

#### Important runtime limitation

The OpenFOAM v14 `ddt` function object is **not supported by `foamPostProcess`**. Therefore `dTdt`, `dAlphaLdt`, `coolingRate`, `solidificationRate`, and `latentHeatRateVol` must be generated during a solver run.

For already completed runs, equivalent temporal derivatives can still be estimated later from stored probe/profile data, but they are not identical to the native runtime `fvc::ddt` evaluation.



---

## Final V3–V7 rerun — numerical audit (2026-09-26)

The current versioned solver-log dataset now covers all controlled V3–V7 cases. The latest rerun should be used for numerical-cost and coupling comparisons; older execution-time tables above are retained as historical records of earlier runs and should not be mixed with the final rerun timing values.

| Case | Root test | Steps | Execution (s) | Max Co | Median coupling R | R > 1 |
|---|---|---:|---:|---:|---:|---:|
| B3_reference | outer=2 | 10000 | 202.005 | 0.175912 | 0.605438 | 2.62% |
| C3_reference | outer=2 | 10000 | 196.543 | 0.0700709 | 0.812747 | 10.08% |
| B4_energy2 | energy correctors=2 | 10000 | 250.984 | 0.176643 | 0.604283 | 2.92% |
| C4_energy2 | energy correctors=2 | 10000 | 220.093 | 0.0700709 | 0.813191 | 10.62% |
| B5_outer3 | outer=3 | 10000 | 282.222 | 0.175874 | 0.597503 | 3.62% |
| C5_outer3 | outer=3 | 10000 | 273.060 | 0.0700712 | 0.800997 | 8.22% |
| B6_adaptiveDt | outer=3 + adaptive dt | 2810 | 80.778 | 0.287759 | 0.374538 | 1.59% |
| C6_adaptiveDt | outer=3 + adaptive dt | 1584 | 47.336 | 0.287049 | 0.794831 | 7.58% |
| B7_outer4 | outer=4 | 10000 | 381.367 | 0.175849 | 0.603163 | 2.96% |
| C7_outer4 | outer=4 | 10000 | 365.418 | 0.0700710 | 0.808822 | 10.65% |

For this table, `R` is calculated from `p_rgh` Initial residuals after excluding startup (`t >= 0.1 s`):

`R = last Initial residual / first Initial residual`.

Key numerical conclusions from the final rerun:

- The last linear `p_rgh` solve converges to approximately `1e-7` or below in all cases; the open numerical question is outer/nonlinear coupling, not failure of the pressure linear solve.
- Increasing outer correctors 2→3 gives only a small change in median R; outer4 is not monotonically better than outer3.
- Outer4 increases execution time by about 86–89% relative to outer2 in the final rerun without a proportional coupling improvement.
- The adaptive-timestep V6 cases reduce runtime strongly relative to V5: ~3.49× faster for B and ~5.77× faster for C.
- V6 reaches transient Co maxima near 0.287 even though `maxCo=0.25`; OpenFOAM v14 uses the observed Co to choose the following timestep, so `maxCo` is a timestep-control target rather than a strict instantaneous clamp.
- V6 also shows larger final cumulative continuity values than V5; this and the physical histories must be checked before selecting adaptive timestep as the accepted production setup.

The next decision should therefore be based on **physical equivalence/sensitivity** (temperature, liquid fraction, velocity topology, phase-change rates, gradients, latent-heat and energy diagnostics), not on runtime alone.


## Final V3–V7 numerical audit (2026-09-26)

The final synchronized run logs confirm a strong computational-cost increase with additional outer correctors but only small changes in typical pressure-coupling reduction.

| Case | Steps | Median coupling R | R > 1 | Max Co | Execution time (s) |
|---|---:|---:|---:|---:|---:|
| B3_reference | 10000 | 0.6054 | 2.62% | 0.1759 | 202.0 |
| C3_reference | 10000 | 0.8127 | 10.08% | 0.0701 | 196.5 |
| B5_outer3 | 10000 | 0.5975 | 3.62% | 0.1759 | 282.2 |
| C5_outer3 | 10000 | 0.8010 | 8.22% | 0.0701 | 273.1 |
| B7_outer4 | 10000 | 0.6032 | 2.96% | 0.1758 | 381.4 |
| C7_outer4 | 10000 | 0.8088 | 10.65% | 0.0701 | 365.4 |
| B6_adaptiveDt | 2810 | 0.3745 | 1.59% | 0.2878 | 80.8 |
| C6_adaptiveDt | 1584 | 0.7948 | 7.58% | 0.2870 | 47.3 |

The outer-4 cases therefore show no monotonic coupling improvement over outer-3 while costing substantially more. Adaptive V6 greatly reduces runtime, but its physical equivalence to the fixed-timestep cases remains to be checked before acceptance.

For V6, observed maximum Courant reaches about 0.288 despite `maxCo=0.25`; final Courant values are near 0.25. This is treated as an observed adaptation overshoot, not automatically as solver instability.


---

## `solidificationMeltingSource` momentum diagnostics

The V3–V7 controlled matrix now includes a direct diagnostic of the momentum terms associated with `solidificationMeltingSource`.

The diagnostic reads each case's own `Cu`, `q`, `beta`, `rhoRef`, `Tsol`, `Tliq`, and `alpha1e` from `constant/metal/fvModels`, then writes Darcy damping, model buoyancy, and `p_rgh` acceleration fields at write times.

Key outputs:

- `phaseChangeSolidFraction`
- `phaseChangeDarcyCoeff`
- `phaseChangeDarcySp`
- `phaseChangeDarcyAcceleration`
- `phaseChangeModelDeltaT`
- `phaseChangeBuoyancyAcceleration`
- `phaseChangeBuoyancySu`
- `pRghAcceleration`
- `magPhaseChangeDarcyAcceleration`
- `magPhaseChangeBuoyancyAcceleration`
- `magPRghAcceleration`
- `phaseChangeDragToBuoyancy`
- `phaseChangeDragToPressure`

This is post-processing only and does not modify the governing equations. Its purpose is to connect the already documented V6/V7 numerical behavior with the actual local phase-change momentum balance.

Runtime validation is intentionally staged on B7 and C7 before a full V3–V7 rerun.


## Compact momentum post-processing

All controlled B3–B7/C3–C7 cases contain `system/momentumPostProcessing`. It reduces the volumetric phase-change momentum diagnostics into Git-trackable volume statistics and horizontal/vertical profiles under `postProcessing/`. Future `Allrun` executions invoke this reduction automatically after a successful solver run; existing local time directories can be post-processed directly with `foamPostProcess` without rerunning CFD.


Batch helper for existing runs:

```bash
sh postprocess_momentum_all.sh
```

It processes only cases whose `log.foamMultiRun` reached `End` and writes `log.momentumPostProcess` per case.
