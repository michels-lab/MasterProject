"""Read-only Foundation14 extractor backend: same mesh and fields, true cell containment."""
from __future__ import annotations
import csv
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
from thermal_probe_engine import require
from quickcup_hotspot import digest,NUM

CELL_HEADER="time_s,cell_id,x_m,y_m,z_m,volume_m3,T_K,phase,occupancy".split(",")
MAP_HEADER=["candidate_index","cell_id"]

def read_native_csv(cellpath,mappath,expected_time,candidates,expected_cells=None):
    coords=[];vol=[];T=[];phase=[];occ=[]
    with cellpath.open(newline="",encoding="utf-8") as f:
        r=csv.DictReader(f);require(r.fieldnames==CELL_HEADER,"unexpected native cell CSV header")
        for i,row in enumerate(r):
            require(None not in row and int(row["cell_id"])==i,"nonconsecutive native cell ids")
            t=float(row["time_s"]);xyz=tuple(float(row[k]) for k in ("x_m","y_m","z_m"))
            v,temp,a,o=(float(row[k]) for k in ("volume_m3","T_K","phase","occupancy"))
            require(math.isclose(t,expected_time,rel_tol=1e-12,abs_tol=1e-12) and all(math.isfinite(x) for x in (*xyz,v,temp,a,o)) and v>0,"invalid native cell row")
            coords.append(xyz);vol.append(v);T.append(temp);phase.append(a);occ.append(o)
    n=len(coords)
    require(n and (expected_cells is None or n==expected_cells),"unexpected native cell count")
    mapping=[]
    with mappath.open(newline="",encoding="utf-8") as f:
        r=csv.DictReader(f);require(r.fieldnames==MAP_HEADER,"unexpected native mapping header")
        for i,row in enumerate(r):
            require(None not in row and int(row["candidate_index"])==i and i<len(candidates),"invalid mapping order")
            k=int(row["cell_id"]);require(-1<=k<n,"invalid native containing cell index")
            mapping.append(None if k==-1 else k)
    require(len(mapping)==len(candidates),"native mapping coverage mismatch")
    return coords,vol,T,phase,occ,mapping

def source_snapshot(case,region,states,fields):
    """Hash the actual native inputs, including compressed fields and mesh history."""
    names={}
    def add(p):
        require(not p.is_symlink() and p.is_file(),"missing or redirected native source "+str(p))
        require(p.resolve().is_relative_to(case) and all(not q.is_symlink() for q in p.parents if q!=case and q.is_relative_to(case)),"native source escapes case or uses symlink ancestor")
        names[str(p.relative_to(case))]=digest(p)
    def actual(p):
        found=[q for q in (p,p.with_name(p.name+".gz")) if q.exists() or q.is_symlink()]
        require(len(found)==1,"missing or ambiguous native field "+str(p))
        return found[0]
    def mesh(root):
        if not root.exists():return
        require(root.is_dir() and not root.is_symlink(),"invalid mesh root")
        for p in sorted(root.rglob("*")):
            require(not p.is_symlink(),"redirected mesh source")
            if p.is_file():add(p)
    add(case/"system/controlDict")
    # Hash dictionaries/materials and constant geometry, not only selected mesh arrays.
    for folder in (case/"system",case/"constant"):
        require(folder.is_dir() and not folder.is_symlink(),"missing or redirected native dictionary root")
        for p in sorted(folder.rglob("*")):
            require(not p.is_symlink(),"redirected native dictionary input")
            if p.is_file():add(p)
    root=case/"constant"/region/"polyMesh" if region else case/"constant/polyMesh"
    require(root.is_dir(),"missing constant mesh")
    mesh(root)
    for p in case.iterdir():
        if p.is_dir() and re.fullmatch(NUM,p.name) and float(p.name)<=states[-1]["time_s"]:
            mesh(p/region/"polyMesh" if region else p/"polyMesh")
    for state in states:
        p=case/state["label"]/region if region else case/state["label"]
        for name in fields:add(actual(p/name))
    return names

class FoundationReader:
    def __init__(self,exe,case,region,states,temp,phase,occ,timeout=120):
        self.exe=Path(exe).resolve();self.case=case;self.region=region
        self.states=states;self.temp=temp;self.phase=phase;self.occ=occ
        require(self.exe.is_file() and os.access(self.exe,os.X_OK),"missing native extractor executable")
        require(os.environ.get("WM_PROJECT_VERSION")=="14","load actual Foundation14 before extraction")
        require(type(timeout) is int and timeout>0,"invalid native timeout")
        self.timeout=timeout;self.fields=[temp,phase]+([occ] if occ else [])
        self.hashes=source_snapshot(case,region,states,self.fields);self.binary_sha=digest(self.exe)
    def read(self,state,candidates):
        with tempfile.TemporaryDirectory(prefix="thermal-native-") as tmp:
            p=Path(tmp);points=p/"points.txt";cells=p/"cells.csv";mapping=p/"map.csv"
            points.write_text("".join(" ".join(format(v,".17g") for v in c.xyz)+"\n" for c in candidates))
            args=[str(self.exe),"-case",str(self.case),"-time",state["label"],"-temperature",self.temp,
                  "-phase",self.phase,"-points",str(points),"-cellsOut",str(cells),"-mapOut",str(mapping)]
            if self.region:args+=["-region",self.region]
            if self.occ:args+=["-occupancy",self.occ]
            proc=subprocess.run(args,cwd=p,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=self.timeout)
            require(proc.returncode==0 and "THERMAL_NATIVE_STATE_READ_ONLY_PASS" in proc.stdout,
                "native extraction failed at "+state["label"]+": "+proc.stdout[-6000:])
            return read_native_csv(cells,mapping,state["time_s"],candidates,state.get("cells"))
    def verify_unchanged(self):
        require(self.binary_sha==digest(self.exe),"native extractor changed during analysis")
        require(self.hashes==source_snapshot(self.case,self.region,self.states,self.fields),"native input changed during analysis; frozen source required")
