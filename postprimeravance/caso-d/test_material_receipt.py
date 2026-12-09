import copy
import hashlib
import tempfile
from pathlib import Path
import unittest
from material_receipt import validate

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        def ref(name,body):
            p=self.root/name;p.write_text(body);return {'path':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        chem=ref('chem.txt','synthetic chemistry fixture');raw=ref('raw.txt','synthetic original fixture')
        norm=ref('table.csv','T_K,rho_kg_m3,Cp_sensible_J_kgK,k_W_mK\n1200,1000,800,.33\n1600,1000,800,.33\n')
        kin=ref('kin.txt','synthetic kinetic fixture');a=ref('a.txt','synthetic curve A');b=ref('b.txt','synthetic curve B')
        phase={'equilibriumK':1500,'sitesM3':1e10,'barrierK':60,'growth':1e-6,'exponent':2,'latentJkg':200000,'capacity':.2,
               'growth_units':'m s^-1 K^-n','sites_units':'m^-3','barrier_units':'K','thermodynamic_source':raw,'kinetic_source':kin,'kinetic_method':'synthetic fixture'}
        melt=lambda i,curve:{'melt_id':i,'composition_id':'fixture','curve_source':curve,'chemistry_source':chem,'thermocouple_position_and_units':'synthetic xyz in m'}
        self.m={'schema':'D1-input-receipt-v1','dataset_kind':'synthetic_fixture','composition_id':'fixture','chemistry_wt_pct':{'C':3,'Si':2,'Mn':.5,'S':.1},
                'CE_definition':'synthetic fixture only','CE_wt_pct':3.7,'chemistry_source':chem,'operating_T_K':[1300,1550],
                'thermophysical':{'cp_basis':'sensible_only','latent_basis':'J_per_kg_transformed_mass','phase_basis':'mass_fraction_of_initial_metal','original_export':raw,
                                  'normalized_table':norm,'export_tool_version':'fixture','conversion_notes':'fixture'},
                'reactions':{'gamma':phase,'eutectic':{**phase,'equilibriumK':1400,'capacity':.8}},
                'melts':{'calibration':[melt('a',a)],'validation':[melt('b',b)]}}
    def tearDown(self):self.temp.cleanup()
    def test_valid_fixture_not_production(self):
        r=validate(self.root,self.m,True);self.assertFalse(r['production_ready'])
        with self.assertRaises(ValueError):validate(self.root,self.m)
    def test_hash_mismatch(self):
        (self.root/'raw.txt').write_text('changed')
        with self.assertRaises(ValueError):validate(self.root,self.m,True)
    def test_duplicate_melt_and_curve(self):
        for key in ('melt_id','curve_source'):
            m=copy.deepcopy(self.m);m['melts']['validation'][0][key]=m['melts']['calibration'][0][key]
            with self.assertRaises(ValueError):validate(self.root,m,True)
    def test_bad_basis(self):
        self.m['thermophysical']['cp_basis']='apparent_includes_latent'
        with self.assertRaises(ValueError):validate(self.root,self.m,True)
    def test_no_extrapolation(self):
        self.m['operating_T_K']=[1100,1550]
        with self.assertRaises(ValueError):validate(self.root,self.m,True)
    def test_bad_phase_capacity(self):
        self.m['reactions']['eutectic']['capacity']=.9
        with self.assertRaises(ValueError):validate(self.root,self.m,True)
    def test_redirect(self):
        (self.root/'link').symlink_to(self.root/'raw.txt')
        self.m['thermophysical']['original_export']['path']='link'
        with self.assertRaises(ValueError):validate(self.root,self.m,True)
if __name__=='__main__':unittest.main(verbosity=2)
