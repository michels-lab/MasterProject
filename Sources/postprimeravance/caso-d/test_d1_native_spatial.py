import unittest
import tempfile
from pathlib import Path
from d1_native_spatial import validate_state,derivatives,run
from quickcup_hotspot import digest

def field(path,kind,dim,values):
    path.parent.mkdir(parents=True,exist_ok=True)
    payload=' '.join('('+ ' '.join(map(str,v))+')' if kind=='vector' else str(v) for v in values)
    path.write_text('FoamFile { format ascii; class vol'+kind.title()+'Field; }\ndimensions ['+' '.join(map(str,dim))+'];\ninternalField nonuniform List<'+kind+'> '+str(len(values))+' ('+payload+');\n')
class NativeSpatial(unittest.TestCase):
    def test_phase_sum_and_bad_partition(self):
        validate_state([1400],[.1],[.2],[.7],[2.],[3.],[5.],(.2,.8))
        with self.assertRaisesRegex(ValueError,'phase heat identity'):
            validate_state([1400],[.1],[.2],[.7],[2.],[3.],[6.],(.2,.8))
        with self.assertRaisesRegex(ValueError,'mass fraction identity'):
            validate_state([1400],[.1],[.2],[.8],[2.],[3.],[5.],(.2,.8))
    def test_nonuniform_clock(self):
        rate,second=derivatives([9.],[4.],[2.],3.,1.,0.)
        self.assertEqual(rate,[2.5]);self.assertAlmostEqual(second[0],1./3)
    def test_native_fixture_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);case=root/'case';out=root/'result'
            mesh=case/'constant/metal/polyMesh';mesh.mkdir(parents=True)
            for name in ('points','faces','owner','neighbour','boundary'):(mesh/name).write_text('synthetic static provenance')
            zero=(0,)*7;td=(0,0,0,1,0,0,0);rate=(0,2,-3,0,0,0,0)
            for label,T in [('0',[1400.,1401.]),('1',[1403.,1399.]),('3',[1405.,1398.])]:
                p=case/label/'metal'
                field(p/'T','scalar',td,T)
                for name,dim,values in [('fGamma',zero,[.1,.1]),('fEutectic',zero,[.2,.2]),('alpha1',zero,[.7,.7]),
                    ('gammaLatentRate',rate,[2.,1.]),('eutecticLatentRate',rate,[3.,1.]),('latentRate',rate,[5.,2.])]:
                    field(p/('recalescence:'+name),'scalar',dim,values)
            geo=case/'0/metal'
            field(geo/'C','vector',(0,1,0,0,0,0,0),[(.001,0,0),(.003,0,0)])
            field(geo/'V','scalar',(0,3,0,0,0,0,0),[1e-9,2e-9])
            cfg=dict(mesh_mode='static',domain_convention='metal_only',phase_basis='mass',phase_convention='liquid_fraction_in_metal',
                model_name='recalescence',region='metal',phase_field='recalescence:alpha1',temperature_field='T',phase_capacities=[.2,.8],
                geometry_label='0',max_mapping_distance_m=.0001,candidates=[dict(id='A',xyz_m=[.001,0,0]),dict(id='B',xyz_m=[.003,0,0])],
                states=[dict(label=t,time_s=float(t),cells=2) for t in ('0','1','3')],vtk_stride=1)
            before=digest(case/'1/metal/T');r=run(case,out,cfg)
            self.assertEqual(r['d1_source_snapshot_count'],3)
            self.assertEqual(r['d1_cells_with_positive_saved_intervals'],1)
            self.assertTrue((out/'d1_extrema_trajectory.csv').is_file())
            self.assertTrue((out/'d1_source_series.pvd').is_file())
            self.assertEqual(before,digest(case/'1/metal/T'))
            self.assertFalse(r['physical_validation'])
if __name__=='__main__':unittest.main(verbosity=2)
