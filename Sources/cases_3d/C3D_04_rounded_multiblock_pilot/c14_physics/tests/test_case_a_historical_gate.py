"""Current status plus historical gate and negative regression checks."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/"Sources/cases_3d/C3D_04_rounded_multiblock_pilot/scripts"))
from validate_case_a_historical_gate import validate

class HistoricalGateTests(unittest.TestCase):
    def setUp(self):
        self.d=json.loads((ROOT/"docs/C3D04_CASE_A_STATUS.json").read_text())
    def check(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"status.json"
            p.write_text(json.dumps(self.d))
            return validate(p,ROOT)
    def test_current_stage_09_passes(self):
        self.assertEqual(self.check()["progress_count_done"],8)
    def test_historical_stage_07_still_passes(self):
        self.d["milestones"][6]["status"]="IN_PROGRESS"
        self.d["milestones"][7]["status"]="PENDING"
        self.d["milestones"][8]["status"]="PENDING"
        self.d.update(current_stage="07_THERMAL_T0_EXECUTION",progress_count_done=6,progress_percent=60)
        self.assertEqual(self.check()["progress_count_done"],6)
    def test_missing_historical_run(self):
        self.d["original_C14_full_10s_3D_gate"]["WSL_native_10_second_CFD_executed"]=False
        with self.assertRaises(AssertionError): self.check()
    def test_missing_evidence(self):
        self.d["milestones"][7]["evidence"]="docs/does-not-exist-case-a-test.md"
        with self.assertRaises(AssertionError): self.check()
    def test_scientific_promotion_rejected(self):
        self.d["physical_validation"]=True
        with self.assertRaises(AssertionError): self.check()
    def test_out_of_order_milestones(self):
        self.d["milestones"][7]["status"]="PENDING"
        self.d["milestones"][9]["status"]="DONE"
        self.d["milestones"][9]["evidence"]=self.d["milestones"][0]["evidence"]
        with self.assertRaises(AssertionError): self.check()
    def test_changed_original_control(self):
        self.d["original_C14_full_10s_3D_gate"]["full_10s_controlDict_byte_identical_original"]=False
        with self.assertRaises(AssertionError): self.check()

if __name__=="__main__":
    unittest.main()
