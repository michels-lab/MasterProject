import math
import unittest
from fs_c08_pressure_reference import pressure_projection,feeding,startup,closed_cell_pressure

class PressureReferenceTests(unittest.TestCase):
    def test_feeding_pressure_convergence_and_replay(self):
        for graded in (False,True):
            for gamma,rs in ((.5,3.),(-.5,3.),(.5,1.5)):
                rows=[feeding(n,graded,gamma,rs) for n in (8,16,32,64)]
                for r in rows:
                    self.assertLess(r["max_flux_error_kg_s"],1e-12)
                    self.assertLess(r["max_volume_defect"],1e-12)
                    self.assertLess(abs(r["mass_balance_kg"]),1e-13)
                for a,b in zip(rows,rows[1:]):
                    order=math.log2(a["pressure_RMSE_Pa"]/b["pressure_RMSE_Pa"])
                    self.assertGreater(order,1.75)
                    self.assertLess(order,2.25)
                self.assertEqual(rows[0]["feed_kg"]>0,gamma*(1/rs-.5)<0)
        self.assertEqual(feeding(16,gamma=0)["pressure_RMSE_Pa"],0)
    def test_variable_density_row_scaled_manufactured_pressure(self):
        # Prescribe a manufactured pressure, construct RHS from independent signed
        # phase transfers. Incorrect shared/interpolated row density cannot pass.
        p=[-6.,3.,-2.];faces=[0.,.1,.5,1.];A=.7;dt=.03
        rl=[2.,3.,5.];rg=[.1,.3,.2];s=[.01,0.,.02]
        cl=[0.,.4,.2,.5];cg=[0.,.07,.11,.03]
        def flux(c):return [0.,c[1]*(p[0]-p[1]),c[2]*(p[1]-p[2]),c[3]*p[2]]
        fl,fg=flux(cl),flux(cg)
        r=[dt/A/(faces[i+1]-faces[i])*((fl[i+1]-fl[i])/rl[i]+(fg[i+1]-fg[i])/rg[i])+s[i]*p[i] for i in range(3)]
        q=pressure_projection(faces,A,dt,rl,rg,s,r,cl,cg)
        for a,b in zip(p,q["dp_Pa"]):self.assertAlmostEqual(a,b,places=12)
        self.assertLess(q["max_linear_volume_residual"],1e-14)
        self.assertLess(abs(q["liquid_mass_balance_kg"]),1e-14)
        self.assertLess(abs(q["gas_mass_balance_kg"]),1e-14)
    def test_startup_exponents(self):
        for mode,ratio in (("fixed_increment",4),("continuous_rate",2)):
            a=startup(.01,mode,0);b=startup(.005,mode,0)
            self.assertAlmostEqual(b["dp_Pa"]/a["dp_Pa"],ratio)
        # Finite compliance regularizes the asymptote without changing forcing.
        a=startup(1e-6,"fixed_increment",1e-6)
        self.assertAlmostEqual(a["dp_Pa"],-10,places=4)
    def test_pressure_only_closure_not_fictitious_gas(self):
        self.assertEqual(closed_cell_pressure(2,0,0,2,3,1,1e5,0,1,1e7)["status"],"PRESSURE_INDETERMINATE")
        self.assertEqual(closed_cell_pressure(1.8,0,0,2,3,1,1e5,0,1,1e7)["status"],"NO_PRESSURE_ONLY_CLOSURE")
        g=closed_cell_pressure(1.8,0,.05,2,3,1,1e5,0,1,1e7)
        self.assertAlmostEqual(g["pressure_Pa"],50000,places=7)
        m=closed_cell_pressure(2.0002,0,0,2,3,1,1e5,1e8,1,1e7)
        self.assertAlmostEqual(m["pressure_Pa"],1e5+1e8*math.log(1.0001),places=6)
        self.assertLess(abs(m["volume_residual"]),1e-14)
        self.assertEqual(closed_cell_pressure(1.8,0,.05,2,3,1,1e5,0,60000,1e7)["status"],"NO_ROOT_IN_POSITIVE_PRESSURE_BRACKET")
    def test_disconnected_pressure_gauge_not_regularized(self):
        # Closed connected pocket: a compatible source produces a gradient.
        q=pressure_projection([0,1,2,3],1,1,[1]*3,[1]*3,[0]*3,[.2,-.2,.1],[0,1,0,1],[0]*4)
        self.assertEqual(q["dp_Pa"],[0,-.2,.1])
        self.assertEqual(q["floating_reference_cells"],[0])
        self.assertLess(q["max_linear_volume_residual"],1e-15)
        # Incompatible total volume remains visible at the gauge equation.
        q=pressure_projection([0,1,2,3],1,1,[1]*3,[1]*3,[0]*3,[.3,-.2,.1],[0,1,0,1],[0]*4)
        self.assertAlmostEqual(q["max_original_gauge_row_residual"],.1)
        q=pressure_projection([0,1,2],1,1,[1,1],[1,1],[0,0],[.02,.1],[0,0,1],[0,0,0])
        self.assertEqual(q["dp_Pa"],[0,.1])
        self.assertEqual(q["isolated_gauge_cells"],[0])
        self.assertEqual(q["volume_residual"],[.02,0.])
        self.assertEqual(q["max_unresolved_isolated_volume"],.02)
        q=pressure_projection([0,1,2],1,1,[1,1],[1,1],[1,0],[.2,.1],[0,0,1],[0,0,0])
        self.assertEqual(q["dp_Pa"],[.2,.1])
if __name__=="__main__":unittest.main()
