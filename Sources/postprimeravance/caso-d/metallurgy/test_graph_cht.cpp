#include "graphTransport.H"
#include <iostream>
#include <iomanip>
using namespace metallurgy;
constexpr double pi=3.14159265358979323846;
caseDFluid::Graph ring(int n,double speed){
    caseDFluid::Graph g;g.mass.assign(n,1./n);
    for(int i=0;i<n;i++)g.faces.push_back({std::size_t(i),std::size_t((i+1)%n),speed});
    return g;
}
double pulse(int n,double dt,bool rk){
    auto g=ring(n,.1);std::vector<caseDFluid::Vec> a(n);
    for(int i=0;i<n;i++)a[i][10]=1+.5*std::sin(2*pi*(i+.5)/n);
    auto x=a;int steps=int(std::round(10/dt));dt=10./steps;
    for(int j=0;j<steps;j++)x=rk?rkGraph(g,x,dt):caseDFluid::transport(g,x,dt);
    double e=0,s=0;for(int i=0;i<n;i++){e+=std::pow(x[i][10]-a[i][10],2)/n;s+=x[i][10]/n;}
    require(std::abs(s-1)<1e-11,"pulse conservation");return std::sqrt(e);
}
struct Study{std::array<double,3> probes;double energy,carbonError,graphite,primary,moldGain;};
Study cht(int n,double dt){
    auto p=synthetic();auto g=ring(n,.1);
    std::vector<MicroVector> x;std::vector<double> mold(n,1000);
    double H0=0;for(int i=0;i<n;i++){
        double T=1440+25*std::sin(2*pi*(i+.5)/n);x.push_back(pack(initial(p),p.cp*T));H0+=(p.cp*T+2*p.cp*mold[i])/n;
    }
    double energy=0,cerr=0;int steps=int(std::round(25/dt));dt=25./steps;
    for(int j=0;j<steps;j++){
        for(auto& v:x){auto s=unpack(v);double T=(v[15]+latent(p,s))/p.cp;v=pack(react(p,s,T,dt).state,v[15]);}
        x=rkGraph(g,x,dt);
        double E=0;
        for(int i=0;i<n;i++){
            auto s=unpack(x[i]);check(p,s);double T=(x[i][15]+latent(p,s))/p.cp;
            double q=dt*12*(T-mold[i]);x[i][15]-=q;mold[i]+=q/(2*p.cp);
            E+=(x[i][15]+2*p.cp*mold[i])/n;cerr=std::max(cerr,std::abs(carbon(s)-p.carbon0));
        }
        energy=std::max(energy,std::abs(E-H0));
    }
    Study s{{},energy,cerr,0,0,0};
    for(int i=0;i<n;i++){auto m=unpack(x[i]);s.graphite+=m.graphite/n;s.primary+=m.primary/n;s.moldGain+=2*p.cp*(mold[i]-1000)/n;}
    for(int j=0;j<3;j++){
        int k=(j+1)*n/4;double a=(x[k-1][15]+latent(p,unpack(x[k-1])))/p.cp,b=(x[k][15]+latent(p,unpack(x[k])))/p.cp;s.probes[j]=(a+b)/2;
    }
    require(energy<1e-6&&cerr<2e-11&&s.primary>0&&s.graphite>0&&s.moldGain>0,"CHT inventories/reactions");
    return s;
}
int main(){
    std::cout<<std::setprecision(12);
    double previous=1;
    for(int n:{32,64,128}){
        double a=pulse(n,.025,true),b=pulse(n,.025,false);
        require(a<b&&a<previous,"periodic pulse refinement");previous=a;
        auto r=cht(n,.025);
        std::cout<<"M3_SPACE "<<n<<" rk_rmse="<<a<<" implicit_rmse="<<b<<" energy_Jkg="<<r.energy<<" carbon="<<r.carbonError<<" graphite="<<r.graphite<<" mold_gain_Jkg="<<r.moldGain<<" probes="<<r.probes[0]<<","<<r.probes[1]<<","<<r.probes[2]<<"\n";
    }
    for(double dt:{.05,.025,.0125}){
        auto r=cht(64,dt);
        std::cout<<"M3_TIME "<<dt<<" energy_Jkg="<<r.energy<<" probes="<<r.probes[0]<<","<<r.probes[1]<<","<<r.probes[2]<<"\n";
    }
}
