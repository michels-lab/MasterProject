import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from thermal_probe_engine import Candidate,Study,write_points
from thermal_probe_native import RadiusMap,native_run,generate_candidates,relative_liquid,discover_states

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
    def test_explicit_grid_and_initial_support(self):
        cfg={"candidate_grid":{"min_xyz_m":[0,0,0],"max_xyz_m":[.02,0,0],"step_xyz_m":[.01,.01,.01]}}
        self.assertEqual([x.xyz for x in generate_candidates(cfg)],[(0,0,0),(.01,0,0),(.02,0,0)])
        with self.assertRaises(ValueError):generate_candidates({**cfg,"max_candidates":2})
        a=generate_candidates({"candidate_support":{"source":"initial_metal_cell_centres","spacing_m":.01}},[(.001,0,0),(.002,0,0),(.015,0,0)],[0,1,2])
        self.assertEqual(len(a),2)
    def test_cell_solid_fraction_is_not_liquid_fraction(self):
        from quickcup_hotspot_campaign import roundoff_stats
        stats=roundoff_stats()
        r=relative_liquid([.2,.9],[.8,.01],[0],"solid_volume_fraction_of_cell",stats,0)
        self.assertAlmostEqual(r[0],.75);self.assertEqual(r[1],0)
        with self.assertRaises(ValueError):relative_liquid([.9],[.8],[0],"solid_volume_fraction_of_cell",stats,0)
    def test_discover_exact_saved_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            case=Path(tmp)
            for t in ("0",".1",".2"):
                field(case/t/"metal/C","vector","0 1 0 0 0 0 0",[(0,0,0)])
            cfg={"discover_states":{"start_s":0,"end_s":.2,"step_s":.1}}
            r=discover_states(case,"metal",cfg,"per_state")
            self.assertEqual([x["label"] for x in r],["0",".1",".2"])
            with self.assertRaises(ValueError):discover_states(case,"metal",{"discover_states":{"start_s":0,"end_s":.3,"step_s":.1}},"per_state")
    def test_static_case_auto_states_and_support(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);case=root/"case";out=root/"out";mesh=case/"constant/polyMesh";mesh.mkdir(parents=True)
            for name in ("points","faces","owner","neighbour","boundary"):(mesh/name).write_text("fixture")
            field(case/"0/C","vector","0 1 0 0 0 0 0",[(0,0,0),(.01,0,0)])
            field(case/"0/V","scalar","0 3 0 0 0 0 0",[1,1])
            for t in (0,1,2):
                field(case/str(t)/"T","scalar","0 0 0 1 0 0 0",[1500-10*t,1490-5*t])
                field(case/str(t)/"liquid","scalar","0 0 0 0 0 0 0",[1-t/2,1-t/2])
            cfg=dict(phase_convention="liquid_fraction_in_metal",phase_basis="mass",mesh_mode="static",region="",
                temperature_field="T",phase_field="liquid",domain_convention="metal_only",
                max_mapping_distance_m=.003,geometry_label="0",
                discover_states=dict(start_s=0,end_s=2,step_s=1),
                candidate_support=dict(source="initial_metal_cell_centres",spacing_m=.005))
            r=native_run(case,out,cfg)
            self.assertEqual(r["candidate_count"],2)
            self.assertEqual(r["phase_basis"],"mass")
            self.assertTrue((out/"candidate_thermal_curves.csv").exists())
            self.assertTrue((out/"last_sampled_liquid.vtp").exists())
            self.assertEqual(r["last_liquid_snapshot"]["time_s"],1)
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
            frames=ElementTree.parse(out/"hot_region.pvd").findall("./Collection/DataSet")
            self.assertEqual([float(f.attrib["timestep"]) for f in frames],[0,1,2])
            self.assertTrue(all((out/f.attrib["file"]).exists() for f in frames))
if __name__=="__main__":unittest.main()
