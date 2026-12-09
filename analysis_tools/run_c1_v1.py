#!/usr/bin/env python3
"""C1/v1 first native startup reference; reuse exact owner-built library."""
from pathlib import Path
import argparse
from datetime import datetime, timezone
import json
import os
import secrets
import shutil
import subprocess
import sys

from run_fs_c08_real_cfd import execute, native_library_lock, digest, require

SOURCE_SHA="9d4e8626378fdefaa1b4a0eb71a4dee69d1eeb4d"
LIB_SHA="9ae99aaa8370926c61d421fe5c0a65d0cffd4a1dd9d7943e89c63c2ff28be91b"
ROOT=Path(__file__).resolve().parents[1]
HOME=Path.home()/"OpenFOAM"
VERSION=HOME/"runs-postprimeravance/C/C1/v1-contraccion-conservativa"
BUILD=VERSION/"builds/build-RRT88N7W"
SOURCE=HOME/"FS_C07_RUNS/FS_C07_THERMAL_20261123T183217Z_72da1bf4"
MATERIAL=ROOT/"freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--timeout-minutes",type=int,default=120)
    args=ap.parse_args()
    require(os.environ.get("WM_PROJECT_VERSION")=="14","load Foundation14")
    require(args.timeout_minutes>=1,"invalid timeout")
    require(VERSION.resolve()==VERSION.absolute(),"version root is an alias")
    require(SOURCE.is_dir(),"accepted FS-C07 historical source not found; do not substitute")
    require(MATERIAL.is_file(),"pinned material missing")
    library=BUILD/"lib/libfsC08ConservativeVoF.so"
    build_log=BUILD/"wmake.log"
    require(library.is_file() and digest(library)==LIB_SHA,"owner-built library checksum mismatch")
    require(build_log.is_file(),"original build log missing")
    require(shutil.which("foamMultiRun") is not None,"foamMultiRun unavailable")
    # Reject simultaneous visible CFD; no process is stopped.
    active=subprocess.run(["pgrep","-x","foamMultiRun"],capture_output=True,text=True)
    require(active.returncode==1,"active CFD or process check failed")
    os.environ["FOAM_USER_LIBBIN"]=str(library.parent)
    os.environ["LD_LIBRARY_PATH"]=str(library.parent)+":"+os.environ.get("LD_LIBRARY_PATH","")
    linked=subprocess.run(["ldd","-r",str(library)],capture_output=True,text=True)
    linkage=linked.stdout+linked.stderr
    require(linked.returncode==0 and "not found" not in linkage and "undefined symbol" not in linkage,"library dependency failure")
    # Copy input size only; output space is not a full prediction.
    size=sum(p.stat().st_size for d in ("0","constant","system") for p in (SOURCE/d).rglob("*") if p.is_file())
    require(shutil.disk_usage(VERSION).free>max(2*1024**3,12*size),"insufficient free space for isolated ten-step probe")
    run=VERSION/"runs"/("run-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+secrets.token_hex(4))
    run.mkdir(parents=True,exist_ok=False)
    (run/"ldd.log").write_text(linkage,encoding="utf-8")
    receipt={"wmake":{"exit_code":0,"timeout":False,"origin":"owner transcript; reused"},
             "native_library":str(library),"native_library_sha256":LIB_SHA,
             "build_log":str(build_log),"verified":True}
    metadata={"case":"C1","version":"v1-contraccion-conservativa","native_source_sha":SOURCE_SHA,
              "library_sha256":LIB_SHA,"material_sha256":digest(MATERIAL),"source_case":str(SOURCE.resolve()),
              "dt_s":5e-7,"steps":10,"end_s":5e-6,"K_pa":109.7e9/(1+9e-5*1.9*1811),
              "physical_validation":False}
    (run/"run-identity.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print("C1/v1 RUN:",run,flush=True)
    with native_library_lock():
        report=execute(SOURCE,MATERIAL,run/"case",run/"diagnostics",args.timeout_minutes,
            laminar_reference=True,startup_probe_dt=5e-7,startup_probe_steps=10,
            momentum_matrix_coupling="refreshBeforePressure",
            metal_bulk_modulus_pa=metadata["K_pa"],energy_linear_tolerance=1e-12,
            verified_batch_build=receipt)
    print("STATUS:",report["status"],flush=True)
    for key in ("first_run_error","budget_gate_error","latest_saved_time_s","accepted_pressure_records"):
        if key in report:
            print(key,report[key],flush=True)
    print("REPORT:",run/"diagnostics/FS_C08_REAL_CFD_REPORT.json",flush=True)
    return 0 if report.get("real_CFD_completed") else 2

if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,RuntimeError,ValueError) as exc:
        print("C1/v1 BLOCKED:",exc,file=sys.stderr)
        sys.exit(2)
