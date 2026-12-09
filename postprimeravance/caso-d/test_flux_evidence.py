import unittest
from flux_evidence import check_step
from transport_reference import cohort, from_moments, react

class TestFluxEvidence(unittest.TestCase):
    def setUp(self):
        a=from_moments(cohort(1e9,.001)+(0.,)*4,1510.)
        b=from_moments((0.,)*8,1510.)
        self.old=[list(a.moments+a.fractions),list(b.moments+b.fractions)]
        # two parallel counterflow faces, equal mass, dt=0.1, q=1:
        # exact inverse of [1.1 -0.1; -0.1 1.1].
        self.new=[[11*x/12 for x in self.old[0]],[x/12 for x in self.old[0]]]
        self.faces=[(0,1,1.),(1,0,1.)]
    def test_flux_used_in_energy(self):
        r=check_step(self.old,self.new,[1510.]*2,[0.]*2,[1.,1.],self.faces,.1)
        self.assertLess(r['scaled_cell_residual'],1e-14)
    def test_global_conservation_not_enough(self):
        # unchanged fields conserve global mass but do not solve the flux equation.
        with self.assertRaisesRegex(AssertionError,'cell transport residual'):
            check_step(self.old,self.old,[1510.]*2,[0.]*2,[1.,1.],self.faces,.1)
    def test_wrong_final_phi_rejected(self):
        with self.assertRaisesRegex(AssertionError,'cell transport residual'):
            check_step(self.old,self.new,[1510.]*2,[0.]*2,[1.,1.],[(0,1,2.),(1,0,2.)],.1)
    def test_reaction_source_not_mixing(self):
        with self.assertRaisesRegex(AssertionError,'latent source mismatch'):
            check_step(self.old,self.new,[1510.]*2,[1.,0.],[1.,1.],self.faces,.1)
    def test_nonconservative_flux(self):
        with self.assertRaisesRegex(AssertionError,'continuity'):
            check_step(self.old,self.new,[1510.]*2,[0.]*2,[1.,1.],[(0,1,1.)],.1)
    def test_reaction_without_flow(self):
        c=from_moments((0.,)*8,1480.)
        new,q=react(c,.1)
        r=check_step([list(c.moments+c.fractions)],[list(new.moments+new.fractions)],[1480.],[q/.1],[1.],[],.1)
        self.assertEqual(r['scaled_cell_residual'],0.)
if __name__=='__main__':unittest.main(verbosity=2)
