> **2026-11-27 — Final current documentation-audit cutoff:** 6/8 laptop adaptive combinations computed and published with complete manifests; only both A adaptive variants failed. No pending 2D recovery. A 8/10=80%, B 2/7=29% technical milestones; FS-C08 batch 12 75/75 startup steps, no physical validation. Separate fixed lab campaign: A reported audited, complete manifest unverified. [History](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Current status](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json). Previous dated notes remain historical, not current status.

> **2026-11-27 — CURRENT STATUS (earlier dated status statements are historical):** historical 2D 26/26, V14 separate. A stage 9/10, 8/10=80% milestones; B stage 3/7, 2/7=29%. Laptop adaptive: 6/8 computed to 200 s, 5/8 complete manifests (C14-2D serial uncapped, C14-2D MPI capped, B14-2D MPI capped, both C14-3DB MPI); uncapped B14-2D publication pending; both A adaptive attempts failed at .68/.70 s. Fixed lab A reported audited but manifest unverified; laptop fixed A observed at 200 s, separate. FS-C08 batch 12: 75/75 startup steps, 4/4 variants at 5 μs; no temporal independence, validated global energy or physical shrinkage. No global thesis percentage. [Scientific history](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Current integrated record](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/MAESTRIA_ESTADO_INTEGRADO_20261127_ES.md) · [JSON status](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json).

> **2026-11-24 | MASTER'S RESEARCH — CURRENT CROSS-CASE STATUS (earlier notes are historical).** 2D historical campaign 26/26 completed with no missing profile products; verified C14 reference with 10,001 native probe samples; no C15/C16 run asserted. 3D-A stage 9/10, 8/10=80% operational milestones, faithful native run archived (10,000 steps, 101 states, 1,717 profiles); discrete conservation, grid independence and QuickCup pending. 3D-B stage 3/7, 2/7=29% technical milestones: completed 10-s fluid/solid C14 run on 270,788 HEX8, 101 saved states, corrected central probe (25.9,-20,25.9) mm and 17 lines. [Published-data analysis PASS](https://github.com/michels-lab/MasterProject/actions/runs/45504719498): 1,717 profile-time metrics, 404 common-station comparisons, 287 direct opposite-sign Uy events between consecutive saved samples outside ±0.1 mm/s, not 287 global circulation reversals. [Artifact](https://github.com/michels-lab/MasterProject/actions/runs/45504719498/artifacts/14971467688); FoamLens import not verified. Shrinkage FS-C08 remains independent: [branch status](https://github.com/michels-lab/MasterProject/blob/research/fs-c08-conservative-phase-mass-20261123/freesurface/FS-C08_conservative_phase_mass/STATUS.json), physical solver code staged, draft PR #79, no verified native physical-solver build/real CFD or sourced alloy tables. Shadow tests closed. No new physical gates accepted, no overall thesis percentage. [Consolidated record](docs/granada/MAESTRIA_ESTADO_INTEGRADO_20261124_ES.md).

> **2026-11-23 | CASE B C3D-05 ORIGINAL C14 FLUID/SOLID PHASE-MODEL PREPARER COMMITTED (B CFD NOT RUN):** New `c14_physics/stage_c14_3d_case_b.py` and Foundation14 one-shot runner stage an **isolated copy** of the verified 270,788-HEX8 STEP/Gmsh B mesh, retaining 2D original C14 metal `fluid/heRhoThermo/hConst/enthalpy,U,p,p_rgh,solidificationMeltingSource/alpha1`, mold `solid/heSolidThermo/eConst`, all C14 research constants and byte-identical 10s/0.001s controls. STRICT 3D geometry-only transforms: five identical A mold exterior BCs→one B `moldOuterUnclassified`, valid `pRefCell 0`, complete `metal` cellZone over 92,200 cells in the copy only. Eight static/negative regression sources plus workflow added; **no CI success or real B fluid-solid WSL solver run attested yet**. Stage **3/7, 2/7=29% technical milestones**, G3/G4 physical material/QuickCup and G5 phase still open; preserves existing two-solid C14 T0 and 1,826 high nonorthogonal warning. [Report](docs/granada/C3D05_B_C14_SOLIDIFICACION_3D_FASE_FISICA_20261123_ES.md).

> **2026-11-23 | CASE B C3D-05 — REAL WSL SPATIAL INTERFACE Q PRODUCED WITHOUT NEW CFD:** investigator's stdout confirmed source-bound spatial analysis `C3D05_B_SPATIAL_NATIVE_Q_PUBLISHED_NOT_PHYSICALLY_ACCEPTED` for **12,636 paired faces per side, 6 saved times, 12 axial Y bands**, separately published with SHA. Outward metal interface power decreases from **31.964 kW at t=0.02s to 19.248 kW at t=0.1s**, opposite mold boundary flux, recorded `q(t=0)=0`. Six-snapshot trapezoid ≈**2262.98 J**, whereas original regional temperature averages imply metal sensible loss ≈**2640.70 J**, ≈**14.3% discrepancy** concentrated in first 0–0.02s. **Not proof of solver energy leakage:** undersampled instantaneous q and first-field initialization still require analysis. No mesh or solver rerun. **Stage 3/7, 2/7=29% technical gates, G3/G4 physical OPEN.** [Record](docs/granada/C3D05_B_Q_ESPACIAL_REAL_6_TIEMPOS_Y_CONTRASTE_ENERGIA_20261123_ES.md).

> **2026-11-23 | CASE B C3D-05 — READ-ONLY SPATIAL Q GRANADA:** archived C14 two-solid numerical T0 on **270,788 accepted HEX8** with 12,636 interface faces/side, thermal energy and SHA evidence was already complete. Published source `analyze_existing_t0_spatial.py` and negative regressions to verify the entire preserved native source chain, geometrically match real paired faces/time samples, aggregate heat transfer over **12 Y bands**, and export SI-metre interface face centres for ParaView as immutable SHA-manifested outputs in a separate directory. **Source committed; WSL spatial results and CI not yet observed this turn. Not solidification or physical validation.** Case B **stage 3/7, 2/7=29% technical milestones**; G3/G4 physical evidence remains open pending JMatPro/QuickCup and mesh/time sensitivity. [Protocol](docs/granada/C3D05_FLUJO_ESPACIAL_Y_PUERTA_FISICA_20261123_ES.md).

> **2026-11-20 | CASE B C3D-05 — ACTUAL 270788-HEX8 WSL C14 NUMERICAL T0 COMPLETE:** researcher-provided terminal output confirms six-stage Granada completed **without rerunning solver, q C++ extractor or remeshing**. Preserved SHA audit passed; six actual metal/mold native volume-temperature samples (metal **1500→1490.2409 K**, mold **300→324.45414 K**); maximum energy exchange closure discrepancy **4.320292500161304e-8**. Reused native CSV and paired **12,636 real interface faces per side**, max summed pairwise mismatch relative to gross heat transfer **1.8239733799046786e-16**. Published native flux directory, SHA evidence summary and ParaView `.foam` marker. **Only archived-C14 two-solid numerical benchmark finished**, not physical cast iron solidification, JMatPro or QuickCup validation. **Stage 3/7 · 2/7=29% technical milestones; physical G3/G4 OPEN.** [Evidence](docs/granada/C3D05_WSL_T0_NUMERICO_COMPLETO_270788_HEX8_20261120_ES.md).

> **2026-11-20 | CASE B C3D-05 / REAL WSL REGIONAL ENERGY + NATIVE Q:** SHA-reviewed preserved `foamMultiRun` C14 run on **270,788 actual HEX8** passed without solver rerun; native `foamPostProcess` read 6 samples, metal **1500→1490.2409 K**, mold **300→324.45414 K**, relative peak energy discrepancy **4.320292500161304e-8** (diagnostic only). Native WSL `wmake` and `q()` extractor completed **12,636 interface faces per region** but pair analysis stopped on exact `%.17g` CSV versus JSON time mismatch. Source now uses strict one-to-one time alignment (no interpolation) plus staged complete CSV reuse; CI/regression verification and WSL face-pair comparison still pending. **G3/G4 OPEN, stage 3/7, 2/7=29% technical milestones, NOT thesis.** [Report](docs/granada/C3D05_WSL_T0_ENERGIA_REAL_Y_TIEMPOS_Q_20261120_ES.md).

> **2026-11-20 | CASE B C3D-05 — SECOND WSL REENTRY / OFFICIAL F14 STARTUP SIGNATURE:** preserved inputs, HEX8 mesh and original solver log were reused without invoking `foamMultiRun`; SHA-linked review blocked before regional T/energy/q. Found a second parser bug: actual Foundation14 banner includes `sigFpe :` and trailing period (`sigFpe : Enabling floating point exception trapping (FOAM_SIGFPE).`), absent from the original regression fixture. Fixed both parsers and added official-format regression plus named audit failure reasons/fatal lines for any remaining failure. **No new solver run, regional energy/flux or JMatPro/QuickCup validation. Case B 3/7, 2/7=29% technical; G3/G4 open.** [Report](docs/granada/C3D05_WSL_T0_270788_AUDITOR_RECOVERY_20261120_ES.md).

> **2026-11-20 | C3D-05/B ACTUAL WSL T0 RUN AND AUDITOR RECOVERY (stage 3/7, 2/7=29% technical):** researcher-supplied Foundation14 terminal output shows 270,788 real HEX8 cells, `Time = 0.1s`, native `e` solves in both regions and `End`. Auditor exit 6 was a false negative due to units suffix and standard informational `FOAM_SIGFPE` banner. Root fixes plus immutable SHA-linked reviewed report enable native T/energy/bilateral q postprocessing **without rerunning the original solver**. Complete original WSL log SHA, native energy/flux and JMatPro/QuickCup remain unverified. [Report](docs/granada/C3D05_WSL_T0_270788_AUDITOR_RECOVERY_20261120_ES.md).

> **2026-11-20 | GRANADA_C3D05_F14_SOLVER_MAPPEDWALL_20261120 — CASE B REAL FOUNDATION14 TRANSIENT SOLVER:** Actual Foundation14 `foamMultiRun` completed **100 steps** (`dt=0.001s, t_end=0.1s`) with **two adjacent synthetic single-HEX8 solid regions** using reciprocal `mappedWall`/`coupledTemperature` and the real 10 production T0 dictionaries plus archived numerical C14 inputs. Native `foamPostProcess` read 6 samples per region: metal **1500→1499.2K**, mold **300→304.29709K**; observed correct heat-flow direction. Production energy script quantified **peak `|ΔE|/Qref=2.63001153e-7`**, **not** a mesh/experimental acceptance threshold. [Real solver CI PASS #44841034109](https://github.com/michels-lab/MasterProject/actions/runs/44841034109). **NO original 270788-HEX8 WSL simulation, NO true 12636-face flux verification, NO JMatPro/QuickCup physical validation; G3/G4 OPEN. Case B stage 3/7, 2/7=29% TECHNICAL milestones, NOT thesis progress.** [Scientific record](docs/granada/C3D05_F14_CHT_DOS_SOLIDOS_SMOKE_20261120_ES.md).

> **2026-11-20 | GRANADA_C3D05_F14_POSTPROCESS_REAL_20261120 — CASE B INTEGRATED GRANADA:** **Real Foundation14 native tooling** parsed **all 10** production T0 dictionaries with `foamDictionary`, created two synthetic one-cell meshes using `blockMesh`, ran native per-region `foamPostProcess/volFieldValue` and correctly read metal **1m³/400K** and mold **1m³/300K** [CI PASS #44830571389](https://github.com/michels-lab/MasterProject/actions/runs/44830571389). Uncovered and fixed a true F14 `region0` lookup bug: `region metal/mold;` is REQUIRED inside each functionObject, CLI `-region` alone is insufficient. Energy closure now rejects missing `t=0` or mismatched initial thermal fields. One-shot `--solve` adds **phase 6/6** to produce SHA-bound `T0_GRANADA_EVIDENCE_SUMMARY.json` covering solver log, input, regional temperatures, 12,636 bilateral q pairs, peak discrepancies and explicit **no physical acceptance**. Separate bilateral C++ `wmake` already passed on F14 CI #44828749324. **NO real accepted HEX8/WSL CFD, no physical JMatPro or QuickCup validation. Case B stage 3/7; 2/7=29% technical gates, NOT thesis progress.** [Scientific record](docs/granada/C3D05_F14_POSTPROCESS_SMOKE_Y_EVIDENCIA_UNICA_20261120_ES.md).

> **2026-11-20 | GRANADA_C3D05_F14_REAL_COMPILER_20261120 — CASE B ACTUAL FOUNDATION14 NATIVE COMPILER:** Successfully **compiled and linked** bilateral 12,636-face `q()` C++ extractor with real Ubuntu24/OpenFOAM Foundation14 `wmake`; `ldd` dependencies and `-help` executable startup **PASS** [#44828749324](https://github.com/michels-lab/MasterProject/actions/runs/44828749324). Genuine F14 compiler errors fixed at source (removed `fvCFD.H`, `fvMesh::boundaryMesh`, legacy patch `findPatchID`; now uses `polyBoundaryMesh::findIndex`). Atomic all-or-nothing evidence publication (both region CSVs, paired diagnostics, SHA log) and 12,636 synthetic face-pair replay **PASS** [#44828766415](https://github.com/michels-lab/MasterProject/actions/runs/44828766415). **Never compiled/run in user's WSL, no solver/real 3D patch flux/energy verification or physical validation. Case B stage 3/7; 2/7=29% technical milestones, NOT thesis.** [Report](https://github.com/michels-lab/MasterProject/blob/main/docs/granada/C3D05_F14_WMAKE_REAL_20261120_ES.md).

> **2026-11-20 | GRANADA_C3D05_PATCH_Q_12636_20261120 — CASE B GRANADA DIRECT PATCH q:** Implemented native Foundation14 bilateral C++ extractor using `solidThermophysicalTransportModel::q()` with BOTH coupledTemperature/mappedWall meshes and thermos simultaneously alive. Records actual per-face outward `q_n=-k snGrad(T)` across **12,636 interface faces each side** once native-run, geometric one-to-one centroids/areas/opposed normals, global and absolute paired local mismatch, time-integrated energy residual, checksums and no-clobber. One-shot `--solve` now includes isolated `wmake` and diagnostics after volume energy. **CODE/STATIC REGRESSIONS ONLY; native C++ build and WSL CFD were NOT executed; no flux continuity or physical acceptance yet.** Case B **stage 3/7; 2/7 = 29% technical milestones (NOT thesis)**, G3/G4 open. [Scientific record](docs/granada/C3D05_T0_FLUJO_INTERFAZ_12636_CARAS_20261120_ES.md).

> **2026-11-20 | GRANADA_C3D05_NATIVE_ENERGY_20261120 — CASE B GRANADA T0:** Foundation14 region-specific `foamPostProcess` + `volFieldValue all volAverage(T)` integrated into one `--solve` workflow. Native T fields, constant ρCv and accepted checkMesh volumes quantify per-region E(t), system energy discrepancy and effective transfer rates with SHA-bound run log, timestamp, volume, NaN and replay safeguards. Completed solver attempts are not rerun. **Python/Bash CI PASS; NO native WSL run or accepted energy conservation**. Effective volume-energy exchange is NOT direct interfacial face flux. Case B **stage 3/7, 2/7=29% technical gates ONLY, NOT thesis/CFD progress**; G3/G4 remain open. [Scientific record](docs/granada/C3D05_T0_BALANCE_ENERGETICO_NATIVO_20261120_ES.md).

> **2026-11-19 | GRANADA_C3D05_C14_NUMERIC_SHK_20261119 — CASE B GRANADA INTEGRATED PACKAGE:** SHA-256 traceable C14-archived NUMERICAL-only T0 material reference (metal Cp used as Cv with an explicit approximation, k=Cp*mu/Pr; archived solid silica model), 100-step 0.001 s diagnostic and one-shot optional local `--solve`. Includes safe idempotent materialization, 10 native dictionary checks, an expected closed-system energy target from preserved real checkMesh region volumes, and fail-closed foamMultiRun log forensics that NEVER equate solver completion with energy conservation. Corrected long-standing scientific registry false failure: every explicitly registered `THREE_D_*` category now resolves under `cases_3d`, without changing physical run states; regression added to CI. **CASE B STAGE 3/7, 2/7=29% of technical gates ONLY**, no experimental/JMatPro physical inputs, no WSL solve or validation. Original C14/STEP/HEX8 untouched. [Scientific report](docs/granada/C3D05_C14_NUMERICAL_ONE_SHOT_20261119_ES.md).

> **2026-11-19 — C3D05/B GRANADA: fvSolution SOURCED DIRECTLY FROM C14.** Both-solid T0 adopts C14 global PIMPLE 3/2/1 and e/eFinal relax=1; both solid regions use C14 mold PCG+DIC (1e-6/0.05, local PIMPLE 1/2/0); C14 metal nEnergyCorrectors=2 is moved to global as an unverified numerical choice. Fluid p_rgh/U are intentionally excluded. Original C14 files untouched and Git blob SHA verified before materialization. **CASE B STAGE 3/7, progress 2/7=29% technical milestones (NOT thesis or CFD).** T0 not materialized or WSL-run, physical inputs still missing; 1,826 severe nonorth faces remain. [Technical audit](docs/granada/C3D05_FVSOLUTION_C14_20261119_ES.md).

> **2026-11-19 | GRANADA_C3D05_T0_INTEGRAL_20261119 — CASE B GRANADA, IMPLEMENTED PRE-CFD PACKAGE:** [one-shot T0 runner](Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/scripts/run_t0_granada.py) validates material input/provenance, reuses saved CAD/HEX8/contact evidence, copies accepted meshes to separate staging, native-parses nine Foundation14 dictionaries, protects existing output, locks concurrent preparation and returns idempotently on matching input SHA. Includes [synthetic regression suite](Sources/cases_3d/C3D_05_step_gmsh_conformal/t0_conduction/tests/test_t0_granada.py), [static workflow](.github/workflows/c3d05-t0-granada-static.yml) and [technical report](docs/granada/C3D05_T0_INTEGRATED_GRANADA_20261119_ES.md). **Case B remains stage 3/7, 2/7 = 29% of technical milestones (NOT thesis, numerical validation, or CFD)**; no material sources, T0 materialization, or solver execution claimed.

> **2026-11-19 | PROJECT_PROGRESS_CONTRACT_20261119 — ALL-CASE CONTRACT:** Complete milestone deliveries, internal QA, root-cause resolution, no WSL micro-test sequences, and mandatory **stage + evidence-based progress + blockers + next integrated milestone** in every response. C3D-05/B: stage 3/7 T0, 2/7 = 29% technical gates (NOT thesis/CFD completion); CAD/HEX8 accepted with 1,826 severe nonorthogonal faces, T0 not materialized or run. [Policy](docs/POLITICA_ENTREGA_INTEGRAL_Y_ESTADO_ES.md), [canonical status](docs/PROJECT_STAGE_STATUS.json). Historic results unchanged.

> **ACTUALIZACIÓN CANÓNICA C3D-02 / 18-11-2026 — C3D-02 state:** actual WSL/OpenFOAM 14 single-STL trials gave **1 metal cell** using metal v2 alone and **zero mold cells** using mold v2 alone. Both were rejected, and the one-cell metal contact (3 faces) is nonphysical. The doctor's original `blockMesh` defined matching material blocks and produced 6,400 metal / 5,480 mold cells and 240 inter-region faces, but its committed `log.foamMultiRun` is empty. **3D G1, coupled thermal boundaries, CFD run, and experimental validation remain OPEN**; 2D states and C14 source physics unchanged. [Measured experiments](docs/C3D_02_ABLACION_STL_V2_20261118_ES.md) · [reference analysis](docs/C3D_02_REFERENCIA_DOCTOR_Y_OPCIONES_MALLADO_20261118_ES.md).

# Validation Matrix — QuickCup Solidification

> **Estado C3D-01 actualizado al 10-11-2026:** la malla recortada metal+arena produjo **1,209,777 celdas y 151.230 cm³** (15 cóncavas, 8 face-tets deficientes, 17 determinantes pequeños; **3 fallos checkMesh**). `splitMeshRegions -disconnected` separó `region1` (**825,994 celdas, 103.256 cm³, 3 fallos**) y `region2` (**383,783 celdas, 47.9735 cm³, 2 fallos**) pero reportó **`No interfaces to add`**. No existe una interfaz CHT verificada, malla aceptada, solver CFD 3D ni validación experimental. `-cellZones 'metal'` **no se ha ejecutado**. [3D evidence](docs/C3D_01_ESTADO_REAL_20261110_ES.md). 2D baseline C14, gates J0/G1 and 2D registry stay unchanged.


> **Current baseline (2026-10-08):** `C14_topFixedFlux_explicitRef` supersedes C11 for new fixed-volume validation work. C11 remains the frozen historical reference. The J0 JMatPro provenance gate remains OPEN; do not create the G1 experimental-alignment case before closing it.

> **Coverage note (2026-10-08):** `Analysis/analysis_results/full_campaign_audit/` represents the historic 26-case campaign, not all 29 independently verified runs. B14/C14 and C11-energy2 have separate analysis summaries; B11-energy2 has not been run. See [RUN_CASE_REGISTRY.csv](RUN_CASE_REGISTRY.csv) and [RUN_MASTER_PROTOCOL.md](RUN_MASTER_PROTOCOL.md).

> **2026-11-10 C3D-01 geometry/meshing evidence (NOT experimental validation):** [source-qualified local-run register](docs/C3D_01_ESTADO_REAL_20261110_ES.md). Original metal and mold STL and the repaired mold are in public GitHub. A 1,505,847-cell local `snappyHexMesh` trial finished but **failed 2 `checkMesh` checks** (23 face-tet failures and 6,974 concave cells); physical metal/sand regions, contact and CHT are NOT verified. Preserve C14 baseline, J0/G1 OPEN, V15/V16 registry not reconciled.

## Objective

Determine the **minimum additional physics required** to explain experimental evidence while keeping numerical sensitivity, buoyancy implementation, thermal parameters, equilibrium-solidification limitations, and genuine kinetic effects separate.

This matrix freezes V3–V7 as numerical evidence and prevents new physics from being mixed into those historical cases.

---

## 1. What V3–V7 already establish

### Numerical sensitivity

Los resultados versionados muestran:

- B3 → B5 → B7: mediana del cociente de coupling de `p_rgh` (R) = 0.6054 → 0.5975 → 0.6032.
- C3 → C5 → C7: 0.8127 → 0.8010 → 0.8088.
- Outer4 no produce una mejora monotónica respecto a outer3.
- El costo de outer4 aumenta aproximadamente 89% en B y 86% en C respecto al baseline outer2.
- B4/C4 con dos energy correctors no modifican materialmente la solución central respecto a B3/C3.
- V6 adaptive reduce fuertemente el costo, pero todavía requiere comparación física antes de aceptarse como sustituto del timestep fijo.

**Status:** the B/C difference is not explained by insufficient outer/energy correctors within the tested range.

### Central thermal/phase behaviour

En los casos con probes versionados:

| Caso | Cruce descendente 1473 K | Tmin | alpha_l,min | Rebound posterior |
|---|---:|---:|---:|---:|
| B3 | 6.666 s | 1467.45 K @ 10 s | 0.978184 @ 10 s | no |
| B4 | 6.678 s | 1467.53 K @ 10 s | 0.978506 @ 10 s | no |
| B5 | 6.683 s | 1467.52 K @ ~10 s | 0.978433 @ 10 s | no |
| C3 | 3.386 s | 1456.25 K @ 4.822 s | 0.932983 @ 4.878 s | +5.35 K |
| C4 | 3.386 s | 1456.25 K @ 4.822 s | 0.932983 @ 4.878 s | +5.35 K |
| C5 | 3.386 s | 1456.25 K @ 4.822 s | 0.932984 @ 4.876 s | +5.35 K |

C3/C4/C5 también recuperan aproximadamente 0.02141 de fracción líquida después del mínimo.

**Accepted interpretation:** the C rebound is robust to the tested numerical changes, but in the current model it coincides with **local remelting**. It must not by itself be labelled metallurgical nucleation-driven recalescence.

---

## 2. Audit against the Chiumenti et al. hypoeutectic Quick-Cup benchmark

Working reference:

M. Chiumenti, M. Cervera, E. Salsi, A. Zonato, *A phenomenological model for the solidification of eutectic and hypoeutectic alloys including recalescence and undercooling*.

El paper usa el Quick-Cup hipereutéctico/hipoeutéctico para calibrar/validar una ley cinética capaz de reproducir crecimiento dendrítico, transformación eutéctica, subenfriamiento y recalescencia.

### Condition comparison

| Cantidad | Quick-Cup del paper | Caso controlado actual B3/C3 | Estado |
|---|---:|---:|---|
| T inicial metal | 1300 °C = 1573.15 K | 1500 K = 1226.85 °C | diferente |
| T inicial molde | 20 °C ≈ 293.15 K | 300 K | cercana, no idéntica |
| HTC metal–molde | 500 W/m²K | capa: 0.2 mm, k=0.1 W/mK → h_eq≈500 W/m²K | esencialmente equivalente en resistencia |
| HTC exterior | 50 W/m²K | 10 W/m²K | diferente |
| Molde rho | 1550 kg/m³ | 1500 kg/m³ | diferente |
| Molde Cp | 1000 J/kgK | Cv=700 J/kgK | diferente |
| Molde k | 0.8 W/mK | 2 W/mK | diferente |
| L metal | 228097 J/kg | 228600 J/kg | muy cercano |
| T inicio dendritas paper | 1260 °C = 1533.15 K | no existe como variable cinética independiente | física ausente |
| T inicio eutéctico paper | 1180 °C = 1453.15 K | no existe como variable cinética independiente | física ausente |
| Plateau eutéctico paper | ~1150 °C = 1423.15 K | Tsol=1423 K | valor térmico coincidente, significado distinto |
| Relación de fase | dendrítica + eutéctica con cinética independiente | una única alpha_l de equilibrio | modelo distinto |

### Critical finding

The current case starts at **1500 K (1226.85 °C)**, whereas the paper benchmark starts at 1300 °C and uses **1260 °C as the onset of the dendritic transformation**.

Therefore, if that experiment is used as the validation target, the current simulation starts approximately **33 °C below the paper's T_start_L**. A mismatch with the experimental curve cannot scientifically be attributed solely to missing recalescence kinetics before these conditions are aligned.

---

## 3. Physics present in the paper model but absent from solidificationMelting

El modelo hipereutéctico/hipoeutéctico separa:

- fracción dendrítica primaria;
- fracción eutéctica;
- partición del calor latente entre ambas transformaciones;
- subenfriamiento dependiente de temperatura;
- una temperatura liquidus efectiva que cambia con la fracción sólida;
- leyes de evolución temporal tipo Avrami;
- pausa del crecimiento eutéctico durante recalescencia.

Conceptualmente:

`f_s = (1-theta) f_D + theta f_E`

y el término latente depende de las tasas temporales `df_D/dt` y `df_E/dt`, no solo de una relación algebraica instantánea `f_s(T)`.

Esto es exactamente la clase de física que el `solidificationMelting` estándar de OpenFOAM v14 no contiene.

---

## 4. Decision gates

### G0 — Benchmark parity

Antes de calibrar o crear una ley cinética:

- usar temperatura inicial del experimento objetivo;
- reproducir temperatura inicial del molde;
- reproducir resistencia/HTC metal–molde;
- reproducir HTC exterior;
- usar propiedades térmicas consistentes con el experimento;
- fijar ubicación equivalente del termopar;
- documentar incertidumbre de cada parámetro.

**Estado actual: NO cumplida.**

### G1 — Aligned equilibrium case

Crear una nueva rama de validación, separada de V3–V7, usando el mismo solver y un modelo de equilibrio pero con las condiciones experimentales alineadas.

Comparar:

- T(t);
- dT/dt;
- inicio de transformación;
- mínimo térmico antes del rebound;
- amplitud del rebound;
- duración de solidificación;
- energía latente liberada.

Si el modelo de equilibrio reproduce la evidencia dentro de una tolerancia defendible, **no se añade cinética solo por complejidad**.

### G2 — Kinetic model

Se abre únicamente si el caso G1 alineado no puede reproducir simultáneamente:

- subenfriamiento;
- onset de austenita primaria;
- onset eutéctico;
- recalescencia;
- duración de solidificación;

sin usar parámetros térmicos no defendibles.

En ese caso se implementará un nuevo `fvModel`, no un solver completo, manteniendo intacto el solver multi-región y separando la nueva física de las formulaciones B/C de buoyancy.

---

## 5. Proposed kinetic fvModel design — only after G1

Nombre de trabajo:

`hypoeutecticKineticSolidification`

Estado interno mínimo:

- `fD`: fracción dendrítica normalizada;
- `fE`: fracción eutéctica normalizada;
- `fS`: fracción sólida total;
- `alphaL = 1-fS`;
- oldTime para las variables cinéticas.

Parámetros mínimos:

- `TstartL`;
- `TstartE`;
- `dTcritD`;
- `dTcritE`;
- `betaD`, `betaE`;
- `gammaD`, `gammaE`;
- `deltaD`, `deltaE`;
- `f0D`, `f0E`;
- `theta`;
- `L`;
- `Cu`, `q`.

La fuente de energía se basará en la tasa de cambio de la fracción sólida. El momentum seguirá usando penalización por porosidad conforme disminuya `alphaL`.

La implementación debe conservar la posibilidad de elegir por separado la formulación de buoyancy; la cinética no debe mezclarse con la pregunta B-vs-C.

---

## 6. Data still required for quantitative validation

En el repositorio no existe actualmente una serie temporal experimental numérica del Quick-Cup.

En los archivos disponibles se localizó el paper de referencia y su figura experimental/modelo, pero no un CSV/XLSX con los puntos del termopar.

Sin una serie experimental numérica no se reportarán artificialmente RMSE, MAE o errores de tiempo.

Cuando exista la curva digitalizada/raw, las métricas mínimas serán:

- RMSE y MAE de T(t);
- error en T_start_L y T_start_E;
- error de tiempo de onset;
- error de Tmin;
- error de amplitud de recalescencia;
- error de duración de solidificación;
- comparación de dT/dt alrededor de ambos eventos.

---

## Current decision

1. **V3–V7 permanecen congelados como estudio numérico/buoyancy.**
2. **No se modifica todavía `solidificationMelting` para forzar recalescencia.**
3. El siguiente caso científico debe ser un **benchmark de equilibrio alineado con el experimento**.
4. Si ese benchmark demuestra una limitación estructural del modelo de equilibrio, se implementará el `fvModel` cinético de dos transformaciones.

---

## 2026-10-08 — Prepared C15/C16 and parallel research plans

- `C15_adaptiveDt_fromC14`: PREPARED_NOT_RUN. Enable adaptive time-stepping, output at matching physical times (adjustableRunTime every 0.1 s), analyze vs fixed-dt C14.
- `C16_phaseRelax025_fromC14`: PREPARED_NOT_RUN. Change only solidificationMeltingSource phase-fraction `relax=0.1 -> 0.25`, not root fvSolution relaxations or Courant limit.
- C3D-01: PLAN. Move from 80x80x1 `empty` 2D slab to a physically appropriate 3D geometry from C14; dimensions and instrument position need confirmation.
- B-FS/B-SH: PLAN. Investigate true free-surface metal/air coupling and mass-conserving shrinkage/feeding independently from the closed-volume B14 numerical experiment.
- Runs only occur on the user's laptop; GitHub performs post-push evidence auditing. J0/G1 gates remain open. Full plan: `NEXT_RESEARCH_ROADMAP_ES.md`.

---

## 2026-10-08 — Parallel B/C V15 and V16 sensitivity studies, followed by two research paths

**Prepared, NOT RUN:** B15_adaptiveDt_fromB14 and C15_adaptiveDt_fromC14 (adaptative timestep, matched physical write intervals); B16_phaseRelax025_fromB14 and C16_phaseRelax025_fromC14 (solidificationMeltingSource relax 0.1 -> 0.25 with fixed timestep).

Compare B15-B14 and C15-C14 for time-step effects, B16-B14 and C16-C14 for phase fraction relaxation, then compare the responses across B/C families. Do not interpret sensitivity experiments as resolution of B14 rigid-volume, rho(T) conservation issues.

**Only after closing V16 for both families**, start independent paths: **C → physical 3D geometry based on C14 unless evidence favors alternative numeric settings**, and **B → metal/air free-surface and shrinkage/feeding modeling**. J0 and G1 remain open. All CFD is done on the researcher's laptop and pushed to Git afterwards. See NEXT_RESEARCH_ROADMAP_ES.md.
