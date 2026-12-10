// Independent synthetic D-01/D-02/D-03 candidate; never linked into OpenFOAM.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using M=std::array<double,4>;
using S=std::array<M,2>;
struct Phase { double eq,sites,b,mu,n,L,F; };
using P=std::array<Phase,2>;
constexpr double sphere=4.1887902047863909846,cp=800,loss=4000;
const P base{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
void require(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
double frac(const Phase& p,const M& m,bool norm){return p.F*(-std::expm1(-sphere*m[3]/(norm?p.F:1)));}
double inc(const Phase& p,double f,double dY,bool norm){return (p.F-f)*(-std::expm1(-dY/(norm?p.F:1)));}
double nuclei(const Phase& p,double T){return T<p.eq?p.sites*std::exp(-p.b/(p.eq-T)):0;}
// Birth models: start impulse, midpoint impulse, uniform in radial advance.
// Constant birth per radial advance is a specific hypothesis, not universal.
M move(M m,double N,double a,int birth){
    require(N>=m[0]&&a>=0&&std::isfinite(a),"invalid population advance");
    const double d=N-m[0];
    const M old=m;
    m={N,old[1]+a*old[0],old[2]+2*a*old[1]+a*a*old[0],old[3]+3*a*old[2]+3*a*a*old[1]+a*a*a*old[0]};
    for(int j=1;j<=3;j++)m[j]+=d*std::pow(a,j)*(birth==0?1.:birth==1?std::pow(.5,j):1./(j+1));
    for(double x:m)require(std::isfinite(x)&&x>=0,"invalid moment");
    return m;
}
S advance(const P& p,const S& s,double T,double endT,double dt,bool norm,int birth,bool midpoint){
    S out=s;
    for(int j=0;j<2;j++){
        const auto& x=p[j];
        const double u=x.eq-(midpoint?(T+endT)*.5:T);
        if(u<=0||frac(x,s[j],norm)==x.F)continue;
        const double N=std::max(s[j][0],nuclei(x,midpoint?std::min(T,endT):T));
        // Account for nuclei already activated at the beginning of a step.
        M start=s[j];if(midpoint)start[0]=std::max(start[0],nuclei(x,T));
        const double a=x.mu*std::pow(u,x.n)*dt;
        if(birth==0&&!midpoint){ // preserve historical arithmetic order for baseline
            start[0]=N;out[j]={N,start[1]+a*N,start[2]+2*a*start[1]+a*a*N,start[3]+3*a*start[2]+3*a*a*start[1]+a*a*a*N};
        }else out[j]=move(start,N,a,birth);
    }
    return out;
}
double latent(const P& p,const S& s,bool norm){return p[0].L*frac(p[0],s[0],norm)+p[1].L*frac(p[1],s[1],norm);}
struct Mode{std::string name;bool norm;int birth;bool midpoint;};
const std::array<Mode,4> modes{{{"v1",false,0,false},{"norm",true,0,false},{"norm_birth",true,2,false},{"norm_midpoint",true,2,true}}};
struct Step{S state;double T,closure;};
Step step(const P& p,const S& s,double T,double dt,double q,const Mode& m){
    const double L0=latent(p,s,m.norm);
    auto eval=[&](double t){S a=advance(p,s,T,t,dt,m.norm,m.birth,m.midpoint);return Step{a,T+(q*dt+latent(p,a,m.norm)-L0)/cp,0};};
    Step a=eval(T);
    if(m.midpoint){
        double lo=T+q*dt/cp,hi=lo+(p[0].L*p[0].F+p[1].L*p[1].F-L0)/cp;
        require(lo>0&&hi>=lo,"invalid energy bracket");
        for(int k=0;k<44;k++){double mid=(lo+hi)*.5;a=eval(mid);if(a.T>mid)lo=mid;else hi=mid;}
        double mid=(lo+hi)*.5;a=eval(mid);require(std::abs(a.T-mid)<1e-8,"midpoint energy root");
    }
    a.closure=std::abs(cp*(a.T-T)-q*dt-latent(p,a.state,m.norm)+L0);
    require(a.closure<1e-6&&a.T>0&&std::isfinite(a.T),"step energy closure");
    for(int j=0;j<2;j++)require(frac(p[j],a.state[j],m.norm)>=frac(p[j],s[j],m.norm)&&a.state[j][0]>=s[j][0],"nonmonotone reaction");
    return a;
}
struct Event{double rise=0,start=0,end=0,Tmin=0,Tmax=0,rate=0;};
struct Run{std::array<Event,2> event{};double T=1510,closure=0;S state{};};
Run run(const P& p,const Mode& m,double dt,bool trace=false){
    Run r;Event e;int phase=-1;double prevRate=-loss/cp;
    auto close=[&](){if(phase>=0&&e.rise>r.event[phase].rise)r.event[phase]=e;phase=-1;e={};};
    if(trace)std::cout<<"mode,dt_s,t_s,T_K,fGamma,fEutectic,dTdt_backward_K_s,d2Tdt2_backward_K_s,latentGamma_Jkg,latentEutectic_Jkg\n";
    if(trace)std::cout<<m.name<<','<<dt<<",0,1510,0,0,,,,\n";
    for(int i=1;i<=int(std::round(100/dt));i++){
        auto a=step(p,r.state,r.T,dt,-loss,m);
        double qg=p[0].L*(frac(p[0],a.state[0],m.norm)-frac(p[0],r.state[0],m.norm));
        double qe=p[1].L*(frac(p[1],a.state[1],m.norm)-frac(p[1],r.state[1],m.norm));
        double rate=(a.T-r.T)/dt;
        if(a.T-r.T>1e-12){int j=qg>=qe?0:1;if(j!=phase){close();phase=j;e.start=(i-1)*dt;e.Tmin=r.T;}e.end=i*dt;e.Tmax=a.T;e.rise=e.Tmax-e.Tmin;e.rate=std::max(e.rate,rate);}else close();
        if(trace){std::cout<<m.name<<','<<dt<<','<<i*dt<<','<<a.T<<','<<frac(p[0],a.state[0],m.norm)<<','<<frac(p[1],a.state[1],m.norm)<<','<<rate<<',';if(i>=2)std::cout<<(rate-prevRate)/dt;std::cout<<','<<qg<<','<<qe<<'\n';}
        prevRate=rate;r.T=a.T;r.state=a.state;r.closure=std::max(r.closure,std::abs(cp*(r.T-1510)+loss*i*dt-latent(p,r.state,m.norm)));
    }
    close();require(r.closure<1e-5,"global energy closure");return r;
}
// Smooth fixed-population benchmark isolates integration order from activation switches.
double smooth(const Mode& m,double dt){
    S s{{M{1e10,1e6,100,.01},M{}}};double T=1480.;
    for(int i=0;i<int(std::round(.5/dt));i++){auto a=step(base,s,T,dt,-loss,m);T=a.T;s=a.state;}
    return T;
}
void tests(){
    for(const auto& p:base){M x{1,0,0,1e-10/sphere};require(std::abs(frac(p,x,true)/1e-10-1)<1e-8,"dilute normalization");require(std::abs(frac(p,x,false)/1e-10-p.F)<1e-8,"baseline slope");x[3]=1e4;require(frac(p,x,true)==p.F,"capacity saturation");
        double f=.3*p.F,dy=.2;require(std::abs(inc(p,f,dy,true)-(p.F-f)*(1-std::exp(-dy/p.F)))<1e-15,"increment hazard");
        // For unmixed history, incremental normalized hazard equals absolute formula.
        M a{1,0,0,.01},b=a;b[3]+=.002;require(std::abs(frac(p,b,true)-frac(p,a,true)-inc(p,frac(p,a,true),sphere*.002,true))<1e-15,"homogeneous equivalence");
        // Mixing preserves independently transported fraction; nonlinearity prevents reconstruction.
        M z{},mixed{.5,0,0,.005};double fm=.5*frac(p,a,true);require(frac(p,mixed,true)>fm&&inc(p,fm,0,true)==0&&frac(p,z,true)==0,"no fictitious mixing heat");}
    // Uniform nucleation/growth analytic: N(t)=Jt, Mj=J v^j t^(j+1)/(j+1).
    for(int n:{1,2,4,8}){M m{};for(int i=0;i<n;i++)m=move(m,2.*(i+1)/n,3./n,2);for(int j=0;j<4;j++)require(std::abs(m[j]-2*std::pow(3.,j)/(j+1))<1e-12,"uniform birth analytic");}
    const auto a=move(M{},2.,3.,0),b=move(M{},2.,3.,1),c=move(M{},2.,3.,2);
    require(a[3]==54&&b[3]==6.75&&c[3]==13.5,"birth moment exact comparison");
    // Above equilibrium no reaction for any candidate, even with mixing state.
    for(const auto& m:modes){auto a=step(base,S{},1510.,.02,-loss,m);require(latent(base,a.state,m.norm)==0&&std::abs(a.T-1509.9)<1e-12,"no latent above equilibrium");}
    // Closed energy and exact restart of serialized state in memory.
    S s{};double T=1480;for(int i=0;i<20;i++){auto a=step(base,s,T,.01,-loss,modes[3]);s=a.state;T=a.T;}
    auto x=step(base,s,T,.01,-loss,modes[3]),y=step(base,s,T,.01,-loss,modes[3]);require(x.T==y.T&&x.state==y.state,"deterministic restart state");
}
void emit(const std::string& label,const P& p,const Mode& m,double dt){auto r=run(p,m,dt);for(int j=0;j<2;j++){auto e=r.event[j];std::cout<<label<<','<<m.name<<','<<dt<<','<<(j?"eutectic":"gamma")<<','<<e.rise<<','<<e.start<<','<<e.end<<','<<e.Tmin<<','<<e.Tmax<<','<<e.rate<<','<<r.closure<<'\n';}}
int main(int argc,char** argv){std::cout<<std::setprecision(12);tests();std::string mode=argc>1?argv[1]:"campaign";
    if(mode=="trace"){require(argc==3,"trace mode index");int i=std::stoi(argv[2]);require(i>=0&&i<4,"mode index");run(base,modes[i],.005,true);return 0;}
    if(mode=="order"){double ref=smooth(modes[3],.0000625);std::cout<<"mode,dt_s,T_final_K,error_K\n";for(int i:{1,3})for(double dt:{.05,.025,.0125,.00625}){double T=smooth(modes[i],dt);std::cout<<modes[i].name<<','<<dt<<','<<T<<','<<std::abs(T-ref)<<'\n';}return 0;}
    require(mode=="campaign","unknown mode");std::cout<<"variant,mode,dt_s,phase,rise_K,start_s,end_s,Tmin_K,Tmax_K,max_dTdt_K_s,max_energy_residual_Jkg\n";
    for(const auto& m:modes)for(double dt:{.02,.01,.005,.0025})emit("baseline",base,m,dt);
    for(int j=0;j<2;j++)for(int k=0;k<3;k++)for(double x:{.5,2.}){P p=base;double* v=k==0?&p[j].sites:k==1?&p[j].b:&p[j].mu;*v*=x;std::string label=std::string(j?"eutectic_":"gamma_")+(k==0?"sitesM3":k==1?"barrierK":"growth")+(x<1?"_half":"_double");for(int i:{0,1})emit(label,p,modes[i],.005);}
}
