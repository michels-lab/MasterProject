#!/usr/bin/env python3
"""C1/v1 isolated native build and first startup / temporal campaign."""
from pathlib import Path
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
import re
import secrets
import shutil
import subprocess
import sys

from run_fs_c08_real_cfd import (BASE_MODULE, execute, native_library_lock,
    digest, require, run_logged, first_compiler_error, write_report)
from run_fs_c08_batch import summarize, common_time_comparison
from compare_fs_c08_momentum import compare_batch
from fs_c08_interface_budget import audit as audit_interfaces
from fs_c08_momentum_diagnostics import parse as parse_momentum

ROOT=Path(__file__).resolve().parents[2]
HOME=Path.home()/"OpenFOAM"
VERSION=HOME/"runs-postprimeravance/C/C1/v1-contraccion-conservativa"
SOURCE_NAME="FS_C07_THERMAL_20261123T183217Z_72da1bf4"
SOURCE=HOME/"FS_C07_RUNS"/SOURCE_NAME
MATERIAL=ROOT/"Sources/freesurface/FS-C08_conservative_phase_mass/coupled_solver/materials/B14_reference/fsC08Material"
K=109.7e9/(1+9e-5*1.9*1811)
REFERENCE=("closure_temporal_reference",5e-7,10)
REFINEMENT=(("closure_temporal_double_dt",1e-6,5),
    ("closure_temporal_half_dt",2.5e-7,20),
    ("closure_temporal_quarter_dt",1.25e-7,40))

def unique():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+secrets.token_hex(4)

def fingerprint_inputs(root):
    """Hash regular files read by staging; follow directory aliases without cycles."""
    manifest={}
    def walk(path,relative,ancestors):
        actual=path.resolve(strict=True)
        if actual.is_dir():
            require(actual not in ancestors,"cyclic source input alias: "+str(relative))
            for child in sorted(path.iterdir()):
                walk(child,relative/child.name,ancestors|{actual})
        else:
            require(actual.is_file(),"non-regular source input: "+str(relative))
            with actual.open("rb") as fp:
                manifest[str(relative)]={"sha256":hashlib.file_digest(fp,"sha256").hexdigest(),
                    "bytes":actual.stat().st_size}
    for name in ("0","constant","system"):
        walk(root/name,Path(name),set())
    return manifest

SPLIT_SOURCES={"metalOldGeometry","metalPressure","metalThermal","metalConversion",
    "metalReferenceRow","metalTransport","gasEOS","gasTransportAndSource"}

def first_step_split(log,dt):
    """Separate increments from rates at the FIRST STEP, not common physical time."""
    parsed=parse_momentum(log)
    rows=[r for r in parsed["startup_records"] if r["marker"]=="FS_C08_STARTUP_PRESSURE_COMPONENT"]
    attribution=[r for r in parsed["startup_records"] if r["marker"]=="FS_C08_STARTUP_PRESSURE_ATTRIBUTION"]
    if (len(rows)!=8 or {r["source"] for r in rows}!=SPLIT_SOURCES
        or len(attribution)!=1 or any(abs(r["dt_s"]-dt)>dt*1e-9 for r in rows+attribution)
        or any("signedVolumeIncrement_m3" not in r for r in rows)):
        return {"status":"FIRST_STEP_SPLIT_INCOMPLETE","issues":parsed["issues"],
                "physical_time_s":dt,"root_cause_validated":False}
    return {"status":"FIRST_STEP_FROZEN_OPERATOR_DIAGNOSTIC",
        "physical_time_s":dt,"pressure_attribution":attribution[0],
        "sources":{r["source"]:{**r,"signedVolumeRate_m3_s":r["signedVolumeIncrement_m3"]/dt,
            "absoluteVolumeRate_m3_s":r["absoluteVolumeIncrement_m3"]/dt} for r in rows},
        "root_cause_validated":False,
        "scope":"first step only; varying dt changes physical time; compare increment vs rate separately"}


def startup_scaling(variants):
    """Measured first-step volume forcing vs dt, separately from common-time data.
    A pressure exponent is reported only when the minimum-dp cell is identical.
    No source is labelled causal by a two-point scaling alone.
    """
    rows=[]
    for v in variants:
        q=v.get("startup_material_split",{})
        if q.get("status")!="FIRST_STEP_FROZEN_OPERATOR_DIAGNOSTIC":continue
        dt=q["physical_time_s"]
        if not math.isfinite(dt) or dt<=0:continue
        rows.append((dt,q,v.get("completed",False)))
    rows.sort(key=lambda x:x[0],reverse=True)
    if len(rows)<2 or len(set(x[0] for x in rows))!=len(rows):
        return {"status":"INSUFFICIENT_DISTINCT_FIRST_STEPS","observed_steps":len(rows),
                "root_cause_validated":False}
    def exponent(a,b,dt_a,dt_b):
        if not (math.isfinite(a) and math.isfinite(b)) or a==0 or b==0 or (a>0)!=(b>0):return None
        return (math.log(abs(b))-math.log(abs(a)))/(math.log(dt_b)-math.log(dt_a))
    result=[]
    for (da,a,ca),(db,b,cb) in zip(rows,rows[1:]):
        cells=[a["pressure_attribution"].get("minDpCell"),b["pressure_attribution"].get("minDpCell")]
        same=cells[0] is not None and cells[0]==cells[1]
        sources={}
        for name in sorted(SPLIT_SOURCES):
            u,v=a["sources"][name],b["sources"][name]
            p_same=same and u.get("minDpCell")==v.get("minDpCell")==cells[0]
            sources[name]={
                "volume_increment_L1_m3":[u["absoluteVolumeIncrement_m3"],v["absoluteVolumeIncrement_m3"]],
                "volume_rate_L1_m3_s":[u["absoluteVolumeRate_m3_s"],v["absoluteVolumeRate_m3_s"]],
                "volume_increment_exponent":exponent(u["absoluteVolumeIncrement_m3"],v["absoluteVolumeIncrement_m3"],da,db),
                "signed_pressure_at_min_cell_Pa":[u["dpAtMinCell_Pa"],v["dpAtMinCell_Pa"]],
                "pressure_exponent_same_cell":exponent(u["dpAtMinCell_Pa"],v["dpAtMinCell_Pa"],da,db) if p_same else None}
        result.append(dict(dt_s=[da,db],variants_completed=[ca,cb],min_dp_cell=cells,
            same_min_dp_cell=same,full_pressure_exponent_same_cell=exponent(
                a["pressure_attribution"]["fullDpAtMinCell_Pa"],
                b["pressure_attribution"]["fullDpAtMinCell_Pa"],da,db) if same else None,
            sources=sources))
    return dict(status="FIRST_STEP_SCALING_AVAILABLE",pairs=result,root_cause_validated=False,
        interpretation="Exponent near 0 means a fixed increment; near 1 a rate-like increment. Pressure exponents depend on mobility, storage and active-set changes. First steps have different physical times; this is not temporal convergence.")

def run_campaign(source,source_sha,refinement,timeout,jobs,equilibrium_storage=False):
    storage_mode="equilibriumCoupled" if equilibrium_storage else "frozenPhase"
    require(os.environ.get("WM_PROJECT_VERSION")=="14","load Foundation14")
    require(re.fullmatch(r"[0-9a-f]{40}",source_sha) is not None,"exact archive commit required")
    require(timeout>=1 and 1<=jobs<=8,"invalid timeout or build jobs")
    require(source.is_dir() and source.name==SOURCE_NAME,
        "accepted FS-C07 historical source not found; do not substitute: "+str(source))
    source=source.resolve()
    require(source.name==SOURCE_NAME,"source resolves to an unexpected case")
    require(MATERIAL.is_file(),"pinned B14 reference material missing")
    for exe in ("wmake","foamMultiRun","ldd"):
        require(shutil.which(exe) is not None,exe+" unavailable")
    # New build and run roots only; no checkout or binary from another machine.
    VERSION.mkdir(parents=True,exist_ok=True)
    require(VERSION.resolve()==VERSION.absolute(),"version root is an alias")
    manifest=fingerprint_inputs(source)
    size=sum(x["bytes"] for x in manifest.values())
    schedule=[REFERENCE,*REFINEMENT] if refinement else [REFERENCE]
    require(shutil.disk_usage(VERSION).free>max(2*1024**3,12*size*len(schedule)),
        "insufficient free space for isolated short probes")
    build=VERSION/"builds"/("build-"+unique())
    build.mkdir(parents=True,exist_ok=False)
    native=build/"native"
    shutil.copytree(BASE_MODULE,native,ignore=shutil.ignore_patterns("lnInclude","linux*","*.o","*.so"))
    src_hashes={str(p.relative_to(native)):digest(p) for p in native.rglob("*") if p.is_file()}
    libbin=build/"lib"
    libbin.mkdir()
    os.environ["FOAM_USER_LIBBIN"]=str(libbin)
    os.environ["LD_LIBRARY_PATH"]=str(libbin)+":"+os.environ.get("LD_LIBRARY_PATH","")
    lib=libbin/"libfsC08ConservativeVoF.so"
    reportpath=build/"C1_CAMPAIGN_REPORT.json"
    report={"case":"C1","version":"v1-contraccion-conservativa","archive_commit":source_sha,
        "native_source_sha256":src_hashes,"source_case":str(source),"source_manifest":manifest,
        "material_sha256":digest(MATERIAL),"K_pa":K,"alloy_calibrated":False,
        "energy_linear_tolerance":1e-12,"energy_phase_storage":storage_mode,"requested_end_s":5e-6,
        "scheduled":[dict(variant=n,dt_s=dt,steps=k) for n,dt,k in schedule],
        "comparison_tick_s":1e-6 if refinement else 5e-7,"variants":[],
        "status":"BUILD_PENDING","physical_shrinkage_validated":False,
        "global_CHT_energy_verified":False,"temporal_independence_demonstrated":False}
    write_report(reportpath,report)
    print("C1 BUILD:",build,flush=True)
    print("C1 CAMPAIGN REPORT:",reportpath,flush=True)
    try:
        with native_library_lock():
            log=build/"wmake.log"
            receipt_result=run_logged(["wmake","-j",str(jobs),"libso"],native,log,30)
            report["wmake"]=receipt_result
            if receipt_result["exit_code"]!=0 or not lib.is_file():
                report["status"]="NATIVE_BUILD_FAILED"
                report["first_compiler_error"]=first_compiler_error(log)
                return report
            linked=subprocess.run(["ldd","-r",str(lib)],capture_output=True,text=True,check=False)
            linkage=linked.stdout+linked.stderr
            (build/"ldd.log").write_text(linkage,encoding="utf-8")
            if linked.returncode!=0 or "not found" in linkage or "undefined symbol" in linkage:
                report["status"]="NATIVE_DEPENDENCIES_FAILED"
                return report
            lib_hash=digest(lib)
            report["native_library_sha256"]=lib_hash
            receipt={"wmake":receipt_result,"native_library":str(lib),
                "native_library_sha256":lib_hash,"build_log":str(log),"verified":True}
            # Serial probes: do not kill or globally forbid independent CFD.
            for name,dt,steps in schedule:
                run=VERSION/"runs"/("run-"+unique())
                run.mkdir(parents=True,exist_ok=False)
                write_report(run/"run-identity.json",{"case":"C1","version":"v1-contraccion-conservativa",
                    "archive_commit":source_sha,"library_sha256":lib_hash,"source_case":str(source),
                    "material_sha256":report["material_sha256"],"dt_s":dt,"steps":steps,"end_s":dt*steps,
                    "campaign":str(reportpath),"variant":name,"physical_validation":False})
                print("C1 RUN:",name,run,flush=True)
                native_report=execute(source,MATERIAL,run/"case",run/"diagnostics",timeout,
                    laminar_reference=True,startup_probe_dt=dt,startup_probe_steps=steps,
                    momentum_matrix_coupling="refreshBeforePressure",metal_bulk_modulus_pa=K,
                    energy_linear_tolerance=1e-12,verified_batch_build=receipt,
                    energy_phase_storage=storage_mode)
                row=summarize(name,"refreshBeforePressure","separate","incremental","legacy","trial",
                    native_report,dt,steps,compact=True)
                row["energy_phase_storage"]=storage_mode
                # Only compare actually paired patch dictionaries and actual
                # accepted fluid/mold ledgers. Missing pairing is diagnostic,
                # never evidence of zero flux or an extra run acceptance gate.
                native_log=run/"diagnostics/foamMultiRun.log"
                if native_log.is_file():
                    row["startup_material_split"]=first_step_split(native_log.read_text(
                        encoding="utf-8",errors="replace"),dt)
                joined=(native_report.get("coupled_mold_volume_ledger") or {}).get("records",[])
                if joined:
                    try:
                        interface=audit_interfaces((run/"diagnostics/foamMultiRun.log").read_text(
                            encoding="utf-8"),run/"case",joined)
                    except (OSError,ValueError,KeyError,IndexError,OverflowError) as exc:
                        interface={"status":"INTERFACE_DIAGNOSTICS_UNAVAILABLE","error":str(exc),
                            "interface_pairing_verified":False,"global_CHT_energy_verified":False}
                    ip=run/"diagnostics/C1_INTERFACE_DIAGNOSTICS.json"
                    write_report(ip,interface)
                    row["interface_diagnostics"]={"status":interface["status"],"json":str(ip),
                        "sum_signed_interface_difference_J":interface.get("sum_signed_interface_difference_J"),
                        "sum_absolute_interface_difference_J":interface.get("sum_absolute_interface_difference_J")}
                report["variants"].append(row)
                write_report(reportpath,report)
                print("STATUS:",row["status"],"accepted:",row["accepted_pressure_records"],"/",steps,flush=True)
                if row["error"]: print("ERROR:",row["error"],flush=True)
                # A failed reference is useful evidence but not a reason to
                # spend 65 more native steps on a broken candidate.
                if name==REFERENCE[0] and not row["completed"]:
                    break
            report["startup_scaling"]=startup_scaling(report["variants"])
            report["common_saved_time_comparison"]=common_time_comparison(report["variants"],report["comparison_tick_s"])
            if report["variants"]:
                report["common_momentum"]=compare_batch(report)
            report["status"]=("STARTUP_CAMPAIGN_COMPLETE_NOT_PHYSICAL_VALIDATION"
                if len(report["variants"])==len(schedule) and all(x["completed"] for x in report["variants"])
                else "STARTUP_CAMPAIGN_INCOMPLETE")
            return report
    except (OSError,RuntimeError,ValueError) as exc:
        report["status"]="CAMPAIGN_ERROR"
        report["error"]=str(exc)
        return report
    finally:
        try:
            report["source_inputs_unchanged"]=fingerprint_inputs(source)==manifest
        except (OSError,RuntimeError,ValueError) as exc:
            report["source_inputs_unchanged"]=False
            report["source_integrity_error"]=str(exc)
        if not report["source_inputs_unchanged"]:
            report["status"]="SOURCE_INTEGRITY_FAILED"
        write_report(reportpath,report)
        print("C1 CAMPAIGN:",report["status"],reportpath,flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",type=Path,default=SOURCE)
    ap.add_argument("--source-sha",required=True,help="exact Git archive commit")
    ap.add_argument("--timeout-minutes",type=int,default=120)
    ap.add_argument("--jobs",type=int,default=4,help="wmake jobs; native CFD serial")
    ap.add_argument("--equilibrium-storage",action="store_true",help="experimental coupled phase-energy storage; strict final gates unchanged")
    ap.add_argument("--refinement",action="store_true",help="same 5 us; first reference then remaining three dt variants")
    args=ap.parse_args()
    try:
        result=run_campaign(args.source.expanduser(),args.source_sha,args.refinement,args.timeout_minutes,args.jobs,args.equilibrium_storage)
        return 0 if result["status"]=="STARTUP_CAMPAIGN_COMPLETE_NOT_PHYSICAL_VALIDATION" else 2
    except (OSError,RuntimeError,ValueError) as exc:
        print("C1 BLOCKED:",exc,file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
