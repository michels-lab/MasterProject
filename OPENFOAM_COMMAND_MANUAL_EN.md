> **2026-11-27 — Final current documentation-audit cutoff:** 6/8 laptop adaptive combinations computed and published with complete manifests; only both A adaptive variants failed. No pending 2D recovery. A 8/10=80%, B 2/7=29% technical milestones; FS-C08 batch 12 75/75 startup steps, no physical validation. Separate fixed lab campaign: A reported audited, complete manifest unverified. [History](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Current status](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json). Previous dated notes remain historical, not current status.

> **2026-11-27 — CURRENT STATUS:** historical 2D 26/26, V14 separate; A stage 9/10, 8/10=80%; B stage 3/7, 2/7=29% milestones. Laptop adaptive 6/8 computed, 5/8 published; uncapped B14-2D pending publication, both A variants failed. FS-C08 batch 12 75/75 startup steps, 4/4 variants; no physical validation or temporal independence. Earlier dated statuses are historical. [History](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_HISTORIA_CIENTIFICA_ES.md) · [Status](https://github.com/michels-lab/MasterProject/blob/main/docs/MAESTRIA_STATUS.json).

Historical commands are not live launch instructions. Use isolated worktrees and preserve finished native results; check physical HDD space and complete manifests. Do not pull/clean/reset an active source checkout. See RUN_MASTER_PROTOCOL.md.

> **ACTUALIZACIÓN CANÓNICA C3D-02 / 18-11-2026 — CURRENT C3D-02 ROUTE:** use **native OpenFOAM Foundation 14** `Sources/cases_3d/C3D_02_metal_sand_clean/Allmesh` for mesh diagnostics; the old `python3 .../build_c3d02.py` builder is experimental legacy and has not been demonstrated as a complete local solver run. Single-STL ablation **was executed**: metal v2 alone produced **1 metal cell**; mold v2 alone **0 mold cells**. Both failed. Preserve existing logs and do not rerun the same destination. The doctor's Foundation 13 reference was quasi-2D `blockMesh` with material zones assigned by the blocks (6,400 metal + 5,480 mold cells; 240 interface faces), **not proof of a full 3D/CFD solution**. [Measured WSL results](docs/C3D_02_ABLACION_STL_V2_20261118_ES.md) · [reference study](docs/C3D_02_REFERENCIA_DOCTOR_Y_OPCIONES_MALLADO_20261118_ES.md). No 3D CFD has been run.

## 2026-11-17 — Always-on spatial error reporting from the single integrated C3D-02 command

`build_c3d02.py` now creates `ERROR_ZONES.json` and `ERROR_ZONES.md` from PREFLIGHT and updates them on exit regardless of success/failure. Whenever the global/iron/sand mesh exists, a new `mesh_error_zones.py` runs Foundation 14 `checkMesh -allGeometry -allTopology -writeSurfaces -writeSets` on an **independent physical copy** for each available mesh. Reports include region, failure counts, actual exported VTK surface vertex XYZ bounds and axial Y distribution, plus references to logs. No mesh -> stage and logs only; never invented coordinates. No extra terminal command is needed. Preserves historical results and keeps strict G1 gate before `foamMultiRun`. The policy is mandatory for new future builders but not retroactively implemented in all historical scripts. [Policy ES](docs/AUTOMATIC_MESH_ERROR_LOCALIZATION_POLICY_ES.md).

---

## 2026-11-15 — Read-only spatial analysis of native checkMesh defect VTKs

The user completed the Foundation 14 `-writeSurfaces -writeSets` audit on physical copies: **iron 2,422 concave cells; sand 22,737 concave cells + one low-determinant cell and one topology-set warning**. Four VTK legacy surface files now exist under `quality_evidence_01`. The new `scripts/analyze_bad_mesh_vtk.py` reads those four files without external packages, outputs X/Y/Z bounds and exported-vertex axial histograms, and compares distance between the two localized sand anomaly surfaces. It performs **no remeshing, correction, writes or CFD**. Output fractions are *VTK surface vertex* counts, **not volume-cell frequencies**.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
python3 scripts/analyze_bad_mesh_vtk.py
```

Legacy VTK ASCII/BINARY parser synthetic regressions are performed by static CI. See [scientific evidence](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

---

## 2026-11-15 — Inspect copied metal and extracted mold for bad cells; no further meshing yet

Local Foundation 14 extraction from `moldVolume` completed correctly: 274,788 cells, 103.409 cm³ (+0.550% CAD), zero outerBox and one connected region. **Quality still failed:** 22,737 concave cells and one cell with determinant <0.001 (two checkMesh failures). The extracted patch `oldInternalFaces type=internal nFaces=97492` is NOT a conjugate heat-transfer interface. Iron remains volumetrically isolated but with 2,422 concave cells/one failed check. Use `scripts/inspect_extracted_mesh_quality.sh` on fresh separate physical copies under `quality_evidence_01/{metal,mold}`; it invokes Foundation 14 `checkMesh -allGeometry -allTopology` plus supported `-writeSurfaces` and `-writeSets`, reports patch info and exports geometry-problem VTK sets (if supported). Older meshes and CAD untouched, no remeshing, no CFD. [Scientific record](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/inspect_extracted_mesh_quality.sh
```

---

## 2026-11-15 — Extract the measured moldVolume ONLY into a physical copy (Foundation 14)

The real `foamPostProcess` result is **274,788 moldVolume cells** and **103.409 cm³**, +0.550% against CAD mold 102.8431 cm³. This is the zone's volume, not the global box; full parent mesh still has 49,034 concave cells and no accepted quality. Foundation 14 source supports `subsetMesh -cellZone moldVolume -noFields`, with overwrite being the default (deprecated `-overwrite` switch). `subsetMesh` does not preserve attached boundary types; a generated `oldInternalFaces` patch is **not** a thermal coupling interface.

The new `scripts/extract_mold_zone_copy.sh` creates **only** `~/OpenFOAM/C3D02_materials/mold_extracted_l2_01`, independently copies parent `constant/polyMesh` and `controlDict` (never symlinking), and executes Foundation 14 `subsetMesh` and full `checkMesh` there. It compares new cells=274788, volume=0.000103409 m³ (within 0.1%), outerBox=0, regions=1, and all quality checks. It never edits earlier meshes, CAD, physics C14 or runs CFD.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/extract_mold_zone_copy.sh
```

This is a **pending local** mesh-isolation diagnostic, not CFD-ready sand. [Foundation 14 `subsetMesh.C`](https://cpp.openfoam.org/v14/subsetMesh_8C_source.html).

---

## 2026-11-13 — Read-only volume measurement of the existing moldVolume cellZone

The successful L2 zoning experiment tagged **274,788 moldVolume cells** and **97,492 moldInterface faces**, but the **global** volume still equals 242.208 cm³; `outerBox` remains, and `checkMesh` failed a geometric quality test (49,034 concave cells). The next step is to measure the **zone-only** volume via Foundation 14 `volFieldValue` (which logs the number of cells and total zone volume when constructed) through `foamPostProcess -constant -dict ...`. The new `scripts/measure_mold_zone_volume.sh` uses a temporary shadow case with a symlink to the original `constant/polyMesh` and deletes only its own temporary output; no remeshing, subset/split, CFD, original mesh overwrite or source CAD edits.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/measure_mold_zone_volume.sh
```

Scientific gate: compare zone volume with ~102.8431 cm³, then (only later) evaluate a *copied* region extraction and checkMesh. The script is prepared, **not executed in Ubuntu**. Official references: https://cpp.openfoam.org/v14/classFoam_1_1functionObjects_1_1fieldValues_1_1volFieldValue.html and https://cpp.openfoam.org/v14/foamPostProcess_8C.html .

---

## 2026-11-13 — C3D-02: explicit closed-mold zoning versus connectivity-based retention

L3 mold castellation without snapping kept 2,334,117/2,334,123 cells, i.e. removed only six; global volume **0.000242208 m³** equals the entire 58×72×58 mm background box, not the mold CAD 0.000102843 m³. `outerBox` 17,543 faces and one failed full mesh check. Therefore stop blind refinement increases and avoid relabeling this as an accepted sand mesh. The Foundation 14 annotated dictionary supports `faceZone`, `cellZone` and `mode inside` for a closed surface. The new independent script `scripts/test_mold_geometric_zone.sh` tests explicit mold tagging at level 2 with snapping disabled, and reads resulting cellZone/faceZone sizes without touching existing runs. **Tagged cells do not prove a physical mesh, volume validation, interface mapping or CFD.**

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/test_mold_geometric_zone.sh
```

[Official Foundation 14 annotated dictionary](https://github.com/OpenFOAM/OpenFOAM-14/blob/master/etc/caseDicts/annotated/snappyHexMeshDict).

---

## 2026-11-13 — Mold geometry passed surfaceCheck; isolate castellation with L3 and snap disabled

Native Foundation 14 `surfaceCheck -checkSelfIntersection` confirmed the repaired mold STL is watertight, one connected consistently oriented region and **not self-intersecting**. Both old mold attempts kept 568,134 of 568,135 cells at the pre-snap removal stage, leaving 242.142 cm³ and 15,164 outerBox faces. To discriminate **insufficient surface resolution** without conflating snapping quality, a new single-workspace subcase `mold_level3_cast_01` is prepared with `refinementSurfaces level (3 3)`, 2mm / 8 = nominal 0.25 mm surface size, `snap false`, no layers and maxGlobalCells 3,200,000. The script logs retained cells, boundary count, volume and preliminary full `checkMesh`; **this is not a final CHT-ready mesh or CFD run**.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/test_mold_level3_castellation.sh
```

Preserve previous metal/mold meshes; do not run again if the new subcase exists. [Scientific result log](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

---

## 2026-11-12 — Foundation surfaceCheck options vary; use scratch directory

Both mold logs show only **one** cell removed at the cropping stage: 568,135 cells after baffles, 568,134 retained. The previous diagnostic incorrectly required `-outputThreshold` alongside `-checkSelfIntersection`, so it did not run the checker on the user's installation. The updated `scripts/inspect_mold_leak.sh` now runs `surfaceCheck -checkSelfIntersection STL` if supported, or a basic `surfaceCheck STL` otherwise. It runs in a disposable `mktemp -d` directory so version-dependent `badFaces`, `problemFaces` and `selfInterPoints.obj` cannot touch the actual source case. **No new CFD, mesh, STL edit or overwrite.** Native self-intersection evidence is still pending.

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/inspect_mold_leak.sh
```

---

## 2026-11-12 — Mold off-face seed still retains all exterior cells

The off-face mold trial repeated the previous *identical* failed result (568,134 cells; 242.142 cm³ instead of 102.8431 cm³; outerBox 15,164 faces; 13,367 concave cells, 10 poor face-tets, 2 failed checks). Thus the original point's alignment with a background cell face was **not the cause by itself**. No additional point-sweeps are justified. The committed repaired mold surface is topologically closed, but self-intersections and snappy's surface-cell separation remain unproven. The next stage is a **read-only** audit of both retained logs and the STL:

```bash
source /opt/openfoam14/etc/bashrc
cd ~/OpenFOAM/MasterProject
 git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/inspect_mold_leak.sh
```

This runs no meshing or CFD; it optionally invokes `surfaceCheck -checkSelfIntersection -outputThreshold 0` if the local version advertises both switches. See [Spanish evidence](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

---

## 2026-11-12 — Mold insidePoint coincides with background mesh cell face: targeted follow-up

Local material mesh retry1 produced **iron 85,332 cells, 47.9621 cm³ vs. 47.9875 CAD, no outerBox but 2,422 concave cells (one failed check)**; **sand mold 568,134 cells, 242.142 cm³ vs. 102.8431 CAD, outerBox 15,164 faces, 13,367 concave cells + 10 face-tets (two failed checks)**. The original mold seed **x = 3 mm** is exactly a cell face of the 2 mm base mesh (x starts at −3 mm), contrary to the Foundation 14 insidePoint rule. A new STL-interior, off-grid seed **`(0.0043 -0.0207 0.0259)` m** was checked independently; whether it removes exterior is **not yet verified**. Run only the new, isolated mold candidate:

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/try_mold_offface.sh
```

This creates only `~/OpenFOAM/C3D02_materials/mold_offface_01` and does not edit existing metal/mold meshes or logs. No CFD solver, no thermal coupled boundary patches, no validation of heat transfer yet. [Scientific record](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

---

## 2026-11-12 — Missing allowFreeStandingZoneFaces (Foundation 14)

Both independent material `snappyHexMesh` attempts aborted before refinement: `keyword allowFreeStandingZoneFaces is undefined` in `castellatedMeshControls`. This is a missing mandatory entry in the generated dictionary, **not evidence of a faulty STL**. The source template now has `allowFreeStandingZoneFaces false;`. Resume in the **same workspace** without rerunning `blockMesh`:

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/resume_material_meshes.sh
```

The guarded script refuses other failures or previous retries, preserves initial logs, and writes `log.snappyHexMesh.retry1` and `log.checkMesh.retry1`. Quality, volume, air exclusion and CHT interface are **still unverified**. [Stage record](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

---

## 2026-11-12 — One closed STL / one insidePoint per material (C3D-02, NOT RUN)

The failed combined mesh retained exterior (242.130 cm³, 589,701 cells, two exhaustive check failures); both points were geometrically inside their intended STL solid. The new **single-workspace, two-independent-mesh** procedure is:

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/run_material_meshes.sh
```

Under `~/OpenFOAM/C3D02_materials`, metal and mold have separate Foundation 14 `insidePoint` + closed STL configurations and exhaustive checks. The source mesh and prior logs are not changed. **Passing individual mesh quality does not demonstrate a mapped thermal interface or CFD readiness.** [Scientific stage guide](docs/C3D_02_DOS_MALLAS_20261112_ES.md).

---

## 2026-11-12 — C3D-02 first mesh failure: inspect existing logs, DO NOT re-run meshing

First real local run generated 589,701 cells and **242.130 cm³**, one connected mesh region, 10 bad face tets and 14,586 concave cells (two full `checkMesh` failures); expected combined physical CAD volume ~150.831 cm³. The external volume was not removed. Diagnose **without writing anything**:

```bash
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/diagnose_mesh_readonly.sh
```

This reads previous `snappyHexMesh` logs, patches and zones in `~/OpenFOAM/C3D02_mesh`. Foundation 14 `insidePoints` selects disconnected regions but did not separate this connected result. Do not claim CHT or CFD. [Mesh stage evidence](docs/C3D_02_MALLADO_INICIAL_20261112_ES.md).

---

## 2026-11-12 — Initial C3D-02 two-material mesh (NOT RUN)

```bash
source /opt/openfoam14/etc/bashrc
cd ~/OpenFOAM/MasterProject
git pull --ff-only
cd Sources/cases_3d/C3D_02_metal_sand_clean
bash scripts/run_mesh_only.sh
```

The guarded script runs `foamDictionary`, `blockMesh`, `snappyHexMesh -overwrite` with Foundation 14 `insidePoints` for **metal and mold only**, then exhaustive `checkMesh` and a **preliminary** STL-volume band check. It never executes `subsetMesh`, `splitMeshRegions` or CFD, and will not overwrite `~/OpenFOAM/C3D02_mesh`. A valid metal–mold interface and full removal of exterior cells remain **unverified**. [Detailed Spanish mesh guide](docs/C3D_02_MALLADO_INICIAL_20261112_ES.md).

---

## November 12, 2026 — verified OpenFOAM Foundation 14 lessons (3D reset)

**Current reference:** [Full Spanish command and incident guide](docs/OPENFOAM14_LECCIONES_C3D_20261112_ES.md), [scientific restart record](docs/C3D_REINICIO_20261112_ES.md). The clean source case is `Sources/cases_3d/C3D_02_metal_sand_clean` and **has not been run**.

| Failed invocation/assumption | Verified correction |
|---|---|
| `foamDictionary -entry castellatedMeshControls.insidePoints` | `-entry castellatedMeshControls/insidePoints` |
| `checkMesh -writeSets vtk` | `-writeSets -setFormat vtk`; for problematic surface sets use `-writeSurfaces -surfaceFormat vtk` |
| `subsetMesh keepMaterials -case ...` | `subsetMesh -case ... -cellSet keepMaterials -noFields` |
| `topoSet` without `system/controlDict` | Provide a controlDict in the target case |
| Re-run `subsetMesh` with a set from a pre-extraction mesh | **Do not**: cell IDs are stale after topology changes; rebuild a clean copy |
| `splitMeshRegions -disconnected` creates thermal contact | Not necessarily: it reported `No interfaces to add` |
| Basic `checkMesh` says `Mesh OK` | Run and interpret `-allGeometry -allTopology`; quality tests can still fail |
| `metal_to_surrounding` 5,334 mapped faces = metal–mold | **False**: surrounding included external volume; not a validated CHT interface |

In the local tests, `topoSet` worked but printed an OpenFOAM 14 deprecation warning suggesting `createZones`. A connected-mesh `splitMeshRegions -cellZones 'metal'` test created 5,334 `mappedWall` faces but both resulting meshes had 3 failed exhaustive checks and the second region was not pure sand. Local 3D tests do not constitute CFD execution. Material baselines **castIron**/**silica**, phase-change fvModels, gravity, and pressure reference are taken from C14; 3D mesh, patch names, `0/` and solver configuration must be validated separately.

---

# OpenFOAM Practical Command Manual — MasterProject / QuickCup

**Language:** [🇪🇸 Español](OPENFOAM_COMMAND_MANUAL_ES.md) | 🇬🇧 English | [↩ Language selector](OPENFOAM_COMMAND_MANUAL.md)

> Quick-use operational manual for the thesis project.
>
> **Goal:** find a task, copy the command from the code block, and paste it into the terminal without reconstructing the syntax every time.
>
> This manual is maintained **in parallel** with `PROJECT_AUDIT_LOG.md`:
> - **Audit Log:** what was done, why, evidence, results, and decisions.
> - **Command Manual:** how to reproduce the action step by step.

---

## Quick index

1. [Go to the main project folder](#1-go-to-the-main-project-folder)
2. [Check which folder I am in](#2-check-which-folder-i-am-in)
3. [List files and folders](#3-list-files-and-folders)
4. [Enter a case](#4-enter-a-case)
5. [Run a case with Allrun](#5-run-a-case-with-allrun)
6. [Clean a case with Allclean](#6-clean-a-case-with-allclean)
7. [Clean and rerun a case](#7-clean-and-rerun-a-case)
8. [Run several cases sequentially](#8-run-several-cases-sequentially)
9. [Watch the log while a case is running](#9-watch-the-log-while-a-case-is-running)
10. [Show the last lines of a log](#10-show-the-last-lines-of-a-log)
11. [Check whether a run reached End](#11-check-whether-a-run-reached-end)
12. [Search the log for serious errors](#12-search-the-log-for-serious-errors)
13. [Check log size and timestamp](#13-check-log-size-and-timestamp)
14. [Regenerate foamLog output](#14-regenerate-foamlog-output)
15. [Check timestep and time controls](#15-check-timestep-and-time-controls)
16. [Check PIMPLE correctors](#16-check-pimple-correctors)
17. [Case 6 and 7 recipes](#17-case-6-and-7-recipes)
18. [What Ctrl+C does](#18-what-ctrlc-does)
19. [Rules for clean comparisons](#19-rules-for-clean-comparisons)
20. [Open a case in ParaView](#20-open-a-case-in-paraview)
21. [Velocity-temperature line profiles — doctor's suggestion](#21-velocity-temperature-line-profiles--doctors-suggestion)
22. [Find a file inside the project](#22-find-a-file-inside-the-project)
23. [Check why Git ignores a file](#23-check-why-git-ignores-a-file)
24. [Pull and push repository changes](#24-pull-and-push-repository-changes)
25. [Deliberately add a Git-ignored file](#25-deliberately-add-a-git-ignored-file)
26. [Historical B2/C2 workflow](#26-historical-b2c2-workflow)

---

## 1. Go to the main project folder

### What it does
`cd` means **change directory**. This command takes you directly to the project root regardless of your current terminal location.

### Command

```bash
cd ~/OpenFOAM/MasterProject
```

### Go directly to the controlled buoyancy cases

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy
```

---

## 2. Check which folder I am in

### What it does
`pwd` means **print working directory**. It prints the full path of the current folder.

### Command

```bash
pwd
```

Expected example inside the controlled cases:

```text
/home/michel/OpenFOAM/QuickCup_Solidification/cases_controlled_buoyancy
```

---

## 3. List files and folders

### What it does
`ls` lists the contents of the current folder.

### Simple command

```bash
ls
```

### Detailed list with readable sizes

```bash
ls -lh
```

- `-l`: detailed listing.
- `-h`: human-readable sizes such as KB or MB.

---

## 4. Enter a case

First go to:

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy
```

### B6 — adaptive timestep

```bash
cd B6_adaptiveDt
```

### C6 — adaptive timestep

```bash
cd C6_adaptiveDt
```

### B7 — four outer correctors

```bash
cd B7_outer4
```

### C7 — four outer correctors

```bash
cd C7_outer4
```

### Go back one folder

```bash
cd ..
```

---

## 5. Run a case with Allrun

### What it does
`./Allrun` executes the `Allrun` script in the current case.

In the current controlled cases, the script runs:

1. `blockMesh`
2. `splitMeshRegions -cellZones all`
3. `foamMultiRun`
4. removes previous derived `logs/`
5. `foamLog log.foamMultiRun`
6. creates `buoyant.foam` for post-processing

### Command

```bash
./Allrun
```

**Important:** run it from inside the correct case folder.

---

## 6. Clean a case with Allclean

### What it does
`./Allclean` removes results generated by a previous run and returns the case to a clean state so it can be run again.

### Command

```bash
./Allclean
```

### When to use it
Use it before a run that you want to treat as a **new reproducible run**.

### Caution
Do not run it if you still need local results that have not been backed up.

---

## 7. Clean and rerun a case

### What it does
The `&&` operator runs the second command **only if the first one finishes successfully**.

### Command

```bash
./Allclean && ./Allrun
```

This means:

1. clean;
2. if cleaning succeeds;
3. run the case.

---

## 8. Run several cases sequentially

### What it does
Parentheses create a **subshell**. Each case enters its own folder, runs there, and when the subshell ends the parent shell is still in the folder from which the block was launched.

Therefore, if you start in `cases_controlled_buoyancy`, **do NOT use `../C6_adaptiveDt` for the second case**. After the first subshell ends, you are already back in `cases_controlled_buoyancy`.

### First go to the correct folder

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy
```

### Run B6 → C6 → B7 → C7

```bash
(cd B6_adaptiveDt && ./Allclean && ./Allrun) && \
(cd C6_adaptiveDt && ./Allclean && ./Allrun) && \
(cd B7_outer4 && ./Allclean && ./Allrun) && \
(cd C7_outer4 && ./Allclean && ./Allrun)
```

### If B6 already finished and C6, B7, and C7 remain

```bash
(cd C6_adaptiveDt && ./Allclean && ./Allrun) && \
(cd B7_outer4 && ./Allclean && ./Allrun) && \
(cd C7_outer4 && ./Allclean && ./Allrun)
```

### Why sequential instead of parallel
For project comparisons, it is preferable that cases do not compete for CPU, RAM, or I/O at the same time. This reduces an unnecessary source of variation in computational timing.

---

## 9. Watch the log while a case is running

### What it does
`tail -f` shows the last lines of a file and keeps displaying new lines as they are written.

It is especially useful from a **second terminal** while the solver continues running in the first one.

### Example: watch B6

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy/B6_adaptiveDt
tail -f log.foamMultiRun
```

### Stop the live view
Press:

```text
Ctrl+C
```

If `tail -f` is running in a second terminal, this stops **only tail**, not the solver running in the first terminal.

---

## 10. Show the last lines of a log

### What it does
`tail -n 30` shows only the last 30 lines of the file and exits immediately.

### Command

```bash
tail -n 30 log.foamMultiRun
```

You can replace `30` with another number.

---

## 11. Check whether a run reached End

### Quick method

```bash
tail -n 20 log.foamMultiRun
```

A completed run should normally show `End` near the end.

### Search explicitly for End

`grep` searches for lines containing a text pattern. `-n` also prints the line number.

```bash
grep -n "^End" log.foamMultiRun
```

If nothing appears, do not automatically assume the run completed correctly: inspect the final lines and search for errors.

---

## 12. Search the log for serious errors

### What it does
`grep -E` lets you search for several patterns at once using an extended expression.

### Command

```bash
grep -nE "FOAM FATAL|Segmentation fault|Floating point|Killed" log.foamMultiRun
```

If it returns no lines, none of those texts were found.

### Search for warnings

```bash
grep -ni "warning" log.foamMultiRun
```

- `-i`: ignore uppercase/lowercase differences.

---

## 13. Check log size and timestamp

### What it does
This helps confirm that you are looking at the correct file and distinguish a new run from an older log.

### Command

```bash
ls -lh --time-style=long-iso log.foamMultiRun
```

It shows:

- permissions;
- size;
- date;
- time;
- filename.

---

## 14. Regenerate foamLog output

### What it does
`foamLog` extracts time series from `log.foamMultiRun` for post-processing: residuals, Courant number, continuity, iterations, execution times, and more.

Before regenerating them, it is useful to remove the previous `logs/` folder so old and new derived data are not mixed.

### Safe command from inside the case

```bash
rm -rf logs
foamLog log.foamMultiRun
```

### In one line

```bash
rm -rf logs && foamLog log.foamMultiRun
```

### What `rm -rf logs` means
- `rm`: remove.
- `-r`: remove a directory and its contents recursively.
- `-f`: do not ask for confirmation.

**Caution:** use `pwd` first to verify that you are inside the correct case before using `rm -rf`.

---

## 15. Check timestep and time controls

### What it does
Quickly displays the most important time-control parameters from `system/controlDict` without opening the full file.

### Command

```bash
grep -E "^[[:space:]]*(endTime|deltaT|adjustTimeStep|maxCo|maxDeltaT)" system/controlDict
```

For B6/C6, the current expected configuration is equivalent to:

```text
endTime         10;
deltaT          0.001;
adjustTimeStep  yes;
maxCo           0.25;
maxDeltaT       0.1;
```

---

## 16. Check PIMPLE correctors

### What it does
Quickly displays the relevant corrector settings configured in `system/fvSolution`.

### Command

```bash
grep -E "nOuterCorrectors|nCorrectors|nNonOrthogonalCorrectors|nEnergyCorrectors" system/fvSolution
```

Configurations currently studied:

- B3/C3: `nOuterCorrectors 2`
- B4/C4: `nEnergyCorrectors 2`
- B5/C5: `nOuterCorrectors 3`
- B6/C6: B5/C5 base + `adjustTimeStep yes`
- B7/C7: `nOuterCorrectors 4`, fixed timestep

---

## 17. Case 6 and 7 recipes

### Run only B6

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy/B6_adaptiveDt
./Allclean && ./Allrun
```

### Run only C6

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy/C6_adaptiveDt
./Allclean && ./Allrun
```

### Run only B7

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy/B7_outer4
./Allclean && ./Allrun
```

### Run only C7

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy/C7_outer4
./Allclean && ./Allrun
```

### Run C6, B7, and C7 after B6 has already finished

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy
(cd C6_adaptiveDt && ./Allclean && ./Allrun) && \
(cd B7_outer4 && ./Allclean && ./Allrun) && \
(cd C7_outer4 && ./Allclean && ./Allrun)
```

---

## 18. What Ctrl+C does

`Ctrl+C` sends an interrupt to the process running in **that terminal**.

### If the solver is running in that terminal
It can stop the simulation.

### If you are only watching `tail -f` in a second terminal
It stops only the live `tail` view.

**Practical rule:** before pressing `Ctrl+C`, check which process is active in that terminal window.

---

## 19. Rules for clean comparisons

1. Clean the case before a run that will be used in a comparison.
2. Do not reuse old `logs/` after generating a new `log.foamMultiRun`.
3. Check the date and size of `log.foamMultiRun` whenever there is doubt.
4. Confirm that the solver reached `End`.
5. Search for `FOAM FATAL`, segmentation faults, floating-point exceptions, and killed processes.
6. When comparing computational cost, avoid running the compared cases at the same time.
7. Change one main numerical variable per test whenever possible.
8. Record every relevant change in `PROJECT_AUDIT_LOG.md` as well.

---


## 20. Open a case in ParaView

### Origin
This command was already used in the project's historical B2/C2 cases.

### What it does
`paraFoam -builtin` prepares/opens the OpenFOAM case in ParaView using the built-in reader. The `&` leaves ParaView running in the background and returns control of the terminal.

### Command

```bash
paraFoam -builtin &
```

In earlier cases this workflow could create a `.foam` file, for example `C2_test.foam`.

---

## 21. Velocity-temperature line profiles — doctor's suggestion

### Context
The doctor suggested obtaining **velocity–temperature profiles** in OpenFOAM, referred to in the conversation as “plotline”. The post-processing workflow developed for that request uses line sampling in the metal region.

### Run post-processing on the latest time

```bash
foamPostProcess -region metal -solver fluid -latestTime
```

### Meaning
- `-region metal`: operate on the `metal` region.
- `-solver fluid`: use the fluid-solver context for post-processing.
- `-latestTime`: process only the latest available time.

### Sampling elements previously considered
The line-profile setup included concepts/configuration elements such as:

```text
lineUniform
graphUniform
graphCell
fields (U T phaseChangeSource:alpha1);
```

These are sampling-configuration elements, **not independent terminal commands**. The full recipe will be preserved here once the project's final sampling dictionary is fixed.

---

## 22. Find a file inside the project

### What it does
`find` recursively searches folders and subfolders for matching names.

### Historical command used

```bash
find . -name "openfoam-solidification.agent.md"
```

### Meaning
- `.`: start from the current folder.
- `-name`: match an exact filename.

---

## 23. Check why Git ignores a file

### What it does
`git check-ignore -v` reports whether a path is ignored and shows which `.gitignore` rule caused it.

### Historical command used

```bash
git check-ignore -v Sources/cases_buoyancy/B2_test/10
```

This is useful when a result exists on your computer but does not appear as a file available to commit.

---

## 24. Pull and push repository changes

### Pull remote changes first

```bash
cd ~/OpenFOAM/MasterProject
git pull
```

### Check what changed

```bash
git status
```

### Stage all changes

```bash
git add -A
```

### Create the commit

```bash
git commit -m "Describe the change here"
```

### Push to GitHub

```bash
git push origin main
```

### Complete workflow

```bash
cd ~/OpenFOAM/MasterProject
git pull
git status
git add -A
git commit -m "Describe the change here"
git push origin main
```

**Important:** inspect `git status` before `git add -A` so you do not accidentally version large simulation output or unwanted files.

---

## 25. Deliberately add a Git-ignored file

### What it does
`git add -f` forces Git to stage a path even if a `.gitignore` rule normally excludes it.

### Template

```bash
git add -f Sources/cases_controlled_buoyancy/<CASE>/postProcessing/<PATH>
```

Replace `<CASE>` and `<PATH>` with the real path.

### Caution
Use this only when you **deliberately** want to version that result. Do not force entire result folders without checking their size and usefulness.

---

## 26. Historical B2/C2 workflow

These commands appeared in the early buoyancy-case tests and remain useful as a basic recipe.

### C2 example

```bash
cd ~/OpenFOAM/MasterProject/cases_buoyancy/C2_test
./Allclean
./Allrun
paraFoam -builtin &
```

### B2 example

```bash
cd ~/OpenFOAM/MasterProject/cases_buoyancy/B2_test
./Allclean
./Allrun
paraFoam -builtin &
```

### Useful historical error
If you run `cd ..` and then execute:

```bash
./Allclean
```

from a folder that does not contain that script, Bash returns `No such file or directory`. Use `pwd` and `ls` before running scripts whenever your location is uncertain.

---

## Sections to be added as the project grows

This manual will expand with commands actually used in the thesis, including:

- residual extraction and comparison;
- PIMPLE sub-iteration tracking;
- Courant number and adaptive timestep;
- temperature and liquid-fraction sampling;
- B vs C comparison;
- post-processing;
- ParaView;
- probes;
- spatial profiles;
- safe creation and cloning of new cases;
- mesh validation;
- project-specific Git commands when useful for reproducibility.

The rule is: **if we use a reusable command during the project, it gets documented here with an explanation and a copy-ready block.**


---

## NARANJA workflow — synchronize local results before documentation

**NARANJA** is the safety workflow used when the local computer contains simulation results newer than GitHub.

Required order:

1. **Local/PC first.** Preserve and version valid results already present on the computer.
2. **GitHub second.** Integrate remote changes without using `force push`.
3. **Analysis.** Use the synchronized repository as the source of truth for metric extraction.
4. **Documentation last.** Update the Audit Log, README, and Command Manual only after the real results are present on GitHub.

Standard workflow from the repository root:

```bash
git add -A
git commit -m "results: sync local simulation outputs"
git pull --rebase origin main
git push origin main
```

If `git commit` reports `nothing to commit`, continue with `git pull --rebase origin main` and `git push origin main`.

### Important note about `.gitignore`

`git add -A` **does not add newly ignored files**. In this project, calculated time directories and most of `postProcessing/` are deliberately ignored to prevent repository bloat.

If an ignored output is scientifically worth preserving, first choose the useful lightweight subset and then add only that path deliberately (for example via a `.gitignore` exception or, for a one-off case, `git add -f <path>`). Do not force-add all calculated time directories automatically.

### Do not use

Do not use `git push --force` to resolve a non-fast-forward rejection when valid local results exist. Prefer `git pull --rebase` after committing the local changes.


## Synchronizing final run results with Git (NARANJA workflow)

When an OpenFOAM batch is run on the local workstation and versionable outputs must become the new source of truth:

1. Preserve valid local results first.
2. Stage and commit versionable logs/results.
3. Integrate newer remote commits afterward with `git pull --rebase`.
4. Push with `git push`.
5. Only then update audit logs, manuals, or analysis conclusions.

Example:

```bash
git add -A
git commit -m "results: sync remaining local controlled-case data"
git pull --rebase origin main
git push origin main
```

Do not use `force push` merely to resolve an ahead remote. This workflow prevents newer remote documentation from replacing or confusing simulation results that still exist only on the local workstation.


---

## Validating the `solidificationMeltingSource` diagnostic

The `solidificationMeltingMomentumDiagnostics` block is included in `system/researchDiagnostics` for the controlled V3–V7 cases. It does not change the case physics; it only writes derived fields during solver execution.

After synchronizing:

```bash
cd ~/OpenFOAM/MasterProject
git pull origin main
```

Validate B7 and C7 before rerunning the full matrix.

Check that the block is present:

```bash
grep -n "solidificationMeltingMomentumDiagnostics" \
  Sources/cases_controlled_buoyancy/B7_outer4/system/researchDiagnostics

grep -n "solidificationMeltingMomentumDiagnostics" \
  Sources/cases_controlled_buoyancy/C7_outer4/system/researchDiagnostics
```

During the run, inspect:

```bash
grep "solidificationMelting diagnostics" log.foamMultiRun
```

After a valid write, the `metal` time directories should contain fields including:

```text
phaseChangeDarcyCoeff
phaseChangeDarcyAcceleration
phaseChangeBuoyancyAcceleration
pRghAcceleration
phaseChangeDragToBuoyancy
phaseChangeDragToPressure
```

Quick interpretation:

- `phaseChangeDarcyCoeff` [1/s]: local mushy-zone damping strength.
- `magPhaseChangeDarcyAcceleration` [m/s²]: Darcy deceleration magnitude.
- `magPhaseChangeBuoyancyAcceleration` [m/s²]: local model buoyancy acceleration.
- `magPRghAcceleration` [m/s²]: acceleration scale associated with the `p_rgh` gradient.
- `phaseChangeDragToBuoyancy`: Darcy-damping to buoyancy ratio.
- `phaseChangeDragToPressure`: Darcy-damping to pressure-gradient ratio.

Do not interpret very large ratios near nearly-zero denominators in isolation; inspect the absolute magnitudes and liquid fraction as well.


### `fvCFD.H` compilation error in coded function objects

If the log shows:

```text
fatal error: fvCFD.H: No such file or directory
Failed wmake "dynamicCode/..."
```

do not treat it as a solver failure. It is a dynamic-code compilation issue. In this project, it was corrected by replacing the aggregate `fvCFD.H` include with specific OpenFOAM Foundation v14-compatible headers.

After synchronizing the fix, clean and rerun B7:

```bash
cd ~/OpenFOAM/MasterProject
git pull origin main
cd Sources/cases_controlled_buoyancy/B7_outer4
./Allclean
./Allrun
```


### Foundation v14 `timeName()` and `gMax(...).value()` errors

If dynamic-code compilation reports:

```text
no matching function for call to Foam::Time::timeName() const
request for member 'value' ... gMax ... non-class type 'double'
```

use the API currently adopted by this project:

```cpp
m.time().timeName(m.time().timeOutputValue())
gMax(field)
```

rather than:

```cpp
m.time().timeName()
gMax(field).value()
```


## Post-process momentum diagnostics without rerunning CFD

Controlled cases B3–B7/C3–C7 include `system/momentumPostProcessing`. If calculated time directories already exist, the compact tables and profiles can be generated without repeating the simulation:

```bash
cd <case>
foamPostProcess \
    -region metal \
    -dict system/momentumPostProcessing \
    -time '0:' \
    -fields '(phaseChangeSolidFraction phaseChangeDarcyCoeff phaseChangeModelDeltaT phaseChangeDarcyAcceleration phaseChangeBuoyancyAcceleration pRghAcceleration magPhaseChangeDarcyAcceleration magPhaseChangeBuoyancyAcceleration magPRghAcceleration phaseChangeDragToBuoyancy phaseChangeDragToPressure)'
```

Outputs are written under `postProcessing/` and are intentionally tracked by Git.

For future runs, `Allrun` performs this stage automatically after `foamMultiRun` when the solver log reached `End`.


To regenerate this post-processing for all existing controlled cases without rerunning CFD:

```bash
cd ~/OpenFOAM/MasterProject/cases_controlled_buoyancy
sh postprocess_momentum_all.sh
```

Each case stores the post-processing console output in `log.momentumPostProcess`.


Multi-region note: function objects used with `foamPostProcess` must explicitly declare `region metal;`; passing `-region metal` on the command line is not sufficient if the object otherwise resolves the default region `region0`.

---

## 27. Active research audit agents and postprocessing (2026-10-08)

**Strict ownership:** the user performs every OpenFOAM Foundation 14 simulation on their laptop, then pushes output evidence to GitHub. No GitHub workflow, agent or auditing helper should install or run OpenFOAM, Allrun, foamMultiRun or blockMesh.

The `.github/workflows/quickcup-research-audit.yml` workflow attempts to inspect already-committed case logs, postProcessing outputs, functionObject definitions, and the inventory. It produces an audit report, not CFD results or automatic physical validation.

To inspect all previously pushed cases manually (read-only; run from repository root):

```bash
python3 Analysis/analysis_tools/audit_pushed_results.py --all
```

- `python3` runs the Python analysis helper.
- `--all` includes all controlled cases rather than only those changed in the last git push.
- Output reports go to `Analysis/analysis_results/agent_checks/post_push/report.md` and `report.json`, or a GitHub Actions artifact.

Check functionObject declarations and documentation coverage:

```bash
python3 Analysis/analysis_tools/audit_postprocessing_config.py --strict
```

A missing Git-tracked result does not prove a local simulation never happened. A present result alone does not prove physical validity, numerical convergence or experimental agreement. Investigate completeness, per-face phi, residuals, conservation and units before claiming scientific conclusions.

The four .github/agents definitions are agent instructions, not independent always-running AI. The deterministic post-push checks require a successful GitHub Actions job; inspect the actual workflow status. After a push, synchronize case notes, ES/EN logs, manuals, guide, scientific analysis and registry through MAZAPÁN without running a new simulation.


---

## Operational appendix — C3D-01 / Plan D (10 November 2026)

**Provenance:** [complete geometry and local-mesh evidence register](docs/C3D_01_ESTADO_REAL_20261110_ES.md). The local `C3D01_snappy_NTC8Dj` trial produced **1,505,847 cells** but **failed two `checkMesh` checks**. It is NOT an accepted metal–sand multiregion mesh or a CFD simulation.

### A. Inspect versioned STL geometry without changing it

```bash
source /opt/openfoam14/etc/bashrc
cd ~/OpenFOAM/MasterProject/cases_3d/C3D_01_metal_mold
sha256sum constant/geometry/{metal,mold,mold_repaired}.stl
surfaceCheck -checkSelfIntersection constant/geometry/metal.stl
surfaceCheck -checkSelfIntersection constant/geometry/mold_repaired.stl
```

The original metal/mold STL and the repaired mold are **already committed to GitHub**. Preserve original source files; for independent diagnostic `problemFaces`, run from separate output folders with absolute STL paths.

### B. Examine the existing laptop trial (without re-meshing)

```bash
source /opt/openfoam14/etc/bashrc
TRIAL="$HOME/OpenFOAM/C3D01_snappy_NTC8Dj"
foamDictionary "$TRIAL/system/snappyHexMeshDict" -entry geometry
foamDictionary "$TRIAL/system/snappyHexMeshDict" -entry castellatedMeshControls/refinementSurfaces
foamDictionary "$TRIAL/system/snappyHexMeshDict" -entry castellatedMeshControls/refinementRegions
grep -Ei 'cells:|face tets|concave cells|Failed|non-orthogonality|skewness' "$TRIAL/log.checkMesh.final"
```

The generated dictionary assigned `cellZone metal` (383,788 cell labels), but **neither its physical volume nor its CHT interface is proven**. The global mesh volume was 242.201 cm³, essentially the entire background box. `checkMesh` found 23 faulty face-tet decompositions and 6,974 concave cells.

### C. Foundation 14 usage and safeguards

- `snappyHexMeshConfig` does **not** support `-case`. Enter the trial directory before invoking it.
- Do not enable `set -u` before sourcing `/opt/openfoam14/etc/bashrc`; an unset `ZSH_NAME` caused the reported failure.
- The first local trial used **temporary meter-scaled COPIES** created by `surfaceTransformPoints`. For the next configuration, prefer original STL coordinates in millimetres with `units [mm];` in the **geometry entries** of a handcrafted Foundation 14 `snappyHexMeshDict`. This native-units configuration **has now been executed** in the second local `C3D01_castellated_7X7rLt` trial with `snap false` and `addLayers false`: 1,505,826 cells, maximum non-orthogonality 25.2394°, skewness 0.333333, `Face tets OK`, but **21,353 concave cells and 1 failed `checkMesh` check**. It is **not** an accepted CFD mesh. Never double scale.
- Do not run `splitMeshRegions` or the solidification solver until metal/sand zones, interfaces, volumes and mesh quality have passed. Keep all original meshing and CFD results.

**Git:** original STLs were introduced in `e391f7591`; the repaired mold and geometric verification logs in `06426781f`. Full `snappyHexMesh` trial logs remain only on the researcher's laptop; GitHub does not execute CFD.

### D. Material subsetting with subsetMesh (Foundation 14)

**Observed CLI failure, 10 November 2026:** the positional form `subsetMesh materialVolume -case ...` produces `Wrong number of arguments, expected 0 found 1`. Foundation 14 requires the explicit `-cellSet materialVolume` option. `-overwrite` is deprecated/default; `-noFields` skips field mapping for this mesh-only trial.

```bash
source /opt/openfoam14/etc/bashrc
CASE="$HOME/OpenFOAM/C3D01_materials_H0qgJN"
subsetMesh -case "$CASE" -cellSet materialVolume -noFields > "$CASE/log.subsetMesh" 2>&1
checkMesh -case "$CASE" -allGeometry -allTopology -writeSets > "$CASE/log.checkMesh" 2>&1 || true
grep -Ei 'cells:|Number of regions:|non-orthogonality|skewness|face tets|concave cells|Failed|Mesh OK' "$CASE/log.checkMesh"
```

Diagnostic material recut only: does **not** by itself establish CHT patches or CFD-ready mesh quality.

## E. Executed C3D-01 OpenFOAM command history (2026-11-10)

The earlier sections document historical B/C simulation commands; this section captures the **actual 3D metal+mold experiments** and distinguishes **EXECUTED** from **PROPOSED**. Numeric evidence comes from the researcher's Ubuntu WSL terminal, transcribed in the [C3D-01 research log](docs/C3D_01_ESTADO_REAL_20261110_ES.md). Full mesh/log output is still local, **not** published on GitHub.

| Utility | What was done | Status |
|---|---|---|
| `source /opt/openfoam14/etc/bashrc` | Load Foundation 14 environment | **EXECUTED**; source before using `set -u` |
| `surfaceCheck`, `surfacePointMerge`, `surfaceInertia` | Inspect and repair STL; measure geometry volume | **EXECUTED**; retain original CAD |
| `foamDictionary` | Read 3D snappy geometry/refinement/points; set `snap false`, `addLayers false` in copied trial | **EXECUTED** |
| `blockMesh`, `snappyHexMesh` | Background mesh and two trial variants (snapped vs native-mm castellated) | **EXECUTED**, neither accepted |
| `checkMesh` | Diagnose quality; export defect `vtk` using `-writeSurfaces -surfaceFormat vtk -writeSets` | **EXECUTED** |
| `topoSet` | `boxToCell`, `surfaceToCell`, `zoneToCell`, `cellToCell` for geometric classification and union | **EXECUTED** |
| `subsetMesh -cellSet materialVolume -noFields` | Material-only diagnostic subset | **EXECUTED**; positional `subsetMesh materialVolume` fails in Foundation 14 |
| `splitMeshRegions -disconnected -noFields` | Split disconnected components on independent trial copy | **EXECUTED**; outputs `No interfaces to add` |
| `splitMeshRegions -cellZones 'metal'` | Investigate original connected cellZone interfaces | **PROPOSED, not executed** |

### Commands already used for inspection and quality export

```bash
source /opt/openfoam14/etc/bashrc
TRIAL="$HOME/OpenFOAM/C3D01_snappy_NTC8Dj"
DICT="$TRIAL/system/snappyHexMeshDict"
foamDictionary "$DICT" -entry geometry
foamDictionary "$DICT" -entry castellatedMeshControls/refinementSurfaces
foamDictionary "$DICT" -entry castellatedMeshControls/refinementRegions
foamDictionary "$DICT" -entry castellatedMeshControls/insidePoints
foamDictionary "$DICT" -entry snapControls
# Completed on the actual laptop; do not repeat just to reproduce the result:
# checkMesh -case "$TRIAL" -allGeometry -allTopology -writeSurfaces -surfaceFormat vtk -writeSets
find "$TRIAL/postProcessing/checkMesh" -name '*.vtk' -print
```

### Read back the already-created material subset

```bash
source /opt/openfoam14/etc/bashrc
CASE="$HOME/OpenFOAM/C3D01_materials_H0qgJN"
grep -Ei 'cells:|Number of regions:|Total volume|face tets|small determinant|concave cells|Failed' "$CASE/log.checkMesh"
cat "$CASE/constant/polyMesh/boundary"
```

The **completed material subset** has **1,209,777 cells; 151.230 cm³; 15 concave cells; 8 poor face tets; 17 small-determinant cells; 3 failed checks**. `oldInternalFaces` (8,384 faces) is **not** an automatically paired thermal interface. Do not run `subsetMesh` again on this already-trimmed mesh; copy the original first.

### Read back the already-created two-region split

```bash
source /opt/openfoam14/etc/bashrc
CASE="$HOME/OpenFOAM/C3D01_regions_Xd1POM"
# splitMeshRegions -case "$CASE" -disconnected -noFields # ALREADY EXECUTED; DO NOT REPEAT
for REGION in region1 region2; do
    grep -Ei 'cells:|Total volume|face tets|small determinant|concave cells|Failed' "$CASE/log.checkMesh.$REGION"
    cat "$CASE/constant/$REGION/polyMesh/boundary"
done
grep -Ei 'No interfaces to add|Region|nCells' "$CASE/log.splitMeshRegions"
```

**Observed results:** `region1`, likely sand mold, **825,994 cells**, 103.256 cm³, 6 poor face tets, 14 low determinants, 15 concave cells, **3 failed checks**; `region2`, likely metal, **383,783 cells**, 47.9735 cm³, 2 poor face tets, 3 low determinants, **2 failed checks**. Log explicitly says **`No interfaces to add`**; **NO coupled heat-transfer patches** were constructed. `-cellZones 'metal'` remains an **untested next-step proposal**; it is not evidence of a fix. C14 remains the 2D baseline and J0/G1 remain open. **No CFD solver was run.**
