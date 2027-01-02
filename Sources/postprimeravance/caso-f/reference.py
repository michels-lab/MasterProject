"""F1 reference: B14 rho(T), SI. Not a CFD or shrinkage solver."""
from bisect import bisect_right
import math
import json
import re
import hashlib
from pathlib import Path

def require(ok,msg):
    if not ok: raise ValueError(msg)

def git_blob(path):
    b=path.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

class Table:
    def __init__(self, rows):
        self.rows=tuple(tuple(map(float,r)) for r in rows)
        require(len(self.rows)>=2 and all(len(r)==2 and all(math.isfinite(x) and x>0 for x in r) for r in self.rows),'invalid positive table')
        self.x=tuple(r[0] for r in self.rows)
        require(all(a<b for a,b in zip(self.x,self.x[1:])),'temperature order')
    def segment(self,T):
        require(math.isfinite(T) and self.x[0]<=T<=self.x[-1],'temperature outside permitted table')
        i=min(bisect_right(self.x,T)-1,len(self.x)-2)
        return self.rows[i],self.rows[i+1]
    def value_slope(self,T):
        (a,u),(b,v)=self.segment(T)
        slope=(v-u)/(b-a)
        return u+slope*(T-a),slope

def load(root, diagnostic_extension=False):
    p=root/'Sources/postprimeravance/caso-f/b14_reference.json'
    m=json.loads(p.read_text())
    src=root/m['source_path']
    require(git_blob(src)==m['source_blob'],'historical material blob mismatch')
    require(git_blob(src.parents[1]/'fvModels')==m['fvModels_blob'],'historical phase source blob mismatch')
    strip=lambda s:re.sub(r'/\*.*?\*/|//[^\n]*','',s,flags=re.S)
    s=strip(src.read_text())
    require(re.search(r'equationOfState\s+icoTabulated\s*;',s),'wrong EOS')
    match=re.search(r'\brho\s*\{\s*values\s*\((.*?)\)\s*;',s,re.S)
    require(match is not None,'missing density table')
    pairs=[list(map(float,x.split())) for x in re.findall(r'\(([^()]+)\)',match[1])]
    require(pairs==m['rho_table'],'density table provenance mismatch')
    for name,key in [('Cp','Cp_JkgK'),('mu','mu_Pas'),('Pr','Pr')]:
        a=re.search(r'\b'+name+r'\s+([0-9.eE+-]+)\s*;',s)
        require(a and float(a[1])==m[key],'constant mismatch '+name)
    f=strip((src.parents[1]/'fvModels').read_text())
    b=re.search(r'\bbeta\s+([0-9.eE+-]+)\s*;',f)
    L=re.search(r'\bL\s+([0-9.eE+-]+)\s*;',f)
    require(b and float(b[1])==m['explicit_buoyancy_beta']==0,'duplicate buoyancy risk')
    require(L and float(L[1])==m['latent_Jkg'] and m['latent_in_sensible_enthalpy'] is False,'latent convention mismatch')
    rows=pairs if diagnostic_extension else [r for r in pairs if r[0]<=m['original_table_max_K']]
    return m,Table(rows)

def state(table,T,volume,cp):
    require(math.isfinite(volume) and volume>0 and math.isfinite(cp) and cp>0,'invalid volume/Cp')
    rho,drho=table.value_slope(T)
    return dict(T_K=T,rho_kg_m3=rho,beta_per_K=-drho/rho,volume_m3=volume,mass_kg=rho*volume,sensible_h_Jkg=cp*T)

def interval(table,T0,T1,volume,cp,dt):
    """Required signed mass flux for prescribed fixed V and T; no flow prediction.
    Positive means inward. For an impermeable rigid control volume this is a
    compatibility defect, NOT an allowed numerical mass source."""
    require(math.isfinite(dt) and dt>0,'invalid dt')
    a,b=[state(table,T,volume,cp) for T in (T0,T1)]
    dm=b['mass_kg']-a['mass_kg']
    m0=a['mass_kg']
    return dict(T0_K=T0,T1_K=T1,dt_s=dt,rho0_kg_m3=a['rho_kg_m3'],rho1_kg_m3=b['rho_kg_m3'],
        fixed_volume_required_inflow_kg=dm,required_inflow_kg_s=dm/dt,
        sealed_rigid_mass_defect_kg=dm,
        constant_mass_required_volume_m3=m0/b['rho_kg_m3'],
        constant_mass_delta_volume_m3=m0/b['rho_kg_m3']-volume,
        sensible_inventory_change_J=b['mass_kg']*b['sensible_h_Jkg']-m0*a['sensible_h_Jkg'])

def mass_residual(m0,m1,inward_face_mass):
    require(all(math.isfinite(x) for x in (m0,m1,*inward_face_mass)) and min(m0,m1)>=0,'invalid mass ledger')
    return m1-m0-math.fsum(inward_face_mass)
