# File steward: repository file audit

All tracked files classified; Markdown/text docs inspected with size cap. Binary/research-content validity and untracked files not assessed.
No file is auto-deleted or declared unused.

## Coverage

Tracked: 43552; classified: 43547; readable documents: 289; above read cap: 1; findings: 547.

## File roles

| Role | Count |
|---|---:|
| agent | 9 |
| analysis_tool | 1 |
| bitacora | 7 |
| config | 47 |
| data | 43 |
| document | 235 |
| index | 48 |
| license | 1 |
| simulation_case_file | 141 |
| simulation_input | 2683 |
| simulation_log | 3264 |
| simulation_output | 36203 |
| source | 188 |
| test | 88 |
| text_metadata | 1 |
| unknown | 545 |
| web_ui | 1 |
| workflow | 42 |

## Findings (human review required)

- **REVIEW / POTENTIAL_UNLOGGED_CHANGES** PROJECT_AUDIT_LOG_EN.md: 38 implementation/config paths changed since this log's last commit; examples: .github/workflows/c3d05-b-c14-native-fluid-solid-q.yml, .github/workflows/c3d05-b-published-profile-analysis.yml, .github/workflows/fs-c01-case-integrity.yml, .github/workflows/granada-bfs01-vof.yml, .github/workflows/granada-boundary-spatial.yml, .github/workflows/granada-energy-phase-evidence.yml. Next: Inspect diffs and reconcile only meaningful decisions/results in the canonical log (ID e7c8536eaf96a1bd)
- **REVIEW / POTENTIAL_UNLOGGED_CHANGES** PROJECT_AUDIT_LOG_ES.md: 38 implementation/config paths changed since this log's last commit; examples: .github/workflows/c3d05-b-c14-native-fluid-solid-q.yml, .github/workflows/c3d05-b-published-profile-analysis.yml, .github/workflows/fs-c01-case-integrity.yml, .github/workflows/granada-bfs01-vof.yml, .github/workflows/granada-boundary-spatial.yml, .github/workflows/granada-energy-phase-evidence.yml. Next: Inspect diffs and reconcile only meaningful decisions/results in the canonical log (ID 2899ede82878ecdb)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/cellToRegion: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 64db550b4d83bc45)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/CoCell: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 7da9adcf03eaab44)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/T: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 3c210205152f7997)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/U: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 0894a4e8b5b6faba)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/alphat: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 08d011597df5b91d)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/coolingRate: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 374e1fec294cbf6a)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/dAlphaLdt: No reliable purpose category from path. Next: Declare role after reviewing usage (ID be41c80042c65ddf)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/dTdt: No reliable purpose category from path. Next: Declare role after reviewing usage (ID bb3f8b426e103a49)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/energyAdvectiveFlux: No reliable purpose category from path. Next: Declare role after reviewing usage (ID eaad5d492f72a286)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/energyFlux: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 8bcb3a8eb51e3156)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/epsilon: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e589066fa2d2339d)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/flowType: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 9182f93dcf9299cc)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/gradRho: No reliable purpose category from path. Next: Declare role after reviewing usage (ID cb92938e66e2df3c)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/gradT: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e256aa7938c1dbf9)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/heatFlux: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 321741c213434014)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/k: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 64ec54becbbd0682)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/latentHeat: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 112270960f42e5e2)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/latentHeatRateVol: No reliable purpose category from path. Next: Declare role after reviewing usage (ID aaf5461acda1a158)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/magGradRho: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 364ee22101d4bd9e)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/magGradT: No reliable purpose category from path. Next: Declare role after reviewing usage (ID ab547c7b3217ae6f)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/magPRghAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID bba02c2f67dd469b)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/magPhaseChangeBuoyancyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 853bc63856938f89)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/magPhaseChangeDarcyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID b7e049f5156740ae)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/magSqrDevGradU: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 8800e98d7820460b)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/nut: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 4f29bca99c3c9b42)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/omega: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 3836d7a9c94fb6a3)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/p: No reliable purpose category from path. Next: Declare role after reviewing usage (ID d0d8ab7c37346b9c)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/pRghAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID d5e69a3fac97502a)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/p_rgh: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 506e63cfa47ccc6a)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeBuoyancyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID aea16340c4fd1f48)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeBuoyancySu: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 3dc5dbd73fd5b17c)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeDarcyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 051a7d77141c658d)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeDarcyCoeff: No reliable purpose category from path. Next: Declare role after reviewing usage (ID b221cf3891487fd3)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeDarcySp: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 36363484f03f0155)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeDragToBuoyancy: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 419e2b057a7c4f9d)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeDragToPressure: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 815c78ce9eb0a574)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeModelDeltaT: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 63ec60277df23fc7)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeSolidFraction: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 635a28fb96bb54e4)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/phaseChangeSource:alpha1: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 8f8a0d24372a8a2f)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/solidificationRate: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2c5890a8fb6580db)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/metal/vorticity: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 1ddd7785813c977a)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/0/mold/T: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a28cca34c567f961)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/cellToRegion: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 0ceb658049165e25)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/metal/fvModels: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e9908af1495b23b3)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/metal/g: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 3567b573515fda23)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/metal/materials/castIron: No reliable purpose category from path. Next: Declare role after reviewing usage (ID ae74c33e422cfc6c)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/metal/momentumTransport: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e2c5caf9a8499cc0)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/metal/pRef: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 8f402530d0e26622)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/metal/physicalProperties: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 6d4ff9a8bac7ca29)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/mold/materials/silica: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 83e570b066ea7cd2)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/mold/materials/steel4140: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2a162f76cc839d20)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/mold/materials/steel4140cons: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 13faa233c4e52a79)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/constant/mold/physicalProperties: No reliable purpose category from path. Next: Declare role after reviewing usage (ID c49476f5e33d6510)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/blockMeshDict: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 66db805ce072d07d)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/compactNearTop: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e1f02ecc42f7c581)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/controlDict: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 26fa7cb6f4703dd7)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/createZonesDict: No reliable purpose category from path. Next: Declare role after reviewing usage (ID bab7820de3b04e65)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/decomposeParDict: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 65e6dcf8b0ad61e5)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/functions: No reliable purpose category from path. Next: Declare role after reviewing usage (ID fd413b9841802a87)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/fvSolution: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 82c218fd79107842)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/lineProfiles: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 5cffa8769996013a)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/lineProfilesDict: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a514921636bc21ab)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/metal/fvSchemes: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a7bd512309fde2e6)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/metal/fvSolution: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a5373e92993e502f)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/mold/fvSchemes: No reliable purpose category from path. Next: Declare role after reviewing usage (ID dd0896d56c0aa377)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/mold/fvSolution: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 5e27ade1ee21e88a)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/momentumPostProcessing: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 841f151dc4d4c0c0)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/researchDiagnostics: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2f8cefa288c8957f)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Capped/system/topSurfaceFlowPostProcessing: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 1c7b769e8b8c865f)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/cellToRegion: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2dec84797cc97cc8)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/CoCell: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 215e0ff4cc3388a8)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/T: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 44bdf287091794f7)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/U: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 87878e2e576500e0)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/alphat: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 398be568a7787679)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/coolingRate: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 96dac37ffcc83d14)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/dAlphaLdt: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a363977797797480)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/dTdt: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 693de90952b28e2e)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/energyAdvectiveFlux: No reliable purpose category from path. Next: Declare role after reviewing usage (ID c7263fc8528a86dc)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/energyFlux: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 296c8283565f31ca)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/epsilon: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e17753f32754eb32)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/flowType: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 996d2e4ee374f52e)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/gradRho: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 597c0ee8bb6d9be4)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/gradT: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 436e5f5cb6f93156)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/heatFlux: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 24c95cababd04d6c)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/k: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2ca8a8f12d8fd1ba)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/latentHeat: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 9bdf8bcab9a59a12)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/latentHeatRateVol: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 21fcf111569b35f3)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/magGradRho: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a0678a75e61d868e)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/magGradT: No reliable purpose category from path. Next: Declare role after reviewing usage (ID eb2dc7a8f30ffa67)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/magPRghAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID a8daaef0518265c6)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/magPhaseChangeBuoyancyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID ded59350d8bc5c18)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/magPhaseChangeDarcyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID c4e2faf7238c5181)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/magSqrDevGradU: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 39c09f98544ec61e)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/nut: No reliable purpose category from path. Next: Declare role after reviewing usage (ID d82fc9b20003a4cc)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/omega: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 4f3d1b968841b7c0)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/p: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 87754cba3d24ca99)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/pRghAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 08cda5e91c2718c0)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/p_rgh: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 283f4fef840603e3)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeBuoyancyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 54f18b36be3b6229)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeBuoyancySu: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 06958fced71eef43)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeDarcyAcceleration: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 637c216f36cfacf0)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeDarcyCoeff: No reliable purpose category from path. Next: Declare role after reviewing usage (ID fdfa418426ea5603)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeDarcySp: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 84862854b6446347)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeDragToBuoyancy: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 027243affe039089)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeDragToPressure: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 082679507e443379)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeModelDeltaT: No reliable purpose category from path. Next: Declare role after reviewing usage (ID cf443fc11a0bd8b9)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeSolidFraction: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 4e14ebe4e8d9c886)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/phaseChangeSource:alpha1: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2a65bdd684d812c4)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/solidificationRate: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 73fdb9c0567e13e5)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/metal/vorticity: No reliable purpose category from path. Next: Declare role after reviewing usage (ID c4d38df4825fc2f5)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/0/mold/T: No reliable purpose category from path. Next: Declare role after reviewing usage (ID ed322822fe7fcb98)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/cellToRegion: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 72de127aab88e628)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/metal/fvModels: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 8ca98cab60cba75d)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/metal/g: No reliable purpose category from path. Next: Declare role after reviewing usage (ID efd9ef21d55cd7f1)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/metal/materials/castIron: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 0469152151414113)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/metal/momentumTransport: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 2d749fea1d3c8a16)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/metal/pRef: No reliable purpose category from path. Next: Declare role after reviewing usage (ID 614f7c1d6751bdab)
- **REVIEW / UNKNOWN_PURPOSE** Simulations/2D/B14/Adaptive-Uncapped/constant/metal/physicalProperties: No reliable purpose category from path. Next: Declare role after reviewing usage (ID e86824cb7bc0839e)
Remaining 427 in complete JSON.

Complete path → purpose/role/certainty list lives in FILE_GOVERNANCE.json. SUMMARY.json has counts only for master polling.
A dated file, duplicate, or suspicious name is an **investigation candidate**, not unwanted material.
No historical science cases, audit logs or evidence may be deleted automatically.
