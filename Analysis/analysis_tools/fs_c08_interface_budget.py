"""Reciprocal native patch identity and aggregate heat accounting, not face-wise closure.
Missing optional evidence never prevents existing coupled-ledger analysis."""
import math
import re
MAP="FS_C08_CHT_PATCH_MAP"
FLUID="FS_C08_REAL_CFD_PATCH_BUDGET"
MOLD="FS_C08_MOLD_PATCH_BUDGET"

def number(v):
    n=float(v)
    if not math.isfinite(n):raise ValueError("nonfinite patch quantity")
    return n

def audit_interfaces(log,accepted_times):
    records={};issues=[];steps=[]
    for lineno,line in enumerate(log.splitlines(),1):
        marker=next((m for m in (MAP,FLUID,MOLD) if m in line),None)
        if not marker:continue
        try:
            pairs=re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)=([^\s]+)",line)
            f=dict(pairs)
            if len(pairs)!=len(f):raise ValueError("duplicate patch key")
            t=number(f["time_s"]);region=f["region"] if marker!=FLUID else "fluid"
            key=(region,f["patch"])
            r=records.setdefault(t,{"maps":{},"fluxes":{}})
            target=r["maps"] if marker==MAP else r["fluxes"]
            if key in target:raise ValueError("duplicate patch record")
            if marker==MAP:
                if f["mapped"] not in ("0","1"):raise ValueError("invalid mapper flag")
                target[key]=(f["neighbourRegion"],f["neighbourPatch"]) if f["mapped"]=="1" else None
            elif marker==FLUID:
                target[key]={"heat_W":number(f["signedCHTHeatOut_W"]),
                    "advected_W":number(f["energySolverAdvectedOut_W"])}
            else:target[key]={"heat_W":number(f["signedNativeHeatOut_W"]),"advected_W":None}
        except (KeyError,ValueError) as e:issues.append(f"line {lineno}: {e}")
    if not any(r["maps"] for r in records.values()):
        return dict(status="UNAVAILABLE_LEGACY_NO_NATIVE_MAPS",records=[],issues=issues,
                    interface_pairing_verified=False,global_CHT_energy_verified=False)
    previous=0.;expected=None
    for time in accepted_times:
        dt=time-previous;previous=time
        try:
            if not math.isfinite(dt) or dt<=0:raise ValueError("invalid accepted time")
            r=records[time];maps=r["maps"];flux=r["fluxes"]
            if not maps or set(maps)!=set(flux):raise ValueError("incomplete native patch metadata/flux")
            if expected is None:expected=dict(maps)
            elif maps!=expected:raise ValueError("patch mapping changed across accepted states")
            pairs=[];outside=[];other=[];seen=set()
            for key,peer in sorted(maps.items()):
                if peer is None:outside.append(key);continue
                if key in seen:continue
                if peer not in maps or maps[peer]!=key:raise ValueError("nonreciprocal mapped patch: "+str(key))
                seen.update((key,peer))
                if {key[0],peer[0]}!={"fluid","mold"}:
                    other.extend((key,peer));continue
                f,m=(key,peer) if key[0]=="fluid" else (peer,key)
                qf,qm=flux[f]["heat_W"],flux[m]["heat_W"]
                pairs.append(dict(fluid_patch=f[1],mold_patch=m[1],
                    fluid_cached_heat_out_W=qf,mold_native_heat_out_W=qm,
                    signed_interface_gap_W=qf+qm,
                    fluid_interface_advected_out_W=flux[f]["advected_W"]))
            if not pairs:raise ValueError("no reciprocal fluid-mold pair")
            steps.append(dict(time_s=time,dt_s=dt,pairs=pairs,
                unmapped_heat_out_W=math.fsum(flux[k]["heat_W"] for k in outside),
                other_mapped_heat_out_W=math.fsum(flux[k]["heat_W"] for k in other),
                all_patch_heat_out_W=math.fsum(v["heat_W"] for v in flux.values()),
                interface_signed_gap_W=math.fsum(p["signed_interface_gap_W"] for p in pairs),
                interface_L1_gap_W=math.fsum(abs(p["signed_interface_gap_W"]) for p in pairs),
                fluid_interface_advected_out_W=math.fsum(p["fluid_interface_advected_out_W"] for p in pairs)))
        except (KeyError,ValueError,OverflowError) as e:issues.append(f"time {time:g}: {e}")
    complete=bool(steps) and len(steps)==len(accepted_times) and not issues
    def integral(key):return math.fsum(r["dt_s"]*r[key] for r in steps) if complete else None
    return dict(status="COMPLETE_RECIPROCAL_NATIVE_PATCH_METADATA" if complete else "PARTIAL_NATIVE_PATCH_DIAGNOSTIC",
        records=steps,issues=issues,accepted_steps=len(accepted_times),covered_steps=len(steps),
        interface_pairing_verified=complete,global_CHT_energy_verified=False,
        integrated_unmapped_heat_out_J=integral("unmapped_heat_out_W"),
        integrated_interface_signed_gap_J=integral("interface_signed_gap_W"),
        integrated_interface_L1_gap_J=integral("interface_L1_gap_W"),
        integrated_fluid_interface_advected_out_J=integral("fluid_interface_advected_out_W"),
        scope="Fluid cached energy-assembly heat versus mold native q(); not a common discrete operator or exact face pairing.")
