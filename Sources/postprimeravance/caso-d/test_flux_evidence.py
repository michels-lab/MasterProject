import unittest
from flux_evidence import check_step, require_coupled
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
    def test_active_mixing_both_phases(self):
        a=from_moments(cohort(1e8,.0001)+cohort(2e8,.0001),1388.)
        b=from_moments(cohort(2e8,.0001)+cohort(1e8,.0001),1388.)
        dt=.005
        staged=[react(c,dt) for c in (a,b)]
        vectors=[list(c.moments+c.fractions) for c,q in staged]
        # Independent exact inverse for symmetric two-cell implicit transport.
        z=dt;den=1+2*z
        new=[[(1+z)*x/den+z*y/den for x,y in zip(*vectors)],
             [z*x/den+(1+z)*y/den for x,y in zip(*vectors)]]
        old=[list(c.moments+c.fractions) for c in (a,b)]
        r=check_step(old,new,[1388.]*2,[q/dt for c,q in staged],[1.,1.],self.faces,dt)
        self.assertGreater(r['gamma_reacted_kg'],0.)
        self.assertGreater(r['eutectic_reacted_kg'],0.)
        self.assertEqual(r['concurrent_two_phase_flux_kg_s'],1.)
        self.assertLess(r['scaled_cell_residual'],1e-14)
        with self.assertRaisesRegex(AssertionError,'cell transport residual'):
            check_step(old,vectors,[1388.]*2,[q/dt for c,q in staged],[1.,1.],self.faces,dt)
    def test_wrong_phase_partition_with_same_total_rejected(self):
        a=from_moments(cohort(1e8,.0001)+cohort(2e8,.0001),1388.)
        dt=.005;new,q=react(a,dt)
        old=[list(a.moments+a.fractions)];nxt=[list(new.moments+new.fractions)]
        from transport_reference import PHASES
        rates=[p.latent*(y-x)/dt for p,x,y in zip(PHASES,a.fractions,new.fractions)]
        self.assertGreater(abs(rates[0]-rates[1]),1e-5)
        r=check_step(old,nxt,[1388.],[q/dt],[1.],[],dt,[[rates[0]],[rates[1]]])
        self.assertLess(r['phase_latent_rate_error_J_kg_s'],1e-8)
        with self.assertRaisesRegex(AssertionError,'phase-specific latent source mismatch'):
            check_step(old,nxt,[1388.],[q/dt],[1.],[],dt,[[rates[1]],[rates[0]]])
    def test_concurrent_gate(self):
        m={'concurrent_two_phase_steps':0,'total_gamma_reacted_kg':1.,'total_eutectic_reacted_kg':1.}
        with self.assertRaisesRegex(AssertionError,'no simultaneous'):
            require_coupled(m)
        m['concurrent_two_phase_steps']=1
        require_coupled(m)
if __name__=='__main__':unittest.main(verbosity=2)
