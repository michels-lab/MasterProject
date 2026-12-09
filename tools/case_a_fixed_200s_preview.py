#!/usr/bin/env python3
"""Read-only analysis of pinned C14-3DA fixed lab preview; never runs CFD."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from decimal import Decimal

SOURCE_COMMIT = "ba0d4d29a434fa0576372bbdd14385b1663498d7"
MANIFEST_BLOB = "1631f7f1a205374b34da12a5def805e7677d0338"
REPORT_BLOB = "12088b3e033a48a53d3de56c1fbebf38e9caed84"
# key: (relative path below metal, git blob, number of numeric values including time,
# exact column contract after Time). Location/cell columns retained.
SPECS = {
    "boundary": ("metalBoundaryEnergyPower/0/surfaceFieldValue.dat", "6153b92bf65ea39d21ca9aa0af15bd60f70cde8a", 4, "sum(energyAdvectiveFlux) sum(heatFlux) sum(energyFlux)"),
    "interface": ("metalMoldEnergyPower/0/surfaceFieldValue.dat", "8bb33a865162f69de7580dd227aba9366e1c79b9", 4, "sum(energyAdvectiveFlux) sum(heatFlux) sum(energyFlux)"),
    "top": ("metalTopEnergyPower/0/surfaceFieldValue.dat", "8ea51a542eba8f42662307641950b34ab5071ea7", 4, "sum(energyAdvectiveFlux) sum(heatFlux) sum(energyFlux)"),
    "H": ("metalSensibleEnthalpy/0/volFieldValue.dat", "14fa41092014af7d8870d73b8785be9e6777bbbc", 2, "volIntegrate(rho,h)"),
    "latent": ("metalLatentHeatPower/0/volFieldValue.dat", "c109b237d61aa2cd7e5ccf52adcf33a35036b55c", 2, "volIntegrate(latentHeatRateVol)"),
    "alpha": ("metalMeanLiquidFraction/0/volFieldValue.dat", "05c16939875652f4d94907745118a732a72d2664", 2, "volAverage(phaseChangeSource:alpha1)"),
    "rate": ("metalMeanSolidificationRate/0/volFieldValue.dat", "4e9f2e1d8e35ab6871f6d581fa62d9b70b8c3196", 2, "volAverage(solidificationRate)"),
    "cool": ("metalMeanCoolingRate/0/volFieldValue.dat", "b0cc3fb23847e027c2da7f64fd057afb8b34e09e", 2, "volAverage(coolingRate)"),
    "phi": ("metalTopPhiSum/0/surfaceFieldValue.dat", "65324fb1983dd752b53aa64c46ca117341bc22f0", 2, "sum(phi)"),
    "Co": ("metalMaxCourant/0/volFieldValue.dat", "d15fa0d9f89ce13ed247a5beff7a8bc0042dd5da", 6, "max(CoCell) location cell"),
    "gradT": ("metalMaxThermalGradient/0/volFieldValue.dat", "3b9170bfd6938f3147db4f62c481928a09ca0231", 6, "max(magGradT) location cell"),
    "gradRho": ("metalMaxDensityGradient/0/volFieldValue.dat", "e060441b1861081e35859d2b44a928487a9dd24b", 6, "max(magGradRho) location cell"),
    "T": ("temperatureProbe/0/T", "4e33300418b9eb884a37f0076ee6f20aef5b3b23", 2, "0"),
    "U": ("temperatureProbe/0/U", "4222ce0c0d1563d9c29aa4d2488f1da3109eabb1", 4, "0"),
    "probe_alpha": ("temperatureProbe/0/phaseChangeSource:alpha1", "c5ef46bc6ceb8ecfadaf4edfb425d92565635919", 2, "0"),
    "rho": ("temperatureProbe/0/rho", "b8efcd7e961a4406069cd19199a5b88c84b9dfb6", 2, "0"),
    "p": ("temperatureProbe/0/p_rgh", "3f8af21b8b110c2c6d159e4930a5cb22fe2b5f21", 2, "0"),
}
PROBE = (0.0259, -0.02, 0.0259)

def need(condition, message):
    if not condition:
        raise ValueError(message)

def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def verified(path, pin):
    data = path.read_bytes()
    need(git_blob(data) == pin, f"source blob mismatch: {path.name}")
    return data

def read_series(data, width, header, probe=False, count=2001, step=Decimal('0.1')):
    comments, rows = [], []
    for line in data.decode("utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            comments.append(line)
            continue
        tokens = line.replace("(", " ").replace(")", " ").split()
        need(len(tokens)==width, "wrong number of columns")
        need(Decimal(tokens[0]) == Decimal(len(rows))*step, "missing, repeated or reordered time")
        row = tuple(map(float,tokens))
        need(all(math.isfinite(x) for x in row), "nonfinite value")
        if width==6:
            need(row[-1]>=0 and row[-1].is_integer(), "invalid cell index")
        rows.append(row)
    need(len(rows)==count,"wrong time coverage")
    headers = [x[1:].split() for x in comments if re.match(r"^#\s*Time\b",x)]
    need(headers==[["Time",*header.split()]],f"unexpected column contract: {headers}")
    if probe:
        coords=[x for x in comments if x.startswith("# Probe ")]
        need(len(coords)==1 and coords[0].startswith("# Probe 0 "), "unexpected probe count")
        m=re.search(r"\(([^)]+)\)",coords[0])
        need(m is not None and tuple(map(float,m[1].split()))==PROBE,"wrong probe coordinate")
    return rows

def trap(rows, col=1, start=0, stride=1):
    need(0<=start<len(rows)-1 and stride>0,"invalid integration window")
    indices=list(range(start,len(rows),stride))
    if indices[-1]!=len(rows)-1:
        indices.append(len(rows)-1)
    return math.fsum((rows[b][0]-rows[a][0])*(rows[a][col]+rows[b][col])/2
                     for a,b in zip(indices,indices[1:]))

def bracket(rows, pred):
    for i,row in enumerate(rows):
        if pred(row[1]):
            return [rows[i-1][0] if i else None,row[0]]
    return None

def rises(rows, phase):
    events=[]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if b[1]>a[1]:
            events.append({"t0_s":a[0],"t1_s":b[0],"delta_K":b[1]-a[1],
                           "probe_alpha_before":phase[i][1],"probe_alpha_after":phase[i+1][1]})
    episodes=[]
    for event in events:
        if episodes and episodes[-1]["t1_s"]==event["t0_s"]:
            episodes[-1]["t1_s"]=event["t1_s"]
            episodes[-1]["delta_K"]+=event["delta_K"]
            episodes[-1]["n_increments"]+=1
        else:
            episodes.append({**{k:event[k] for k in ("t0_s","t1_s","delta_K")},"n_increments":1})
    return {"positive_increments":len(events),"episodes":episodes,
            "max_increment":max(events,key=lambda x:x["delta_K"],default=None),
            "max_episode":max(episodes,key=lambda x:x["delta_K"],default=None),
            "sum_positive_K":math.fsum(x["delta_K"] for x in events),
            "interpretation":"recorded probe warming, not proof of recalescence"}

def validate_metadata(manifest, report):
    need(manifest["case"]==report["case"]=="C14-3DA-200s","wrong case")
    need(manifest["complete"] is True and manifest["native_runtime_coverage_complete"] is True
         and manifest["time_mode"]=="fixed" and manifest["execution_mode"]=="serial"
         and manifest["mpi_ranks"]==1 and manifest["deltaT_s"]==.001
         and manifest["solver_steps"]==report["solver_steps"]==200000
         and manifest["final_time_s"]==report["final_time_s"]==200
         and manifest["physical_validation"] is False
         and manifest["volume_fields_included"] is False,"wrong manifest scope")
    need(report["solver_completed"] is True and report["runtime_audit"]["native_runtime_coverage_complete"] is True
         and report["runtime_audit"]["errors"]==[] and report["dt_s"]==.001
         and report["profile_and_reduction_dt_s"]==.1,"wrong report coverage")
    parts=manifest["parts"]
    need(len(parts)==24 and sum(x["bytes"] for x in parts)==manifest["archive_bytes"]==778685468,
         "part metadata mismatch")
    need([x["name"] for x in parts]==[f"archive.tar.gz.part{i:06}" for i in range(24)],
         "wrong part order")
    need(all(re.fullmatch(r"[a-f0-9]{64}",x["sha256"]) for x in parts),"bad part hash metadata")

def analyze(root):
    manifest_bytes=verified(root/"MANIFEST.json",MANIFEST_BLOB)
    report_bytes=verified(root/"analysis_preview/CAMPAIGN_200S_REPORT.json",REPORT_BLOB)
    manifest,report=map(json.loads,(manifest_bytes,report_bytes))
    validate_metadata(manifest,report)
    report_hash=hashlib.sha256(report_bytes).hexdigest()
    # A preview may be a separately serialized report. Do not confuse a blob
    # verified preview with the original archive's full report SHA-256.
    s={}
    for key,(path,pin,width,header) in SPECS.items():
        data=verified(root/"analysis_preview/postProcessing/metal"/path,pin)
        s[key]=read_series(data,width,header,probe=path.startswith("temperatureProbe/"))
    for key in ("alpha","probe_alpha"):
        need(all(0<=r[1]<=1 for r in s[key]),"phase outside [0,1]")
    need(all(r[1]>0 for r in s["T"]) and all(r[1]>0 for r in s["rho"]),"nonpositive T/rho")
    need(all(r[1]>=0 for k in ("Co","gradT","gradRho") for r in s[k]),"negative max diagnostic")
    def balance(start,stride):
        Q=trap(s["boundary"],3,start,stride)
        L=trap(s["latent"],1,start,stride)
        H=s["H"][-1][1]-s["H"][start][1]
        R=math.fsum((Q,H,-L))
        return {"start_s":s["H"][start][0],"sample_stride_s":stride/10,
                "boundary_J":Q,"latent_diagnostic_J":L,"delta_sensible_J":H,
                "partial_J":R,"partial_pct_of_boundary":100*R/Q if Q else None,
                "solidification_rate_integral":trap(s["rate"],1,start,stride)}
    full=balance(0,1); skip=balance(1,1)
    intervals=[]
    for i in range(1,len(s["H"])):
        a,b=i-1,i
        dt=s["H"][b][0]-s["H"][a][0]
        q=dt*(s["boundary"][a][3]+s["boundary"][b][3])/2
        l=dt*(s["latent"][a][1]+s["latent"][b][1])/2
        h=s["H"][b][1]-s["H"][a][1]
        intervals.append({"end_s":s["H"][b][0],"boundary_J":q,"latent_J":l,
                          "delta_sensible_J":h,"partial_J":math.fsum((q,h,-l))})
    split=max(abs(q[3]-m[3]-t[3]) for q,m,t in zip(s["boundary"],s["interface"],s["top"]))
    col=max(abs(r[3]-r[1]-r[2]) for k in ("boundary","interface","top") for r in s[k])
    speed=[(row[0],math.hypot(*row[1:])) for row in s["U"]]
    co_over=[row for row in s["Co"] if row[1]>.25]
    a_drop=s["alpha"][0][1]-s["alpha"][-1][1]
    conditional=6820*228600*4.792145e-5*a_drop
    return {
        "source_commit":SOURCE_COMMIT,"manifest_blob":MANIFEST_BLOB,"preview_report_blob":REPORT_BLOB,
        "preview_report_sha256":report_hash,"archive_report_sha256":manifest["report_sha256"],
        "preview_report_matches_archive_hash":report_hash==manifest["report_sha256"],
        "archive_parts_metadata_only":True,"series_blobs":{k:v[1] for k,v in SPECS.items()},
        "series_count":len(s),"time_rows":sum(map(len,s.values())),"sample_spacing_s":.1,
        "scope":"fixed serial C14-3DA 200s preview only; no fields, full logs or archive bytes",
        "energy":{"full":full,"excluding_initial_interval":skip,"first_interval":intervals[0],
                  "largest_absolute_interval_after_initial":max(intervals[1:],key=lambda x:abs(x["partial_J"])),
                  "coarsened_sampling":[balance(0,k) for k in (1,2,5,10,20,50,100)],
                  "top_J":trap(s["top"],3),"interface_metal_side_J":trap(s["interface"],3),
                  "advective_J":trap(s["boundary"],1),"max_split_difference_W":split,
                  "max_component_difference_W":col,"conditional_latent_inventory_J":conditional,
                  "latent_minus_conditional_inventory_J":full["latent_diagnostic_J"]-conditional,
                  "conditional_model_constants":{"rho_kg_m3":6820,"L_J_kg":228600,"V_m3_rounded_header":4.792145e-5},
                  "rate_minus_alpha_drop":full["solidification_rate_integral"]-a_drop},
        "phase":{"mean_alpha_first_below_one_s":bracket(s["alpha"],lambda a:a<1),
                 "mean_alpha_first_below_half_s":bracket(s["alpha"],lambda a:a<.5),
                 "mean_alpha_first_recorded_zero_s":bracket(s["alpha"],lambda a:a==0),
                 "mean_alpha_positive_increments":sum(b[1]>a[1] for a,b in zip(s["alpha"],s["alpha"][1:])),
                 "probe_alpha_first_recorded_zero_s":bracket(s["probe_alpha"],lambda a:a==0),
                 "latent_peak_time_W":max(s["latent"],key=lambda r:r[1]),
                 "solidification_rate_peak_time_per_s":max(s["rate"],key=lambda r:r[1])},
        "probe":{"coordinate_m":PROBE,"T_final_K":s["T"][-1][1],
                 "T_first_below_liquidus_s":bracket(s["T"],lambda a:a<1473),
                 "T_first_below_solidus_s":bracket(s["T"],lambda a:a<1423),
                 "warming":rises(s["T"],s["probe_alpha"]),
                 "rho_minmax_kg_m3":[min(r[1] for r in s["rho"]),max(r[1] for r in s["rho"])],
                 "p_rgh_minmax_Pa":[min(r[1] for r in s["p"]),max(r[1] for r in s["p"])],
                 "speed_peak_time_m_s":max(speed,key=lambda r:r[1]),"speed_final_m_s":speed[-1][1]},
        "stability":{"saved_CoCell_peak_time_value_xyz_cell":max(s["Co"],key=lambda r:r[1]),
                     "saved_CoCell_above_025_samples":len(co_over),
                     "first_last_saved_CoCell_above_025_s":[co_over[0][0],co_over[-1][0]] if co_over else None,
                     "saved_CoCell_above_1_samples":sum(r[1]>1 for r in s["Co"]),
                     "max_gradT_time_value_xyz_cell":max(s["gradT"],key=lambda r:r[1]),
                     "max_gradRho_time_value_xyz_cell":max(s["gradRho"],key=lambda r:r[1]),
                     "max_mean_cooling_time_K_s":max(s["cool"],key=lambda r:r[1]),
                     "max_abs_net_top_phi_kg_s":max(abs(r[1]) for r in s["phi"])},
        "limitations":["partial metal saved-sample quadrature, not discrete or global conservation",
                       "zero stored initial flux is a diagnostic value, not a reconstructed true initial flux",
                       "decimation tests sampling, not solver time-step convergence",
                       "phase and probe thresholds are sampled brackets, not TAS or physical onset",
                       "CoCell saved maxima are not a full solver-step Courant audit",
                       "net top phi does not exclude local counterflow",
                       "conditional inventory uses reference constant C14 properties and rounded volume header"],
        "discrete_energy_verified":False,"physical_validation":False,"new_CFD":False}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("publication",type=Path)
    args=ap.parse_args()
    print(json.dumps(analyze(args.publication),indent=2,allow_nan=False))

if __name__=="__main__":
    main()
