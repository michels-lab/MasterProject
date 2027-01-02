"""C1 fluid/mold interface diagnostic; never equate native q() to matrix flux."""
from __future__ import annotations
import gzip
import hashlib
import math
import re
from fs_c08_native_interface_budget import audit_interfaces as audit_native_interfaces
from pathlib import Path

TOKEN=re.compile(r'"[^"\n]*"|[{}();]|[^\s{}();]+')
def boundary_inventory(path):
    """Read explicit OpenFOAM polyMesh/boundary patch metadata, not guessed names."""
    if not path.is_file():
        path=path.with_name(path.name+".gz")
    raw=path.read_bytes()
    data=gzip.decompress(raw) if path.suffix==".gz" else raw
    clean=re.sub(r"/\*.*?\*/|//[^\n]*","",data.decode("utf-8"),flags=re.S)
    tokens=TOKEN.findall(clean)
    # boundary files contain FoamFile dictionary then count and patch list.
    if not tokens or tokens[0]!="FoamFile" or tokens[1]!="{":
        raise ValueError("missing FoamFile header")
    def group(i,left,right):
        if tokens[i]!=left: raise ValueError("invalid boundary delimiter")
        depth=1
        j=i+1
        while j<len(tokens):
            if tokens[j]==left: depth+=1
            elif tokens[j]==right:
                depth-=1
                if depth==0: return j
            j+=1
        raise ValueError("unterminated boundary group")
    i=group(1,"{","}")+1
    count=int(tokens[i]); i+=1
    if tokens[i]!="(": raise ValueError("missing patch list")
    i+=1
    patches={}
    for _ in range(count):
        name=tokens[i].strip('"'); i+=1
        if name in patches or not name: raise ValueError("duplicate patch")
        end=group(i,"{","}")
        # Only first-level explicit values, never nested group guesses.
        j=i+1; fields={}
        while j<end:
            key=tokens[j]; j+=1
            value=[]
            while j<end and tokens[j]!=";":
                if tokens[j]=="{":
                    j=group(j,"{","}")+1; break
                if tokens[j]=="(":
                    k=group(j,"(",")")
                    value+=tokens[j:k+1]; j=k+1
                else:
                    value.append(tokens[j]); j+=1
            if j<end and tokens[j]==";": j+=1
            if len(value)==1:
                if key in fields: raise ValueError("duplicate patch field")
                fields[key]=value[0].strip('"')
        if "type" not in fields: raise ValueError("missing patch type")
        patches[name]=fields
        i=end+1
    if i>=len(tokens) or tokens[i]!=")": raise ValueError("patch count mismatch")
    return patches,hashlib.sha256(raw).hexdigest()

def neighbour(fields):
    candidates=[]
    for r,p in (("neighbourRegion","neighbourPatch"),("sampleRegion","samplePatch")):
        if r in fields or p in fields:
            if r not in fields or p not in fields: raise ValueError("partial mapped metadata")
            candidates.append((fields[r],fields[p]))
    if not candidates or len(set(candidates))!=1:
        raise ValueError("no unambiguous explicit mapped neighbour")
    return candidates[0]

def pair_interfaces(fluid,mold):
    pairs=[]
    used=set()
    for f,fields in fluid.items():
        if not fields["type"].startswith("mapped"): continue
        r,m=neighbour(fields)
        if r!="mold": raise ValueError("unexpected mapped fluid region "+r)
        if m not in mold or not mold[m]["type"].startswith("mapped"):
            raise ValueError("missing mapped mold patch "+m)
        if neighbour(mold[m])!=("fluid",f) or m in used:
            raise ValueError("nonreciprocal or duplicate mapped pair")
        pairs.append((f,m)); used.add(m)
    if not pairs or used!={m for m,v in mold.items() if v["type"].startswith("mapped")}:
        raise ValueError("incomplete mapped interface inventory")
    return pairs

def audit(log,case,joined_records):
    fluid,fsha=boundary_inventory(case/"constant/fluid/polyMesh/boundary")
    mold,msha=boundary_inventory(case/"constant/mold/polyMesh/boundary")
    pairs=pair_interfaces(fluid,mold)
    bytime={}
    for line in log.splitlines():
        if "FS_C08_REAL_CFD_PATCH_BUDGET" not in line: continue
        items=re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)=([^\s]+)",line)
        fields=dict(items)
        if len(items)!=len(fields): raise ValueError("duplicate fluid patch budget field")
        t=float(fields["time_s"]); q=float(fields["signedCHTHeatOut_W"]); name=fields["patch"]
        if not math.isfinite(t) or t<=0 or not math.isfinite(q): raise ValueError("invalid fluid patch budget")
        row=bytime.setdefault(t,{})
        if name in row: raise ValueError("duplicate fluid patch budget")
        row[name]=q
    rows=[]
    for row in joined_records:
        t=row["time_s"]; dt=row["dt_s"]
        f=bytime.get(t,{}); m=row["mold_patch_heat_out_W"]
        # Mesh inventory (including external patches) must match both actual logs.
        if set(f)!=set(fluid) or set(m)!=set(mold):
            raise ValueError("incomplete fluid/mold patch inventory at "+str(t))
        for a,b in pairs:
            imbalance=f[a]+m[b]
            if not math.isfinite(imbalance): raise ValueError("nonfinite interface imbalance")
            rows.append({"time_s":t,"dt_s":dt,"fluid_patch":a,"mold_patch":b,
                "fluid_matrix_heat_out_W":f[a],"mold_native_q_out_W":m[b],
                "outward_sum_W":imbalance,"outward_sum_J":dt*imbalance})
    if not rows: raise ValueError("no complete accepted interface records")
    native=audit_native_interfaces(log,[row["time_s"] for row in joined_records])
    actual={(p["fluid_patch"],p["mold_patch"]) for row in native["records"] for p in row["pairs"]}
    native_agrees=(actual==set(pairs)) if native["interface_pairing_verified"] else None
    return {"status":"RECIPROCAL_METADATA_AND_FLUX_DIAGNOSTICS_AVAILABLE",
        "native_runtime_patch_identity":native,"native_and_dictionary_pairs_agree":native_agrees,
        "boundary_sha256":{"fluid":fsha,"mold":msha},"pairs":pairs,
        "rows":rows,"sum_signed_interface_difference_J":math.fsum(x["outward_sum_J"] for x in rows),
        "sum_absolute_interface_difference_J":math.fsum(abs(x["outward_sum_J"]) for x in rows),
        "reciprocal_patch_metadata_verified":True,
        "interface_pairing_verified":False,"global_CHT_energy_verified":False,
        "scope":"Reciprocal dictionary names only, not face-map/area verification. Fluid cached matrix heat flux versus mold native q; no equation-equivalence or physical acceptance."}
