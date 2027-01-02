"""Join accepted native fluid, discrete-volume and mold ledgers.

No interpolation; no physical validation or implicit interface pairing.
The native solid q() is distinguished from the freshly assembled divq(e).
"""
from __future__ import annotations
import math
import re
from fs_c08_native_interface_budget import audit_interfaces

FIELDS = {
    "FS_C08_ACCEPTED_STATE_LEDGER": ("dt_s","deltaMetalVolume_m3"),
    "FS_C08_REAL_CFD_MASS_BUDGET": ("deltaInternalEnergy_J",
        "nativeEnergySolveAdvectionOut_W","nativeEnergySolveConductionOut_W",
        "nativeMechanicalWork_W","totalInternalEnergyEquationBalance_J"),
    "FS_C08_DISCRETE_METAL_VOLUME_BUDGET": ("dt_s","transport_m3","conversion_m3",
        "densityChange_m3","signedResidual_m3","absResidual_m3",
        "maxCellVolumeResidual","maxLiquidMassResidual_kg_m3",
        "maxSolidMassResidual_kg_m3","maxOldGeometryMismatch"),
    "FS_C08_MOLD_ENERGY_BUDGET": ("dt_s","previousMoldEnergy_J","moldEnergy_J",
        "deltaMoldEnergy_J","nativeStorageRate_W","discreteConductionOut_W",
        "nativeBoundaryHeatOut_W","boundaryMinusOperator_W",
        "moldDiscreteBalance_J","moldCellResidualL1_W",
        "maxMoldCellResidual_W","storageHistoryL1_J","patchCount"),
}
PASS = "FS_C08_NATIVE_METAL_AND_GAS_CONSERVATION_GATES_PASSED"
PATCH = "FS_C08_MOLD_PATCH_BUDGET"

def finite(raw):
    value=float(raw)
    if not math.isfinite(value):
        raise ValueError("nonfinite coupled ledger")
    return value

def close(a,b):
    return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-15)

def audit(log, final_time):
    records={}
    for lineno,line in enumerate(log.splitlines(),1):
        marker=next((m for m in (*FIELDS,PASS,PATCH) if m in line),None)
        if not marker:
            continue
        try:
            pairs=re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)=([^\s]+)",line)
            fields=dict(pairs)
            if len(fields)!=len(pairs):
                raise ValueError("duplicate field")
            time=finite(fields["time_s"])
            if time<=0:
                raise ValueError("nonpositive time")
            rec=records.setdefault(time,{"patches":{}})
            if marker==PATCH:
                if fields["region"]!="mold":
                    raise ValueError("unexpected mold region")
                name=fields["patch"]
                if name in rec["patches"]:
                    raise ValueError("duplicate mold patch")
                rec["patches"][name]=finite(fields["signedNativeHeatOut_W"])
            else:
                if marker in rec:
                    raise ValueError("duplicate coupled marker")
                if marker=="FS_C08_MOLD_ENERGY_BUDGET" and fields["region"]!="mold":
                    raise ValueError("unexpected mold region")
                rec[marker]={k:finite(fields[k]) for k in FIELDS.get(marker,())}
        except (KeyError,ValueError) as exc:
            raise ValueError(f"line {lineno}: {exc}") from exc

    steps=[]
    last=0.0
    previous_mold=None
    expected_patches=None
    for time,rec in sorted(records.items()):
        if not set((*FIELDS,PASS)).issubset(rec) or not rec["patches"]:
            raise ValueError(f"incomplete coupled ledger at {time:g}")
        state,fluid,volume,mold=(rec[k] for k in FIELDS)
        dt=state["dt_s"]
        if dt<=0 or not close(dt,volume["dt_s"]) or not close(dt,mold["dt_s"]):
            raise ValueError("inconsistent coupled dt")
        if not close(time-last,dt):
            raise ValueError("noncontiguous coupled ledger")
        if mold["patchCount"] != len(rec["patches"]):
            raise ValueError("mold patch count mismatch")
        if expected_patches is None:
            expected_patches=set(rec["patches"])
        if set(rec["patches"])!=expected_patches:
            raise ValueError("mold patch coverage changes over time")
        patch_sum=math.fsum(rec["patches"].values())
        operator_balance=(fluid["deltaInternalEnergy_J"]+mold["deltaMoldEnergy_J"]
            +dt*(fluid["nativeEnergySolveAdvectionOut_W"]
            +fluid["nativeEnergySolveConductionOut_W"]
            +fluid["nativeMechanicalWork_W"]+mold["discreteConductionOut_W"]))
        boundary_balance=operator_balance+dt*(mold["nativeBoundaryHeatOut_W"]
            -mold["discreteConductionOut_W"])
        derived={
            "time_s":time,"dt_s":dt,"volume":volume,"mold":mold,
            "mold_patch_heat_out_W":rec["patches"],
            "volume_decomposition_difference_m3":state["deltaMetalVolume_m3"]
                -math.fsum(volume[k] for k in ("transport_m3","conversion_m3",
                    "densityChange_m3","signedResidual_m3")),
            "mold_patch_sum_difference_W":patch_sum-mold["nativeBoundaryHeatOut_W"],
            "mold_inventory_difference_J":mold["moldEnergy_J"]
                -mold["previousMoldEnergy_J"]-mold["deltaMoldEnergy_J"],
            "mold_history_difference_J":None if previous_mold is None else
                mold["previousMoldEnergy_J"]-previous_mold,
            "combined_discrete_operator_balance_J":operator_balance,
            "combined_boundary_diagnostic_balance_J":boundary_balance,
        }
        if not all(math.isfinite(v) for v in derived.values() if isinstance(v,float)):
            raise ValueError("nonfinite combined derived ledger")
        steps.append(derived)
        previous_mold=mold["moldEnergy_J"]
        last=time
    if not steps or not close(last,final_time):
        raise ValueError("coupled ledger does not reach final native time")
    interfaces=audit_interfaces(log,[r["time_s"] for r in steps])
    return {"records":steps,"mold_patch_names":sorted(expected_patches),
        "interface_budget":interfaces,
        "complete_accepted_steps":len(steps),
        "sum_discrete_operator_balance_J":math.fsum(x["combined_discrete_operator_balance_J"] for x in steps),
        "sum_boundary_diagnostic_balance_J":math.fsum(x["combined_boundary_diagnostic_balance_J"] for x in steps),
        "global_CHT_energy_verified":False,"interface_pairing_verified":False,
        "reciprocal_native_patch_metadata_verified":interfaces["interface_pairing_verified"],
        "physical_shrinkage_validated":False,
        "scope":"All fluid + mold energy ledgers; mold q() is not cached divq matrix flux; mapped interface pairing and physical acceptance pending."}
