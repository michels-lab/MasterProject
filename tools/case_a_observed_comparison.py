#!/usr/bin/env python3
"""Compare already recorded Case A observations, not raw CFD or physical acceptance."""
import argparse
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path

def number(value, label):
    if isinstance(value, bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError(f"{label}: expected finite numeric value")
    return Decimal(str(value))

def series(rows, label):
    result = {}
    previous = None
    for t,v in rows:
        t,v = number(t,label+" time"),number(v,label+" T")
        if t < 0 or (previous is not None and t <= previous) or v <= 0:
            raise ValueError(f"{label}: nonincreasing time or nonpositive recorded T")
        result[t] = v
        previous = t
    if not result:
        raise ValueError(f"{label}: empty")
    return result

def compare(status):
    f = status["native_fixed_local_comparison_20261127"]
    d = status["native_thermal_diagnostic_observed"]
    c = status["native_fixed_mpi_control_observed_20261127"]
    if f["mesh_files_cmp_pass"] is not True:
        raise ValueError("metal mesh identity not recorded")
    coords = f["metal_coordinates_m"]
    if len(coords) != 3 or any(len(x) != 3 for x in coords):
        raise ValueError("three expected coordinate triples")
    for coord in coords:
        for x in coord:
            number(x,"coordinate")
    if len(f["times_s"]) != len(f["T_K"]) or any(len(row) != len(coords) for row in f["T_K"]):
        raise ValueError("fixed temperature dimensions do not agree")
    fixed = series(zip(f["times_s"],(row[0] for row in f["T_K"])),"fixed probe 0")
    adaptive = series(f["adaptive_probe0_observed"],"adaptive probe 0")
    if d["solver_exit"] == 0 or number(d["failed_s"],"failure time") <= max(adaptive):
        raise ValueError("adaptive failure inconsistent with recorded observations")
    if c["solver_exit"] != 0 or c["native_end"] is not True:
        raise ValueError("fixed MPI control completion not recorded")
    fixed_dt = number(c["deltaT_s"],"fixed dt")
    failed_dt = number(d["dt_failure_s"],"failed dt")
    if min(fixed_dt,failed_dt) <= 0:
        raise ValueError("nonpositive time step")
    common = sorted(fixed.keys() & adaptive.keys())
    rows = [{"time_s":float(t),"fixed_T_K":float(fixed[t]),
             "adaptive_T_K":float(adaptive[t]),"adaptive_minus_fixed_K":float(adaptive[t]-fixed[t])}
            for t in common]
    intervals = []
    items = list(adaptive.items())
    for (t0,v0),(t1,v1) in zip(items,items[1:]):
        delta = v1-v0
        intervals.append({"t0_s":float(t0),"t1_s":float(t1),"delta_T_K":float(delta),
                          "sample_secant_K_per_s":float(delta/(t1-t0))})
    peak = max(intervals,key=lambda x:abs(x["delta_T_K"])) if intervals else None
    return {"scope":"documented observations only; no native fields read; no CFD",
            "coordinate_m":coords[0],"fixed_mesh_metal_identity_reported":True,
            "pairing":"exact decimal timestamp; no interpolation or extrapolation",
            "common_rows":rows,"fixed_only_s":[float(t) for t in sorted(fixed.keys()-adaptive.keys())],
            "adaptive_only_s":[float(t) for t in sorted(adaptive.keys()-fixed.keys())],
            "adaptive_intervals":intervals,"largest_recorded_adaptive_swing":peak,
            "failed_dt_over_fixed_dt":float(failed_dt/fixed_dt),
            "fixed_mpi_control_is_separate_run":True,
            "failed_time_s":d["failed_s"],"last_completed_s":d["last_completed_s"],
            "co_before_failure":d["co_before_failure"],"root_cause_proven":False,
            "physical_validation":False,"new_solver_run":False,
            "limitations":["sample secants are not instantaneous physical cooling rates",
                           "probe and global extrema must not be conflated",
                           "metal mesh comparison does not establish complete partition identity",
                           "missing instants remain missing"]}

def read_compare(path):
    data = Path(path).read_bytes()
    result = compare(json.loads(data))
    return {"source_sha256":hashlib.sha256(data).hexdigest(),**result}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("status",type=Path)
    args=ap.parse_args()
    print(json.dumps(read_compare(args.status),indent=2,allow_nan=False))

if __name__ == "__main__":
    main()
