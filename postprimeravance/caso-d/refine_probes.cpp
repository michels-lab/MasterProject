#include "populationKinetics.H"
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace caseDPopulation;
constexpr double cp=800., length=.01, area=1e-4, k=.33, end=100.;
const Parameters phases{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
struct Event {double rise=0,start=0,finish=0,g=0,e=0,cond=0;};
struct Detector {
    double previous=1510, previousTime=0; Event current{}, best{};
    void sample(double t,double T,double g,double e,double cond){
        if(T-previous>1e-10){
            if(current.rise==0)current.start=previousTime;
            current.rise+=T-previous;current.finish=t;current.g+=g;current.e+=e;current.cond+=cond;
            if(current.rise>best.rise)best=current;
        }else current=Event{};
        previous=T;previousTime=t;
    }
};
struct Probe {
    int a,b;double w;Detector native,sampled;double g=0,e=0,cond=0;
    Probe(int n,double x){const double z=x*n/length-.5;a=int(std::floor(z));b=int(std::ceil(z));w=z-a;if(a<0||b>=n)throw std::invalid_argument("unsupported probe");}
    double at(const std::vector<double>& v)const{return (1-w)*v[a]+w*v[b];}
};
void run(int n,double dt,bool on){
    const int steps=int(std::round(end/dt)),sample=int(std::round(.1/dt));
    if(n<2||steps<=0||sample<=0||std::abs(steps*dt-end)>1e-10||std::abs(sample*dt-.1)>1e-12)throw std::invalid_argument("grid or clock");
    const double v=area*length/n,G=k*area*n/length;
    const int N=2*n; std::vector<double> T(N,300),old(N),C(N,4000*v*cp),d(N),rhs(N),gam(n),eut(n),conduct(n);
    std::fill(T.begin(),T.begin()+n,1510);std::fill(C.begin(),C.begin()+n,1000*v*cp);
    std::vector<State> states(n); std::vector<std::array<double,2>> f(n);
    for(int i=0;i<N;i++)d[i]=C[i]/dt+G*((i==0||i==N-1)?1:2);
    // Constant tridiagonal factorization; diffusion is implicit and conservative.
    for(int i=1;i<N;i++)d[i]-=G*G/d[i-1];
    Probe p1(n,.0025),p2(n,.0075);std::array<Probe*,2> probes{{&p1,&p2}};
    double maxE=0,maxR=0;
    long double initial=0;for(int i=0;i<N;i++)initial+=C[i]*T[i];
    for(int s=1;s<=steps;s++){
        old=T;
        for(int i=0;i<n;i++){
            gam[i]=0;eut[i]=0;
            if(on){const auto next=advance(phases,states[i],T[i],dt);
                gam[i]=phases[0].latentJkg*(next.fraction[0]-f[i][0]);eut[i]=phases[1].latentJkg*(next.fraction[1]-f[i][1]);
                states[i]=next.state;f[i]=next.fraction;}
        }
        for(int i=0;i<N;i++)rhs[i]=C[i]*T[i]/dt+(i<n?1000*v*(gam[i]+eut[i])/dt:0);
        for(int i=1;i<N;i++)rhs[i]+=G*rhs[i-1]/d[i-1];
        T[N-1]=rhs[N-1]/d[N-1];for(int i=N-2;i>=0;i--)T[i]=(rhs[i]+G*T[i+1])/d[i];
        long double E=0;
        for(int i=0;i<N;i++){
            const double Q=G*((i?T[i-1]-T[i]:0)+(i<N-1?T[i+1]-T[i]:0));
            if(i<n)conduct[i]=Q*dt/(1000*v);
            const double R=C[i]*(T[i]-old[i])/dt-Q-(i<n?1000*v*(gam[i]+eut[i])/dt:0);
            maxR=std::max(maxR,std::abs(R));E+=C[i]*T[i];
            if(i<n)E-=1000*v*(phases[0].latentJkg*f[i][0]+phases[1].latentJkg*f[i][1]);
            if(!std::isfinite(T[i])||T[i]<=0)throw std::runtime_error("temperature invalid");
        }
        maxE=std::max(maxE,double(std::abs(E-initial)));
        for(auto* p:probes){const double g=p->at(gam),e=p->at(eut),c=p->at(conduct),t=p->at(T);
            p->native.sample(s*dt,t,g,e,c);p->g+=g;p->e+=e;p->cond+=c;
            if(s%sample==0){p->sampled.sample(s*dt,t,p->g,p->e,p->cond);p->g=p->e=p->cond=0;}}
    }
    if(maxE>1e-6||maxR>1e-6)throw std::runtime_error("energy closure failed");
    for(int j=0;j<2;j++)for(int mode=0;mode<2;mode++){
        auto* p=probes[j];const Event& e=mode?p->sampled.best:p->native.best;
        const double residual=cp*e.rise-e.g-e.e-e.cond;
        if(std::abs(residual)>1e-5||(!on&&e.rise>1e-8))throw std::runtime_error("event closure/control failed");
        std::cout<<n<<','<<dt<<','<<on<<','<<(j?.0075:.0025)<<','<<(mode?.1:dt)<<','<<e.rise<<','<<e.start<<','<<e.finish<<','<<e.g<<','<<e.e<<','<<e.cond<<','<<residual<<','<<maxE<<','<<maxR<<'\n';
    }
}
int main(){
    std::cout<<std::setprecision(12)<<"cells_per_region,dt_s,latent,x_m,sample_s,rise_K,start_s,end_s,gamma_Jkg,eutectic_Jkg,conduction_Jkg,event_residual_Jkg,max_global_residual_J,max_cell_residual_W\n";
    for(int n:{8,16,32})for(double dt:{.01,.005})run(n,dt,true);
    run(32,.0025,true);run(64,.0025,true);run(32,.005,false);
}
