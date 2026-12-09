#!/usr/bin/env python3
"""Compare only common saved times of the published 10s and 200s Case A runs."""
import argparse
import json
import math
from decimal import Decimal
from pathlib import Path
from case_a_fixed_200s_preview import SPECS, REPORT_BLOB, SOURCE_COMMIT, verified, read_series, need

TEN_SOURCE = "ecf371fff2f4f50d912483b6191006bc97d42f6d"
TEN_REPORT_BLOB = "ace10ffbfdbca884b3e7e2f519c6e5b3e2f110e1"
TEN_PINS = {
    "boundary":"43a8230da2df4359166cdcd471804da87da0f273",
    "interface":"ea1bae4dadd282bd212981a97bdb350b9f15762e",
    "top":"11083b637f2fac46f671303e91b435882e48b6f7",
    "H":"70e7db34c2f3c805375d2088af14dce044c880fa",
    "latent":"e6dc77e1d554484a6786def0da4647023fd586b6",
    "alpha":"bdb8f647fbb4a40b2b45265d066f84520426c381",
    "rate":"1e671390ebea6e6eab3a27857891265cd1c0f022",
    "cool":"d8f71ff09ff6efdc94286f7baee091b86ea4bf67",
    "phi":"6950e5edfe2b6974779fd89fb28b8fb059328e47",
    "Co":"4b6d0d5f91b55a4f97b82856cddbf0f1b1d828d6",
    "gradT":"b59ff27b54a5295ed13fa4e7ab8cf205649deb60",
    "gradRho":"175a2b0615134f20a2cabcf14fe433fee452077d",
    "T":"f12ed43f6eb859653ffb7302d5838095e519fd45",
    "U":"f1f1a619a4da6dc6cf626f2f16438233437e5c48",
    "probe_alpha":"0f8dd3512da8916ff06f457893264e4cc4444191",
    "rho":"3862112f28fc9c99e90dc44d5e2b4345b456a1e3",
    "p":"d1d1ecab81394d3bc20b6213091965af13c578eb",
}
def compare_exact(left,right):
    """Pair using the time key, with no interpolation or nearest match."""
    index={r[0]:r for r in left}
    need(len(index)==len(left),"duplicate left time")
    need(len({r[0] for r in right})==len(right),"duplicate right time")
    width=len(right[0]) if right else 0
    need(width>1,"empty or invalid series")
    need(all(len(r)==width for r in left+right),"unequal series widths")
    need(all(r[0] in index for r in right),"unmatched target time")
    differences=[tuple(b-a for a,b in zip(index[r[0]][1:],r[1:])) for r in right]
    maxima=[max(abs(r[c]) for r in differences) for c in range(width-1)]
    rms=[math.sqrt(math.fsum(r[c]**2 for r in differences)/len(differences)) for c in range(width-1)]
    return {"common_rows":len(right),"different_rows":sum(any(x!=0 for x in r) for r in differences),
            "max_abs_by_column":maxima,"rmse_by_column":rms,
            "compared_numeric_values_excluding_time":len(right)*(width-1)}

def compare_hashes(ten, long):
    left=ten["input_sha256"]
    result={}
    for name in ("source_sha256","source_input_sha256","input_sha256","mesh_sha256"):
        right=long[name]
        common=sorted(left.keys() & right.keys())
        diff={k:{"ten":left[k],"fixed200":right[k]} for k in common if left[k]!=right[k]}
        result[name]={"common":len(common),"equal":len(common)-len(diff),"different":diff,
                      "only_ten":sorted(left.keys()-right.keys()),"only_fixed200":sorted(right.keys()-left.keys())}
    return result

def analyze(ten_root,long_root):
    ten=json.loads(verified(ten_root/"C14_A_FAITHFUL_RUNTIME_REPORT.json",TEN_REPORT_BLOB))
    long=json.loads(verified(long_root/"analysis_preview/CAMPAIGN_200S_REPORT.json",REPORT_BLOB))
    need(ten["status"]=="FAITHFUL_C14_RUNTIME_READY" and ten["solver_completed"] is True
         and ten["solver"]["native_solver_steps"]==10000 and ten["solver"]["last_time_s"]==10
         and ten["solver"]["rc"]==0,"wrong 10s evidence")
    need(long["case"]=="C14-3DA-200s" and long["dt_s"]==.001
         and long["solver_completed"] is True and long["solver_steps"]==200000,"wrong 200s evidence")
    hashes=compare_hashes(ten,long)
    need(hashes["mesh_sha256"]["common"]==12 and hashes["mesh_sha256"]["equal"]==12,"mesh metadata mismatch")
    need(TEN_PINS.keys()==SPECS.keys(),"source specification mismatch")
    metrics={}
    for key,(path,pin,width,header) in SPECS.items():
        probe=path.startswith("temperatureProbe/")
        left=read_series(verified(ten_root/"postProcessing/metal"/path,TEN_PINS[key]),width,header,probe,
                         count=10001 if probe else 101,step=Decimal(".001") if probe else Decimal(".1"))
        right=read_series(verified(long_root/"analysis_preview/postProcessing/metal"/path,pin),width,header,probe)
        window=[r for r in right if r[0]<=10]
        need(len(window)==101,"wrong common coverage")
        metrics[key]={**compare_exact(left,window),"ten_source_rows":len(left),"fixed200_source_rows":len(right),
                      "ten_blob":TEN_PINS[key],"fixed200_blob":pin}
    return {"scope":"published 10 s versus fixed 200 s common 0..10 s only",
            "ten_source_commit":TEN_SOURCE,"fixed200_source_commit":SOURCE_COMMIT,
            "ten_report_blob":TEN_REPORT_BLOB,"fixed200_report_blob":REPORT_BLOB,
            "series_count":len(metrics),"common_rows":sum(x["common_rows"] for x in metrics.values()),
            "different_rows":sum(x["different_rows"] for x in metrics.values()),
            "compared_values":sum(x["compared_numeric_values_excluding_time"] for x in metrics.values()),
            "ten_native_rows_read":sum(x["ten_source_rows"] for x in metrics.values()),
            "metrics":metrics,"reported_hash_comparison":hashes,
            "limitations":["numeric equality at published precision is not bytewise field equality",
                           "two reports carry different time horizon and I/O controls",
                           "reported hash equality is not an independent mesh-file rehash",
                           "same solver step size; no temporal or spatial independence test",
                           "shared 0..10 s interval must not count as independent validation data"],
            "physical_validation":False,"temporal_independence":False,"grid_independence":False}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ten_case",type=Path)
    ap.add_argument("fixed200_publication",type=Path)
    args=ap.parse_args()
    print(json.dumps(analyze(args.ten_case,args.fixed200_publication),indent=2,allow_nan=False))
