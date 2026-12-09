#!/usr/bin/env python3
"""Preserve historical 10 s evidence while allowing documented later Case A milestones."""
import argparse
from pathlib import Path
from report_case_a_progress import report

def validate(status_path, root):
    d=report(status_path)
    m=d["milestones"]
    assert d["progress_count_done"] >= 6, "Cannot regress below verified original C14 preflight"
    assert d["CFD_run"] is True, "Historical CFD evidence lost"
    assert m[5]["id"]=="06_THERMAL_T0_PREFLIGHT_NATIVE" and m[5]["status"]=="DONE"
    assert m[6]["id"]=="07_THERMAL_T0_EXECUTION"
    assert m[7]["id"]=="08_SOLIDIFICATION_T1"
    assert m[8]["id"]=="09_VERIFICATION_AND_GRID"
    assert m[9]["id"]=="10_EXPERIMENTAL_VALIDATION"
    n=d["progress_count_done"]
    assert [x["status"] for x in m]==["DONE"]*n+["IN_PROGRESS"]+["PENDING"]*(9-n), "Milestones not a verified prefix"
    for x in m[:n]:
        p=(root/x["evidence"]).resolve()
        assert p.is_relative_to(root.resolve()) and p.is_file(), f"Missing or external evidence for {x['id']}"
    h=d["original_C14_full_10s_3D_gate"]
    assert h["WSL_native_10_second_CFD_executed"] is True
    assert h["solver_time_s"]==10
    assert h["all_C14_scientific_parameters_unchanged"] is True
    assert h["full_10s_controlDict_byte_identical_original"] is True
    assert h["physical_validation"] is False, "Historical run did not establish physical validation"
    assert (root/h["real_V4_T02_completion_evidence"]).is_file()
    if m[8]["status"]!="DONE":
        assert d["grid_independence"] is False
        assert d["numerical_accuracy_validated"] is False
    if m[9]["status"]!="DONE":
        assert d["physical_validation"] is False
    return d

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    root=Path(__file__).resolve().parents[3]
    ap.add_argument("--status",type=Path,default=root/"docs/C3D04_CASE_A_STATUS.json")
    args=ap.parse_args()
    d=validate(args.status,root)
    print(f"REAL_WSL_C14_10S_RESEARCH_STAGE_EVIDENCE_CONTRACT_OK: {d['progress_count_done']}/{d['progress_count_total']}")
