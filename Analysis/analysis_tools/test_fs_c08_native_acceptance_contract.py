"""Static native FS-C08 acceptance contract regressions; no CFD."""
from pathlib import Path
import unittest

NATIVE = Path(__file__).resolve().parents[2] / "Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/native"

class NativeAcceptanceContract(unittest.TestCase):
    def source(self, name):
        return (NATIVE / name).read_text(encoding="utf-8")

    def test_gas_sources_rejected_in_both_assemblies(self):
        for name in ("fsC08ConservativeVoF.C", "fsC08PressureCorrector.C"):
            with self.subTest(name=name):
                s = self.source(name)
                self.assertIn("!std::isfinite(gasSource[i]) || gasSource[i]!=scalar(0)", s)
                self.assertLess(s.index("unsupported volumetric gas mass source"), s.index("gasAvailable"))

    def test_nonfinite_guards_precede_reductions(self):
        s = self.source("FS_C08_VolumeProjection.C")
        self.assertLess(s.index("nonfinite volume projection residual"), s.index("result=max(result,mag(field[i]))"))
        s = self.source("fsC08PressureCorrector.C")
        self.assertLess(s.index("nonfinite coupled acceptance state"), s.index("maxVolume=max(maxVolume"))
        self.assertLess(s.index("nonfinite accepted gas EOS"), s.index("gasMismatch=max(gasMismatch"))
        s = self.source("fsC08ThermophysicalPredictor.C")
        self.assertLess(s.index("!std::isfinite(equivalentK)"), s.index("lastResidualEquivalentK=max"))
        self.assertIn("nonfinite integrated thermal residual", s)

    def test_phase_velocity_is_observational(self):
        s = self.source("fsC08ConservativeVoF.C")
        self.assertIn("FS_C08_PHASE_VELOCITY_SUPPORT", s)
        self.assertIn("phaseSpeed2Volume[bin]+=V[i]*sqr(speed)", s)
        self.assertIn('{"gasDominated","interface","metalDominated"}', s)
        self.assertIn("maxCell=", s)

    def test_energy_uses_actual_signed_liquid_donor(self):
        s = self.source("fsC08ThermophysicalPredictor.C")
        self.assertIn("boolList liquidDonor(mesh.nCells(),false)", s)
        self.assertIn("ul[i]=liquidDonor[i]", s)
        self.assertIn("if (q<0)", s)
        self.assertIn("energy[facei]=q*phaseMass_->liquidInternalEnergy(boundaryT[facei])", s)
        self.assertIn("energy[facei]=q*ul[cells[facei]]", s)
        self.assertNotIn("if (mag(flux[facei])>SMALL)", s)
        self.assertIn("phaseLiquidEnergyPhi_=liquidEnergyFlux", s)
        self.assertIn("phaseGasEnergyPhi_=gasEnergyFlux", s)
        post = self.source("fsC08ConservativeVoF.C")
        self.assertIn("liquidEnergyBoundary=phaseLiquidEnergyPhi_.boundaryField()", post)
        self.assertIn("gasEnergyBoundary=phaseGasEnergyPhi_.boundaryField()", post)
        self.assertIn("liquidBoundary=phaseMass_->liquidMassFlux().boundaryField()", post)
        self.assertIn("gasBoundary=alphaRhoPhi2.boundaryField()", post)
        self.assertIn("patchMetal=liquidBoundary[patchi]", post)
        self.assertIn("patchGas=gasBoundary[patchi]", post)

if __name__ == "__main__":
    unittest.main()
