"""Implicit two-node junction/stem model; SI units. No hardware calibration.
Cj,Cs J/K; Gm,Ga,Gb W/K. Boundary metal and ambient held at interval endpoint."""
import math
def step(Tj,Ts,Tm,Ta,dt,Cj,Cs,Gm,Ga,Gb):
    if not all(map(math.isfinite,(Tj,Ts,Tm,Ta,dt,Cj,Cs,Gm,Ga,Gb))) or min(Tj,Ts,Tm,Ta,dt,Cj,Cs)<=0 or min(Gm,Ga,Gb)<0:raise ValueError('invalid sensor state')
    a=Cj/dt+Gm+Ga;b=Cs/dt+Ga+Gb
    x=Cj/dt*Tj+Gm*Tm;y=Cs/dt*Ts+Gb*Ta
    det=a*b-Ga*Ga
    j=(b*x+Ga*y)/det;s=(a*y+Ga*x)/det
    qmetal=dt*Gm*(Tm-j);qambient=dt*Gb*(Ta-s);qaxial=dt*Ga*(j-s)
    return dict(junction_K=j,stem_K=s,metal_in_J=qmetal,ambient_in_J=qambient,axial_J=qaxial,
        residual_J=math.fsum([Cj*(j-Tj),Cs*(s-Ts),-qmetal,-qambient]))
