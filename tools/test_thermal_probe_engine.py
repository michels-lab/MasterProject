import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from thermal_probe_engine import Candidate,Study,write_points
from thermal_probe_native import RadiusMap,native_run

def field(p,kind,dim,values):
    p.parent.mkdir(parents=True,exist_ok=True)
    body=" ".join("("+ " ".join(map(str,v))+")" if kind=="vector" else str(v) for v in values)
    p.write_text("FoamFile {format ascii; class vol"+kind.title()+"Field;}\ndimensions ["+dim+"];\ninternalField nonuniform List<"+kind+"> "+str(len(values))+" ("+body+");\nboundaryField {}\n")

class ProbeEngineTests(unittest.TestCase):
    def test_window_scores_phase_and_missing(self):
        s=Study([Candidate("a",(0,0,0)),Candidate("b",(1,0,0)),Candidate("missing",(2,0,0))],{"all":[0,3],"later":[1,3]})
        for t,ref,alpha,a,b in [(0,100,1,(100,1),(98,1)),(1,100,.5,(99,0),(100,.5)),(2,99,.1,(97,0),(99,.1)),(3,98,0,(97,0),(98,0))]:
            s.observe(t,ref,alpha,[a,b,None if t==1 else b])
        r=s.finish()["windows"]["all"]
        self.assertEqual(r["rank_rms"][0],"b")
        self.assertEqual(r["rank_last_liquid"][0],"b")
        self.assertEqual(r["candidates"][0]["last_liquid_lag_s"],2)
        self.assertFalse(r["candidates"][2]["eligible"])
        self.assertIsNone(r["candidates"][2]["rms_K"])
    def test_window_boundary_and_censoring(self):
        c=Candidate("p",(0,0,0));s=Study([c],{"w":[0,2]})
        s.observe(0,100,1,[(100,1)]);s.observe(1,101,.5,[(101,.5)])
        with self.assertRaises(ValueError):s.finish()
        s.observe(2,102,.1,[(102,.1)])
        r=s.finish()["windows"]["w"]["candidates"][0]
        self.assertIsNone(r["last_liquid_lag_s"])
        self.assertEqual(r["phase"]["status"],"RIGHT_CENSORED")
        self.assertEqual(r["positive_rise_candidates"],1)
    def test_radius_and_missing(self):
        m=RadiusMap([(0,0,0),(.1,0,0)],.02,[0,1])
        self.assertEqual(m.find((.01,0,0))[0],0)
        self.assertEqual(m.find((.05,0,0)),(None,None))
    def test_dynamic_occupancy_and_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);case=root/"case";out=root/"out"
            for t,xyz,temp,alpha,occupancy in [
              (0,[(0,0,0),(.01,0,0)],[1500,1490],[1,1],[1,1]),
              (1,[(0,0,0),(.012,0,0)],[1600,1480],[0,.5],[0,1]),
              (2,[(0,0,0),(.014,0,0)],[1600,1400],[0,0],[0,1])]:
                p=case/str(t)/"metal"
                field(p/"C","vector","0 1 0 0 0 0 0",xyz);field(p/"V","scalar","0 3 0 0 0 0 0",[1,1])
                field(p/"T","scalar","0 0 0 1 0 0 0",temp);field(p/"liquid","scalar","0 0 0 0 0 0 0",alpha)
                field(p/"metalFraction","scalar","0 0 0 0 0 0 0",occupancy)
            cfg=dict(phase_convention="liquid_fraction_in_metal",mesh_mode="per_state",region="metal",
              temperature_field="T",liquid_fraction_field="liquid",domain_convention="mixed_cells",
              metal_occupancy_field="metalFraction",max_mapping_distance_m=.003,vtk_stride=1,
              states=[dict(time_s=t,label=str(t),cells=2) for t in range(3)],
              candidates=[dict(id="fixed",xyz_m=[0,0,0]),dict(id="moving_support",xyz_m=[.012,0,0])])
            r=native_run(case,out,cfg)
            w=r["windows"]["full"];self.assertFalse(w["candidates"][0]["eligible"])
            self.assertTrue(w["candidates"][1]["eligible"])
            self.assertEqual(w["rank_last_liquid"],["moving_support"])
            self.assertIn("1,1480", (out/"hotspot_trajectory.csv").read_text())
            self.assertEqual(ElementTree.parse(out/"hotspot_trajectory.vtp").getroot().tag,"VTKFile")
            self.assertTrue((out/"hot_000002.vtp").exists())
if __name__=="__main__":unittest.main()
