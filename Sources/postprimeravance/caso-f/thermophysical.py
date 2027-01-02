"""Positive piecewise-linear material laws and exact sensible enthalpy integral.
All tables share a valid interval; no extrapolation, no latent heat in Cp.
"""
import math
from reference import Table,require

class Material:
    def __init__(self,rho,cp,k,mu,Tref):
        self.rho,self.cp,self.k,self.mu=[Table(x) for x in (rho,cp,k,mu)]
        self.lo=max(t.x[0] for t in (self.rho,self.cp,self.k,self.mu))
        self.hi=min(t.x[-1] for t in (self.rho,self.cp,self.k,self.mu))
        require(self.lo<self.hi and self.lo<=Tref<=self.hi,'invalid common material range')
        self.Tref=Tref
    def h(self,T):
        require(math.isfinite(T) and self.lo<=T<=self.hi,'temperature outside material range')
        a,b=sorted((T,self.Tref))
        knots=[a]+[x for x in self.cp.x if a<x<b]+[b]
        integral=math.fsum((v-u)*(self.cp.value_slope(u)[0]+self.cp.value_slope(v)[0])/2 for u,v in zip(knots,knots[1:]))
        return integral if T>=self.Tref else -integral
    def temperature(self,h):
        require(math.isfinite(h) and self.h(self.lo)<=h<=self.h(self.hi),'enthalpy outside material range')
        a,b=self.lo,self.hi
        for _ in range(60):
            t=(a+b)/2
            if self.h(t)<h:a=t
            else:b=t
        return (a+b)/2
    def state(self,T):
        h=self.h(T)
        rho,drho=self.rho.value_slope(T)
        cp=self.cp.value_slope(T)[0];k=self.k.value_slope(T)[0];mu=self.mu.value_slope(T)[0]
        return dict(T_K=T,rho_kg_m3=rho,Cp_JkgK=cp,k_WmK=k,mu_Pas=mu,h_sensible_Jkg=h,
                    alpha_m2s=k/(rho*cp),Pr=mu*cp/k,beta_table_per_K=-drho/rho)
