#!/usr/bin/env python3
"""Read accepted native C1 topology and conservative face inventory snapshots.
Geometric connectivity of positive liquid support is NOT hydraulic connectivity.
No physical reservoir is inferred from a gas vent, and no pore volume is created.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from collections import defaultdict
from xml.etree.ElementTree import Element,SubElement,ElementTree
from fs_c08_feeding_network import require

CELL=("cell_id x_m y_m z_m volume_m3 old_liquid_kg_m3 old_solid_kg_m3 "
      "liquid_kg_m3 solid_kg_m3 old_rho_liquid_kg_m3 old_rho_solid_kg_m3 "
      "rho_liquid_kg_m3 rho_solid_kg_m3 converted_kg_m3 T_K p_Pa").split()
FACE="face_id owner neighbour patch liquid_mass_flux_out_owner_kg_s".split()
FILES=("snapshot.complete","cells.csv","faces.csv")

def hashes(root):
    result={}
    for name in FILES:
        p=root/name
        require(p.is_file() and not p.is_symlink(),"missing or redirected complete snapshot file: "+name)
        result[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    return result

def read(root):
    before=hashes(root)
    entries=[s.split("=",1) for s in (root/"snapshot.complete").read_text().splitlines()]
    require(all(len(x)==2 for x in entries) and len(dict(entries))==len(entries),"invalid snapshot marker")
    meta=dict(entries)
    require(set(meta)=={"schema","time_s","dt_s","cells","faces"} and meta["schema"]=="C1_NATIVE_FEEDING_SNAPSHOT_V1","invalid native snapshot schema")
    t,dt=float(meta["time_s"]),float(meta["dt_s"])
    require(math.isfinite(t) and math.isfinite(dt) and t>=0 and dt>0,"invalid native clock")
    def table(name,header,ints,text=()):
        with (root/name).open(newline="",encoding="utf-8") as f:
            r=csv.DictReader(f)
            require(r.fieldnames==header,"invalid "+name+" header")
            for row in r:
                require(None not in row and all(v is not None for v in row.values()),"incomplete CSV row")
                yield {k:(v if k in text else int(v) if k in ints else float(v)) for k,v in row.items()}
    cells=list(table("cells.csv",CELL,("cell_id",)))
    faces=list(table("faces.csv",FACE,("face_id","owner","neighbour"),("patch",)))
    require(len(cells)==int(meta["cells"])>0 and len(faces)==int(meta["faces"]) and
            [x["cell_id"] for x in cells]==list(range(len(cells))) and
            sorted(x["face_id"] for x in faces)==list(range(len(faces))),"native inventory identity/count mismatch")
    require(hashes(root)==before,"native snapshot changed during read")
    return cells,faces,t,dt,before

def components(active,faces):
    parent=list(range(len(active)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for face in faces:
        i,j=face["owner"],face["neighbour"]
        if j>=0 and active[i] and active[j]:
            a,b=root(i),root(j)
            if a!=b:parent[max(a,b)]=min(a,b)
    return [root(i) if a else -1 for i,a in enumerate(active)]

def analyze(cells,faces,dt,threshold):
    n=len(cells);require(n>0 and math.isfinite(dt) and dt>0 and 0<=threshold<1,"invalid cells/time/reporting threshold")
    require([c["cell_id"] for c in cells]==list(range(n)),"invalid cell identity")
    for i,c in enumerate(cells):
        require(all(math.isfinite(c[k]) for k in CELL if k!="cell_id") and c["volume_m3"]>0 and c["T_K"]>0,"invalid native cell")
        require(all(c[k]>=0 for k in ("old_liquid_kg_m3","old_solid_kg_m3","liquid_kg_m3","solid_kg_m3")),"negative conserved phase mass")
        require(all(c[k]>0 for k in ("old_rho_liquid_kg_m3","old_rho_solid_kg_m3","rho_liquid_kg_m3","rho_solid_kg_m3")),"invalid intrinsic density")
    old=[];new=[];rates=[0.]*n;inflow=[0.]*n;outflow=[0.]*n
    for c in cells:
        def fractions(prefix):
            l=c[prefix+"liquid_kg_m3"]/c[prefix+"rho_liquid_kg_m3"]
            s=c[prefix+"solid_kg_m3"]/c[prefix+"rho_solid_kg_m3"]
            return l,s,l/(l+s) if l+s else 0.
        old.append(fractions("old_"));new.append(fractions(""))
    for f in faces:
        i,j,q=f["owner"],f["neighbour"],f["liquid_mass_flux_out_owner_kg_s"]
        require(0<=i<n and -1<=j<n and i!=j and math.isfinite(q) and
                ((j==-1)==bool(f["patch"])),"invalid signed native face")
        rates[i]-=q;inflow[i]+=max(0.,-q);outflow[i]+=max(0.,q)
        if j>=0:rates[j]+=q;inflow[j]+=max(0.,q);outflow[j]+=max(0.,-q)
    previous=components([l>0 and f>threshold for l,s,f in old],faces)
    current=components([l>0 and f>threshold for l,s,f in new],faces)
    old_to_new=defaultdict(set);new_to_old=defaultdict(set)
    for a,b in zip(previous,current):
        if a>=0 and b>=0:old_to_new[a].add(b);new_to_old[b].add(a)
    aggregates={};rows=[]
    for i,c in enumerate(cells):
        V=c["volume_m3"];l0,s0,f0=old[i];l,s,f=new[i]
        ml0,ms0=c["old_liquid_kg_m3"],c["old_solid_kg_m3"]
        ml,ms=c["liquid_kg_m3"],c["solid_kg_m3"]
        # Same discrete ordering as FS_C08_DiscreteVolumeBudget.H.
        vl0,vs0=1/c["old_rho_liquid_kg_m3"],1/c["old_rho_solid_kg_m3"]
        vl,vs=(vl0,vs0) if ml==0 and ms==0 else (1/c["rho_liquid_kg_m3"],1/c["rho_solid_kg_m3"])
        dm=dt*rates[i]/V;gamma=c["converted_kg_m3"]
        transport=V*dm*vl;conversion=V*gamma*(vs-vl)
        density=V*(ml0*(vl-vl0)+ms0*(vs-vs0))
        delta=V*(l+s-l0-s0);defect=math.fsum((delta,-transport,-conversion,-density))
        local_metal=V*(ml+ms-ml0-ms0-dm)
        liquid_residual=V*(ml-ml0-dm+gamma)
        solid_residual=V*(ms-ms0-gamma)
        key=current[i]
        row=dict(cell_id=i,x_m=c["x_m"],y_m=c["y_m"],z_m=c["z_m"],T_K=c["T_K"],p_Pa=c["p_Pa"],
            previous_component=previous[i],component=key,intrinsic_liquid_volume_fraction=f,
            old_metal_volume_m3=V*(l0+s0),metal_volume_m3=V*(l+s),liquid_mass_kg=V*ml,
            volume_transport_m3=transport,volume_conversion_m3=conversion,volume_density_m3=density,
            signed_metal_volume_change_m3=delta,volume_ledger_residual_m3=defect,metal_mass_residual_kg=local_metal,
            liquid_mass_residual_kg=liquid_residual,solid_mass_residual_kg=solid_residual)
        rows.append(row)
        agg=aggregates.setdefault(key,dict(component=key,cells=0,liquid_mass_kg=0.,metal_volume_m3=0.,
            volume_transport_m3=0.,volume_conversion_m3=0.,volume_density_m3=0.,signed_metal_volume_change_m3=0.,
            volume_ledger_residual_m3=0.,metal_mass_residual_kg=0.,boundary_liquid_in_kg=0.,boundary_liquid_out_kg=0.,
            cross_support_liquid_in_kg=0.,cross_support_liquid_out_kg=0.,minimum_pressure_Pa=c["p_Pa"]))
        agg["cells"]+=1
        for k in ("liquid_mass_kg","metal_volume_m3","volume_transport_m3","volume_conversion_m3","volume_density_m3",
                  "signed_metal_volume_change_m3","volume_ledger_residual_m3","metal_mass_residual_kg"):
            agg[k]+=row[k]
        agg["minimum_pressure_Pa"]=min(agg["minimum_pressure_Pa"],c["p_Pa"])
    for face in faces:
        i,j=face["owner"],face["neighbour"];q=dt*face["liquid_mass_flux_out_owner_kg_s"];a=current[i]
        if j<0:
            aggregates[a]["boundary_liquid_in_kg"]+=max(0.,-q)
            aggregates[a]["boundary_liquid_out_kg"]+=max(0.,q)
        else:
            b=current[j]
            if a!=b:
                aggregates[a]["cross_support_liquid_in_kg"]+=max(0.,-q)
                aggregates[a]["cross_support_liquid_out_kg"]+=max(0.,q)
                aggregates[b]["cross_support_liquid_in_kg"]+=max(0.,q)
                aggregates[b]["cross_support_liquid_out_kg"]+=max(0.,-q)
    for a in aggregates.values():
        a["signed_material_volume_change_m3"]=a["volume_conversion_m3"]+a["volume_density_m3"]
        a["intrinsic_material_contraction_m3"]=max(0.,-a["signed_material_volume_change_m3"])
        a["net_observed_metal_volume_reduction_m3"]=max(0.,-a["signed_metal_volume_change_m3"])
        a["hydraulic_deficit_m3"]=None
        a["cavity_volume_m3"]=None
        a["reservoir_identified"]=False
    previous_ids=set(previous)-{-1};current_ids=set(current)-{-1}
    return dict(scope="NATIVE_GEOMETRIC_LIQUID_SUPPORT_AND_SIGNED_VOLUME_LEDGER",threshold=threshold,rows=rows,
        components=sorted(aggregates.values(),key=lambda x:x["component"]),
        liquid_components=len(current_ids),previous_liquid_components=len(previous_ids),
        splits=sum(len(v)>1 for v in old_to_new.values()),merges=sum(len(v)>1 for v in new_to_old.values()),
        disappeared=len(previous_ids-set(old_to_new)),appeared=len(current_ids-set(new_to_old)),
        max_cell_metal_mass_residual_kg=max(abs(x["metal_mass_residual_kg"]) for x in rows),
        max_cell_liquid_mass_residual_kg=max(abs(x["liquid_mass_residual_kg"]) for x in rows),
        max_cell_solid_mass_residual_kg=max(abs(x["solid_mass_residual_kg"]) for x in rows),
        max_cell_volume_ledger_residual_m3=max(abs(x["volume_ledger_residual_m3"]) for x in rows),
        global_metal_mass_residual_kg=math.fsum(x["metal_mass_residual_kg"] for x in rows),
        global_volume_ledger_residual_m3=math.fsum(x["volume_ledger_residual_m3"] for x in rows),
        geometric_connectivity_only=True,hydraulic_isolation_verified=False,porosity_predicted=False,
        physical_validation=False,limitations="Thresholds classify support only; no alteration to phase masses. Old/new overlap is cell overlap on fixed mesh, not material tracking.")

def vtk(path,rows):
    root=Element("VTKFile",type="PolyData",version="0.1",byte_order="LittleEndian")
    piece=SubElement(SubElement(root,"PolyData"),"Piece",NumberOfPoints=str(len(rows)),NumberOfVerts=str(len(rows)),
        NumberOfLines="0",NumberOfStrips="0",NumberOfPolys="0")
    points=SubElement(piece,"Points")
    SubElement(points,"DataArray",type="Float64",NumberOfComponents="3",format="ascii").text=" ".join(
        str(r[k]) for r in rows for k in ("x_m","y_m","z_m"))
    verts=SubElement(piece,"Verts")
    SubElement(verts,"DataArray",type="Int64",Name="connectivity",format="ascii").text=" ".join(map(str,range(len(rows))))
    SubElement(verts,"DataArray",type="Int64",Name="offsets",format="ascii").text=" ".join(map(str,range(1,len(rows)+1)))
    pd=SubElement(piece,"PointData")
    for k in rows[0]:
        if k in ("x_m","y_m","z_m"):continue
        SubElement(pd,"DataArray",type="Float64",Name=k,format="ascii").text=" ".join(str(r[k]) for r in rows)
    with path.open("xb") as f:ElementTree(root).write(f,encoding="utf-8",xml_declaration=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    p.add_argument("--out",required=True,type=Path);p.add_argument("--threshold",type=float,action="append")
    a=p.parse_args();src=a.snapshot.resolve();out=a.out.resolve()
    require(not out.exists() and not out.is_relative_to(src) and not src.is_relative_to(out),"fresh independent output required")
    cells,faces,t,dt,h=read(src);thresholds=a.threshold or [0.,.01,.05,.1]
    require(len(set(thresholds))==len(thresholds),"duplicate thresholds")
    studies=[analyze(cells,faces,dt,x) for x in thresholds]
    out.mkdir(parents=True,exist_ok=False);summaries=[]
    for i,study in enumerate(studies):
        rows=study.pop("rows")
        for name,table in (("cells",rows),("components",study["components"])):
            with (out/f"threshold_{i}_{name}.csv").open("x",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
        vtk(out/f"threshold_{i}_cells.vtp",rows)
        summaries.append(study)
    require(hashes(src)==h,"native source changed during analysis")
    report=dict(time_s=t,dt_s=dt,input_sha256=h,studies=summaries,physical_validation=False)
    (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({**report,"studies":[{k:v for k,v in s.items() if k!="components"} for s in summaries]},indent=2))
if __name__=="__main__":main()
