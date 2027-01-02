"""Isolated launcher regression (mock OpenFOAM, NOT native execution)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import os
import unittest
import run_c1_v1 as c

class Launcher(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.source=self.root/c.SOURCE_NAME
        for d in ("0","constant","system"):
            (self.source/d).mkdir(parents=True)
            (self.source/d/"data").write_text(d)
        self.native=self.root/"native"
        self.native.mkdir()
        (self.native/"candidate.C").write_text("source")
        self.material=self.root/"material"
        self.material.write_text("reference")
        self.version=self.root/"version"
        self.seen=[]
    def tearDown(self):
        self.tmp.cleanup()
    def fake_build(self,cmd,cwd,log,timeout):
        log.write_text("mock build log")
        (Path(os.environ["FOAM_USER_LIBBIN"])/"libfsC08ConservativeVoF.so").write_bytes(b"new isolated mock library")
        self.assertEqual(cmd[:3],["wmake","-j","4"])
        self.assertEqual(cwd.parent.parent,self.version/"builds")
        return {"exit_code":0,"timeout":False}
    def fake_execute(self,source,material,output,diagnostics,timeout,**kwargs):
        self.seen.append((output,kwargs))
        self.assertEqual(output.parent.parent,self.version/"runs")
        self.assertTrue(Path(kwargs["verified_batch_build"]["native_library"]).is_file())
        self.assertEqual(kwargs["energy_linear_tolerance"],1e-12)
        return {"status":"MOCK","real_CFD_completed":True,
                "accepted_pressure_records":kwargs["startup_probe_steps"],
                "diagnostics":str(diagnostics),"output_case":str(output)}
    def campaign(self,refinement=False,execute=None,build=None,equilibrium_storage=False):
        with patch.multiple(c,VERSION=self.version,BASE_MODULE=self.native,MATERIAL=self.material),\
             patch.dict(os.environ,{"WM_PROJECT_VERSION":"14"}),\
             patch.object(c.shutil,"which",return_value="/test/tool"),\
             patch.object(c.shutil,"disk_usage",return_value=type("Usage",(),{"free":10*1024**3})()),\
             patch.object(c,"run_logged",side_effect=build or self.fake_build),\
             patch.object(c.subprocess,"run",return_value=type("Ldd",(),{"returncode":0,"stdout":"","stderr":""})()),\
             patch.object(c,"execute",side_effect=execute or self.fake_execute):
            return c.run_campaign(self.source,"1"*40,refinement,1,4,equilibrium_storage)
    def test_reference_and_refinement_preserve_inputs(self):
        r=self.campaign(True)
        self.assertEqual(r["status"],"STARTUP_CAMPAIGN_COMPLETE_NOT_PHYSICAL_VALIDATION")
        self.assertEqual([kw["startup_probe_steps"] for _,kw in self.seen],[10,5,20,40])
        for _,kw in self.seen:
            self.assertAlmostEqual(kw["startup_probe_steps"]*kw["startup_probe_dt"],5e-6)
        self.assertTrue(r["source_inputs_unchanged"])
        self.assertFalse(r["temporal_independence_demonstrated"])
        self.assertEqual(len(set(o for o,_ in self.seen)),4)
    def test_coupled_storage_mode_does_not_change_gates_or_horizon(self):
        r=self.campaign(equilibrium_storage=True)
        self.assertEqual(r["energy_phase_storage"],"equilibriumCoupled")
        self.assertEqual(self.seen[0][1]["energy_phase_storage"],"equilibriumCoupled")
        self.assertEqual(self.seen[0][1]["energy_linear_tolerance"],1e-12)
        self.assertEqual(self.seen[0][1]["startup_probe_steps"],10)
    def test_startup_scaling_compares_only_same_cell(self):
        def row(dt,cell):
            lines=[f"FS_C08_STARTUP_PRESSURE_COMPONENT dt_s={dt} source={name} minDpCell={cell} dpAtMinCell_Pa={-2/dt} minDp_Pa={-2/dt} maxDp_Pa=0 localResidual=0 signedVolumeIncrement_m3={-3*dt} absoluteVolumeIncrement_m3={3*dt} maxCellVolumeIncrement=0.1 worstVolumeCell=0" for name in sorted(c.SPLIT_SOURCES)]
            lines.append(f"FS_C08_STARTUP_PRESSURE_ATTRIBUTION dt_s={dt} minDpCell={cell} fullDpAtMinCell_Pa={-16/dt} sumComponentDpAtMinCell_Pa={-16/dt} maxResidualDecompositionError=0 maxPressureSuperpositionError_Pa=0")
            return {"startup_material_split":c.first_step_split("\n".join(lines),dt),"completed":False}
        r=c.startup_scaling([row(1e-6,"7"),row(.5e-6,"7"),row(.25e-6,"8")])
        self.assertEqual(r["status"],"FIRST_STEP_SCALING_AVAILABLE")
        self.assertAlmostEqual(r["pairs"][0]["sources"]["metalThermal"]["volume_increment_exponent"],1)
        self.assertAlmostEqual(r["pairs"][0]["full_pressure_exponent_same_cell"],-1)
        self.assertIsNone(r["pairs"][1]["full_pressure_exponent_same_cell"])
        self.assertFalse(r["root_cause_validated"])
    def test_reference_failure_does_not_launch_remaining_probes(self):
        def fail(*a,**kw):
            self.seen.append(a)
            return {"status":"real reference failed","real_CFD_completed":False,"first_run_error":"controlled mock"}
        r=self.campaign(True,execute=fail)
        self.assertEqual(len(self.seen),1)
        self.assertEqual(r["status"],"STARTUP_CAMPAIGN_INCOMPLETE")
    def test_build_failure_no_solver(self):
        def fail(cmd,cwd,log,timeout):
            log.write_text("fatal error: controlled mock compiler failure")
            return {"exit_code":2,"timeout":False}
        r=self.campaign(True,build=fail)
        self.assertEqual(r["status"],"NATIVE_BUILD_FAILED")
        self.assertEqual(self.seen,[])
    def test_source_change_cannot_be_pass(self):
        def change(*a,**kw):
            (self.source/"0/data").write_text("changed")
            return self.fake_execute(*a,**kw)
        r=self.campaign(execute=change)
        self.assertEqual(r["status"],"SOURCE_INTEGRITY_FAILED")
    def test_source_alias_cycle_rejected(self):
        (self.source/"0/loop").symlink_to(self.source/"0",target_is_directory=True)
        with self.assertRaisesRegex(RuntimeError,"cyclic"):
            c.fingerprint_inputs(self.source)
    def test_split_uses_dt_once(self):
        lines=[f"FS_C08_STARTUP_PRESSURE_COMPONENT dt_s=5e-7 source={name} minDpCell=0 dpAtMinCell_Pa=0 minDp_Pa=0 maxDp_Pa=0 localResidual=0 signedVolumeIncrement_m3=-1e-9 absoluteVolumeIncrement_m3=1e-9 maxCellVolumeIncrement=0.1 worstVolumeCell=0" for name in sorted(c.SPLIT_SOURCES)]
        lines.append("FS_C08_STARTUP_PRESSURE_ATTRIBUTION dt_s=5e-7 fullDpAtMinCell_Pa=0 sumComponentDpAtMinCell_Pa=0 maxResidualDecompositionError=0 maxPressureSuperpositionError_Pa=0")
        r=c.first_step_split("\n".join(lines),5e-7)
        self.assertEqual(r["status"],"FIRST_STEP_FROZEN_OPERATOR_DIAGNOSTIC")
        self.assertAlmostEqual(r["sources"]["metalThermal"]["signedVolumeRate_m3_s"],-0.002)
        self.assertEqual(c.first_step_split("\n".join(lines[:-2]),5e-7)["status"],"FIRST_STEP_SPLIT_INCOMPLETE")
if __name__=="__main__": unittest.main()
