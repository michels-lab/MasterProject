import unittest
from interval_energy_ledger import FIELDS,audit
def row():
    r=dict.fromkeys(FIELDS,0.)
    r.update(start_s=0.,end_s=.1,metal_delta_sensible_J=-8.,mold_delta_sensible_J=5.,
        metal_delta_kinetic_J=1.,metal_pressure_term_in_J=2.,metal_latent_in_J=3.,
        metal_external_out_J=2.,mold_external_out_J=2.,metal_interface_out_J=10.,mold_interface_out_J=-10.,
        mold_other_in_J=-3.)
    return r
class Ledger(unittest.TestCase):
    def test_closed(self):
        r=row();_,s=audit([r]);self.assertEqual(s['metrics']['combined']['max_interval_abs_J'],0)
        self.assertEqual(s['metrics']['metal']['max_interval_abs_J'],0)
        self.assertEqual(s['metrics']['mold']['max_interval_abs_J'],0)
    def test_cancellation(self):
        r=row();r['metal_interface_out_J']+=1;r['mold_interface_out_J']-=1
        _,s=audit([r]);self.assertEqual(s['metrics']['combined']['max_interval_abs_J'],0)
        self.assertEqual(s['metrics']['metal']['max_interval_abs_J'],1)
        self.assertEqual(s['metrics']['mold']['max_interval_abs_J'],1)
    def test_bad_clock_and_missing(self):
        r=row()
        with self.assertRaises(ValueError):audit([r,r])
        del r['metal_pressure_term_in_J']
        with self.assertRaises(ValueError):audit([r])
if __name__=='__main__':unittest.main(verbosity=2)
