#!/usr/bin/env python3
"""D5 candidate: conservative co-moving periodic FV transport, fixed rho/Cv.
Synthetic reference only; no OpenFOAM fluid integration or calibrated parameters.
"""
from dataclasses import dataclass
import math
import unittest

@dataclass(frozen=True)
class Phase:
    teq: float
    sites: float
    barrier: float
    growth: float
    exponent: float
    latent: float
    capacity: float

PHASES = (Phase(1500., 1e10, 60., 1e-6, 2., 200000., .2),
          Phase(1400., 1e10, 60., 1e-6, 2., 220000., .8))
CP = 800.
SPHERE = 4*math.pi/3

@dataclass(frozen=True)
class Cell:
    moments: tuple
    fractions: tuple
    enthalpy: float  # sensible - released latent, J/kg; arbitrary constant reference

    def temperature(self):
        return (self.enthalpy + sum(p.latent*f for p,f in zip(PHASES,self.fractions)))/CP


def validate(c):
    if len(c.moments)!=8 or len(c.fractions)!=2 or not math.isfinite(c.enthalpy):
        raise ValueError('invalid state shape or enthalpy')
    if not math.isfinite(c.temperature()) or c.temperature()<=0:
        raise ValueError('invalid absolute temperature')
    for i,p in enumerate(PHASES):
        f=c.fractions[i]; m=c.moments[4*i:4*i+4]
        if not math.isfinite(f) or not 0<=f<=p.capacity or any(not math.isfinite(x) or x<0 for x in m):
            raise ValueError('invalid fraction or moment')
        if m[0]>p.sites*(1+1e-12) or (m[0]==0 and any(m[1:])):
            raise ValueError('invalid nuclei inventory')
        # Product comparisons in log space avoid underflow at tiny positive moments.
        for j in (1,2):
            if m[j]>0 and (m[j-1]==0 or m[j+1]==0):
                # Subnormal M3 may round to zero; allow only if exact bound is below
                # half the smallest positive float, not an ordinary zero-state hole.
                if m[j+1]==0 and m[j-1]>0 and 2*math.log(m[j])-math.log(m[j-1])<math.log(math.ulp(0.0))-math.log(2):
                    continue
                raise ValueError('invalid moment support')
            if m[j]>0 and m[j-1]>0 and m[j+1]>0:
                lo=math.nextafter(m[j],0.)
                hi0=math.nextafter(m[j-1],math.inf); hi1=math.nextafter(m[j+1],math.inf)
                if lo>0 and 2*math.log(lo)>math.log(hi0)+math.log(hi1)+1e-10:
                    raise ValueError('unrealizable moment sequence')
    return c


def from_moments(m,T):
    f=tuple(p.capacity*(-math.expm1(-SPHERE*m[4*i+3])) for i,p in enumerate(PHASES))
    return validate(Cell(tuple(m),f,CP*T-sum(p.latent*x for p,x in zip(PHASES,f))))


def mix(a,b,w):
    if not math.isfinite(w) or not 0<=w<=1: raise ValueError('CFL outside [0,1]')
    def blend(x,y): return (1-w)*x+w*y
    return validate(Cell(tuple(blend(x,y) for x,y in zip(a.moments,b.moments)),
                         tuple(blend(x,y) for x,y in zip(a.fractions,b.fractions)),
                         blend(a.enthalpy,b.enthalpy)))


def advect_periodic(cells,cfl):
    if not cells or not math.isfinite(cfl) or abs(cfl)>1: raise ValueError('invalid periodic grid or CFL')
    for c in cells: validate(c)
    direction=1 if cfl>=0 else -1
    return [mix(c,cells[(i-direction)%len(cells)],abs(cfl)) for i,c in enumerate(cells)]


def react(c,dt,extraction=0.):
    validate(c)
    if not math.isfinite(dt) or dt<0 or not math.isfinite(extraction) or extraction<0:
        raise ValueError('invalid step or extraction')
    T=c.temperature(); m=list(c.moments); f=list(c.fractions)
    for i,p in enumerate(PHASES):
        dT=p.teq-T
        if dt==0 or dT<=0 or f[i]==p.capacity: continue
        n,a,b,z=m[4*i:4*i+4]
        n=max(n,p.sites*math.exp(-p.barrier/dT))
        dr=p.growth*dT**p.exponent*dt
        nxt=[n,a+dr*n,b+2*dr*a+dr*dr*n,z+3*dr*b+3*dr*dr*a+dr**3*n]
        # Independently advected transformed fraction; do not re-evaluate f from
        # mixed M3. Local reaction consumes remaining capacity via incremental hazard.
        f[i]=min(p.capacity,f[i]+(p.capacity-f[i])*(-math.expm1(-SPHERE*(nxt[3]-z))))
        m[4*i:4*i+4]=nxt
    result=validate(Cell(tuple(m),tuple(f),c.enthalpy-extraction*dt))
    latent=sum(p.latent*(y-x) for p,x,y in zip(PHASES,c.fractions,result.fractions))
    return result,latent


def inventory(cells):
    return [math.fsum(c.moments[j] for c in cells) for j in range(8)]+[math.fsum(c.fractions[j] for c in cells) for j in range(2)]+[math.fsum(c.enthalpy for c in cells)]


def cohort(n,r): return tuple(n*r**j for j in range(4))

class Tests(unittest.TestCase):
    def test_mixing_does_not_release_latent(self):
        a=from_moments(cohort(1e9,.001)+(0.,)*4,1510.)
        b=from_moments((0.,)*8,1510.)
        c=mix(a,b,.5)
        self.assertAlmostEqual(c.temperature(),1510.,places=10)
        naive=PHASES[0].capacity*(-math.expm1(-SPHERE*c.moments[3]))
        self.assertGreater(naive-c.fractions[0],.05)
        print('mixing false latent J/kg if recomputed:',(naive-c.fractions[0])*PHASES[0].latent)
        self.assertEqual(react(c,.1)[1],0.)

    def test_periodic_conservation_both_directions(self):
        states=[from_moments(cohort(1e8+i*1e7,.0005+i*.00001)+(0.,)*4,1490.+i) for i in range(24)]
        before=inventory(states)
        for cfl in (.6,-.6):
            for _ in range(40): states=advect_periodic(states,cfl)
            for a,b in zip(before,inventory(states)):
                self.assertTrue(math.isclose(a,b,rel_tol=2e-13,abs_tol=1e-12))
        self.assertEqual(advect_periodic(states,0),states)

    def test_cfl_one_exact_shift(self):
        a=[from_moments((0.,)*8,T) for T in (1300.,1400.,1500.)]
        self.assertEqual(advect_periodic(a,1),[a[-1],*a[:-1]])
        self.assertEqual(advect_periodic(a,-1),[*a[1:],a[0]])

    def test_homogeneous_kinetics_equivalence(self):
        c=from_moments((0.,)*8,1510.)
        for _ in range(20000):
            old=c;c,L=react(c,.005,4000.)
            for i,p in enumerate(PHASES):
                expected=p.capacity*(-math.expm1(-SPHERE*c.moments[4*i+3]))
                self.assertAlmostEqual(c.fractions[i],expected,places=12)
            self.assertAlmostEqual(CP*(c.temperature()-old.temperature()),L-20.,places=7)
        self.assertAlmostEqual(c.fractions[0],.2,places=8)
        self.assertAlmostEqual(c.fractions[1],.8,places=8)

    def test_mixed_reaction_energy(self):
        a=from_moments(cohort(1e9,.0004)+(0.,)*4,1470.)
        b=from_moments((0.,)*8,1470.)
        c=mix(a,b,.5);new,L=react(c,.01)
        self.assertGreater(L,0.)
        self.assertEqual(new.enthalpy,c.enthalpy)
        self.assertAlmostEqual(CP*(new.temperature()-c.temperature()),L,places=8)

    def test_advection_reaction_global_energy(self):
        cells=[from_moments((0.,)*8,1490.+i) for i in range(16)]
        E=inventory(cells)[-1]
        for _ in range(200):
            cells=[react(c,.01,1000.)[0] for c in advect_periodic(cells,.25)]
        self.assertAlmostEqual(inventory(cells)[-1],E-16*200*.01*1000.,places=6)

    def test_reject_bad_inputs(self):
        c=from_moments((0.,)*8,1500.)
        for x in (1.01,-1.01,float('nan')):
            with self.assertRaises(ValueError):advect_periodic([c],x)
        with self.assertRaises(ValueError):react(c,-1)
        with self.assertRaises(ValueError):validate(Cell((1.,2.,1.,1.)+(0.,)*4,(0.,0.),1e6))
        with self.assertRaises(ValueError):validate(Cell((0.,)*8,(.21,0.),1e6))

if __name__=='__main__': unittest.main(verbosity=2)
