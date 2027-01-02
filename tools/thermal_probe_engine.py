"""Solver-independent fixed-probe metrics and spatial exports; SI units internally."""
from __future__ import annotations
from dataclasses import dataclass
import math
import csv
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree

def require(ok,msg):
    if not ok: raise ValueError(msg)

def finite(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)

@dataclass(frozen=True)
class Candidate:
    name: str
    xyz: tuple
    source: str = "requested"
    def __post_init__(self):
        require(bool(self.name) and len(self.xyz)==3 and all(finite(x) for x in self.xyz),"invalid candidate")

class Phase:
    def __init__(self,threshold):
        self.threshold=threshold;self.last=None;self.next=None;self.final_active=None
    def observe(self,t,a):
        if a is None:
            self.final_active=None
            self.next=None
        elif a>self.threshold:
            self.last=t;self.next=None;self.final_active=True
        else:
            if self.last is not None and self.next is None:self.next=t
            self.final_active=False
    def report(self):
        status=("UNKNOWN_FINAL_STATE" if self.final_active is None else
                "RIGHT_CENSORED" if self.final_active else
                "NO_LIQUID_ABOVE_THRESHOLD" if self.last is None else
                "OBSERVED_LAST_CROSSING")
        return dict(status=status,last_above_s=self.last,first_saved_below_after_last_above_s=self.next)

class Score:
    def __init__(self,threshold,min_rise,min_duration,min_rate):
        self.phase=Phase(threshold);self.previous=None;self.valid=0;self.n=0
        self.area=0.;self.duration=0.;self.worst=0.;self.event=None;self.events=0;self.largest=0.
        self.min_rise=min_rise;self.min_duration=min_duration;self.min_rate=min_rate
    def finish_event(self):
        if self.event:
            t0,t1,rise=self.event
            if rise>=self.min_rise and t1-t0>=self.min_duration:
                self.events+=1;self.largest=max(self.largest,rise)
        self.event=None
    def observe(self,t,ref,value):
        self.n+=1
        if value is None:
            self.phase.observe(t,None);self.previous=None;self.finish_event();return
        T,a=value
        require(finite(T) and T>0 and finite(a) and 0<=a<=1,"invalid probe observation")
        require(T<=ref+1e-8,"probe exceeds supplied reference; inconsistent support")
        self.valid+=1;e=max(0.,ref-T);self.worst=max(self.worst,e);self.phase.observe(t,a)
        if self.previous:
            tp,ep,Tp,ap=self.previous;dt=t-tp
            require(dt>0,"nonmonotonic score clock")
            self.duration+=dt;self.area+=dt*(e*e+ep*ep)/2
            rise=T-Tp
            if rise>0 and rise/dt>=self.min_rate and max(a,ap)>self.phase.threshold:
                self.event=(tp,t,rise) if self.event is None else (self.event[0],t,self.event[2]+rise)
            else:self.finish_event()
        self.previous=(t,e,T,a)
    def report(self,expected,window_duration,ref_phase):
        self.finish_event()
        complete=(self.n==expected and self.valid==expected and
                  math.isclose(self.duration,window_duration,rel_tol=1e-9,abs_tol=1e-10))
        phase=self.phase.report()
        lag=(ref_phase["last_above_s"]-phase["last_above_s"]
             if complete and phase["status"]==ref_phase["status"]=="OBSERVED_LAST_CROSSING" else None)
        return dict(eligible=complete,coverage_states=self.valid,expected_states=expected,
                    coverage_duration_s=self.duration,rms_K=math.sqrt(self.area/self.duration) if complete else None,
                    worst_K=self.worst if complete else None,phase=phase,last_liquid_lag_s=lag,
                    positive_rise_candidates=self.events if complete else None,
                    largest_candidate_rise_K=self.largest if complete else None)

class Study:
    """Windows must be explicitly bounded by actual saved times, not interpolated."""
    def __init__(self,candidates,windows,threshold=.001,min_rise=.2,min_duration=.1,min_rate=.1):
        self.candidates=list(candidates);self.windows=dict(windows)
        require(self.candidates and len({c.name for c in self.candidates})==len(self.candidates),"empty/duplicate candidates")
        require(self.windows and all(len(w)==2 and all(finite(v) for v in w) and w[0]<w[1] for w in self.windows.values()),"invalid windows")
        require(all(finite(x) for x in (threshold,min_rise,min_duration,min_rate)) and 0<=threshold<1 and min(min_rise,min_duration,min_rate)>0,"invalid thresholds")
        self.times=[];self.clocks={k:[] for k in windows}
        self.refs={k:Phase(threshold) for k in windows}
        self.scores={k:[Score(threshold,min_rise,min_duration,min_rate) for _ in self.candidates] for k in windows}
        self.threshold=threshold;self.event_thresholds=dict(min_rise_K=min_rise,min_duration_s=min_duration,min_rate_K_s=min_rate)
    def observe(self,t,ref_T,ref_alpha,values):
        require(finite(t) and (not self.times or t>self.times[-1]),"invalid study clock")
        require(finite(ref_T) and ref_T>0 and finite(ref_alpha) and 0<=ref_alpha<=1,"invalid reference")
        require(len(values)==len(self.candidates),"candidate width mismatch")
        self.times.append(t)
        for k,(lo,hi) in self.windows.items():
            if lo<=t<=hi:
                self.clocks[k].append(t);self.refs[k].observe(t,ref_alpha)
                for score,value in zip(self.scores[k],values):score.observe(t,ref_T,value)
    def finish(self):
        result={}
        for k,(lo,hi) in self.windows.items():
            clock=self.clocks[k]
            require(len(clock)>=2 and clock[0]==lo and clock[-1]==hi,"window boundary not saved: "+k)
            ref=self.refs[k].report()
            rows=[]
            for candidate,score in zip(self.candidates,self.scores[k]):
                row=score.report(len(clock),hi-lo,ref)
                row.update(candidate=candidate.name,xyz_m=list(candidate.xyz),source=candidate.source)
                rows.append(row)
            eligible=[r for r in rows if r["eligible"]]
            # Independent rankings: do not hide trade-offs in a single weighted score.
            rms=sorted(eligible,key=lambda r:(r["rms_K"],r["worst_K"],r["candidate"]))
            worst=sorted(eligible,key=lambda r:(r["worst_K"],r["rms_K"],r["candidate"]))
            lag=sorted((r for r in eligible if r["last_liquid_lag_s"] is not None),
                       key=lambda r:(abs(r["last_liquid_lag_s"]),r["rms_K"],r["candidate"]))
            # Pareto across thermal RMS, worst error, and observed last-liquid timing.
            # No phase score for right-censored/no-liquid windows.
            pareto=[]
            for a in lag:
                v=(a["rms_K"],a["worst_K"],abs(a["last_liquid_lag_s"]))
                if not any(all(x<=y for x,y in zip(u,v)) and any(x<y for x,y in zip(u,v))
                    for b in lag if b is not a
                    for u in [(b["rms_K"],b["worst_K"],abs(b["last_liquid_lag_s"]))]):
                    pareto.append(a["candidate"])
            result[k]=dict(window_s=[lo,hi],states=len(clock),reference_phase=ref,
                candidates=rows,eligible_count=len(eligible),
                rank_rms=[r["candidate"] for r in rms],rank_worst=[r["candidate"] for r in worst],
                rank_last_liquid=[r["candidate"] for r in lag],pareto_phase_thermal=pareto)
        return dict(scope="FIXED_VIRTUAL_PROBES",threshold_alphaL=self.threshold,
                    event_thresholds=self.event_thresholds,windows=result,
                    installed_position_selected=False,physical_validation=False,
                    event_interpretation="Positive temperature rise while sampled liquid is present; diagnostic only, not identification of metallurgical recalescence.")

def write_points(path,coords,scalars):
    """VTK XML PolyData, one vertex per point, ASCII, no optional dependencies."""
    coords=list(coords);n=len(coords);require(all(len(c)==3 and all(finite(x) for x in c) for c in coords),"bad coordinates")
    root=Element("VTKFile",type="PolyData",version="0.1",byte_order="LittleEndian")
    piece=SubElement(SubElement(root,"PolyData"),"Piece",NumberOfPoints=str(n),NumberOfVerts=str(n),
        NumberOfLines="0",NumberOfStrips="0",NumberOfPolys="0")
    data=SubElement(piece,"PointData")
    for key,values in scalars.items():
        values=list(values);require(len(values)==n and all(v is None or finite(v) for v in values),"bad VTK scalar")
        a=SubElement(data,"DataArray",type="Float64",Name=key,format="ascii")
        a.text=" ".join("NaN" if v is None else str(v) for v in values)
    points=SubElement(piece,"Points")
    SubElement(points,"DataArray",type="Float64",NumberOfComponents="3",format="ascii").text=" ".join(str(v) for p in coords for v in p)
    verts=SubElement(piece,"Verts")
    SubElement(verts,"DataArray",type="Int64",Name="connectivity",format="ascii").text=" ".join(map(str,range(n)))
    SubElement(verts,"DataArray",type="Int64",Name="offsets",format="ascii").text=" ".join(map(str,range(1,n+1)))
    with Path(path).open("xb") as f:ElementTree(root).write(f,encoding="utf-8",xml_declaration=True)

def export_candidates(out,report):
    out=Path(out);rows=[]
    for window_index,(key,w) in enumerate(report["windows"].items()):
        for rank,r in enumerate(w["candidates"]):
            rows.append(dict(window=key,candidate=r["candidate"],source=r["source"],
                x_m=r["xyz_m"][0],y_m=r["xyz_m"][1],z_m=r["xyz_m"][2],eligible=r["eligible"],
                rms_K=r["rms_K"],worst_K=r["worst_K"],last_liquid_lag_s=r["last_liquid_lag_s"],
                last_above_s=r["phase"]["last_above_s"],phase_status=r["phase"]["status"],
                positive_rise_candidates=r["positive_rise_candidates"],largest_candidate_rise_K=r["largest_candidate_rise_K"],
                coverage_states=r["coverage_states"],expected_states=r["expected_states"]))
        rr=w["candidates"]
        write_points(out/f"candidates_{window_index}.vtp",[r["xyz_m"] for r in rr],
            {key:[r[key] for r in rr] for key in ("rms_K","worst_K","last_liquid_lag_s","positive_rise_candidates")})
    with (out/"candidate_metrics.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def write_pvd(path,states):
    """ParaView time collection; paths are relative to the collection."""
    states=list(states)
    require(states and all(finite(t) and Path(name).name==name and name.endswith(".vtp") for t,name in states)
         and all(a[0]<b[0] for a,b in zip(states,states[1:])),"invalid VTK time collection")
    root=Element("VTKFile",type="Collection",version="0.1",byte_order="LittleEndian")
    collection=SubElement(root,"Collection")
    for t,name in states:SubElement(collection,"DataSet",timestep=str(t),group="",part="0",file=name)
    with Path(path).open("xb") as f:ElementTree(root).write(f,encoding="utf-8",xml_declaration=True)
