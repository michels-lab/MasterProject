// Closed ring of flowing metal thermally coupled to a stationary mold.
// Prescribed balanced circulation, no momentum solve. Synthetic parameters only.
#include "fluidTransport.H"
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
using namespace caseDFluid;
namespace {
constexpr double cp=800., pi=3.14159265358979323846, length=.01, end=100.;
const Parameters base{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
void need(bool b,const char* m){if(!b)throw std::runtime_error(m);}
double T(const Parameters& p,const Vec& v){return (v[10]+latentInventory(p,v))/cp;}
struct State {std::vector<Vec> metal;std::vector<double> mold;};
struct Budget {double qg=0,qe=0,adv=0,cond=0,contact=0,res=0;};
struct ResultRow {double energy=0,local=0,interface=0,latent=0,maxRise=0;};
long double energy(const State& s,double m,double mm){
    long double e=0;
    for(auto& v:s.metal)e+=m*static_cast<long double>(v[10]);
    for(double t:s.mold)e+=mm*cp*static_cast<long double>(t);
    return e;
}
void solve(int n,double dt,bool active,bool flowing,std::ostream& out,const Parameters& p=base,const std::string& label=""){
    const double m=.001/n, mm=4*m, dx=length/n;
    const double q=flowing?.00001:0.; // kg/s, closed ring
    const double gm=.0000005/dx, gs=.0000005/dx;
    Graph g;g.mass.assign(n,m);
    for(int i=0;i<n;i++)g.faces.push_back({std::size_t(i),std::size_t((i+1)%n),q});
    // Nonuniform interfacial conductance deliberately exercises spatial migration.
    std::vector<double> gc(n);
    State s;s.metal.resize(n);s.mold.assign(n,300.);
    for(int i=0;i<n;i++){
        const double x=(i+.5)/n;
        gc[i]=.012/n*(1+.65*std::cos(2*pi*x));
        s.metal[i][10]=cp*(1510+2*std::sin(2*pi*x));
    }
    const auto E0=energy(s,m,mm);ResultRow r;
    std::vector<Budget> acc(n);
    const std::string id=label.empty()?std::to_string(n)+"_"+(active?"on":"off")+"_"+(flowing?"flow":"still"):label;
    auto emit=[&](double t){
        for(int i=0;i<n;i++){
            const auto& v=s.metal[i];auto& b=acc[i];
            out<<id<<','<<n<<','<<dt<<','<<int(active)<<','<<int(flowing)<<','<<t<<','<<i<<','<<(i+.5)*dx<<",0,0,"
               <<T(p,v)<<','<<s.mold[i]<<','<<v[8]<<','<<v[9]<<','<<b.qg<<','<<b.qe<<','<<b.adv<<','<<b.cond<<','<<b.contact<<','<<b.res<<'\n';
            b={};
        }
    };
    emit(0);
    const int steps=int(std::lround(end/dt)), stride=int(std::lround(.5/dt));
    need(stride>0&&std::abs(stride*dt-.5)<1e-12,"invalid sample clock");
    need(dt*(2*gm+*std::max_element(gc.begin(),gc.end()))/(m*cp)<.5,"metal explicit conduction stability");
    need(dt*(2*gs+*std::max_element(gc.begin(),gc.end()))/(mm*cp)<.5,"mold explicit conduction stability");
    for(int step=1;step<=steps;step++){
        auto old=s;auto reacted=old.metal;
        std::vector<double> qg(n),qe(n);
        if(active)for(int i=0;i<n;i++){
            const double heat=react(p,reacted[i],T(p,old.metal[i]),dt);
            qg[i]=m*p[0].latentJkg*(reacted[i][8]-old.metal[i][8]);
            qe[i]=m*p[1].latentJkg*(reacted[i][9]-old.metal[i][9]);
            r.latent=std::max(r.latent,std::abs(m*heat-qg[i]-qe[i]));
        }
        s.metal=transport(g,reacted,dt);
        std::vector<double> tm(n),adv(n);
        for(int i=0;i<n;i++)tm[i]=T(p,s.metal[i]);
        // Independent local sensible-energy ledger for the actual upwind flux.
        for(int i=0;i<n;i++)adv[i]=dt*q*cp*(tm[(i+n-1)%n]-tm[i]);
        for(int i=0;i<n;i++){
            const int l=(i+n-1)%n,j=(i+1)%n;
            const double cm=dt*gm*(tm[l]+tm[j]-2*tm[i]);
            const double cs=dt*gs*(old.mold[l]+old.mold[j]-2*old.mold[i]);
            const double contact=dt*gc[i]*(old.mold[i]-tm[i]);
            s.metal[i][10]+=(cm+contact)/m;
            s.mold[i]=old.mold[i]+(cs-contact)/(mm*cp);
            const double residual=m*cp*(T(p,s.metal[i])-T(p,old.metal[i]))-qg[i]-qe[i]-adv[i]-cm-contact;
            const double rm=mm*cp*(s.mold[i]-old.mold[i])-cs+contact;
            r.local=std::max(r.local,std::max(std::abs(residual),std::abs(rm)));
            r.interface=std::max(r.interface,std::abs(mm*cp*(s.mold[i]-old.mold[i])-cs+contact));
            auto& b=acc[i];b.qg+=qg[i];b.qe+=qe[i];b.adv+=adv[i];b.cond+=cm;b.contact+=contact;b.res+=residual;
            r.maxRise=std::max(r.maxRise,T(p,s.metal[i])-T(p,old.metal[i]));
            check(p,s.metal[i]);need(T(p,s.metal[i])>0&&s.mold[i]>0,"invalid T");
        }
        r.energy=std::max(r.energy,double(std::abs(energy(s,m,mm)-E0)));
        if(step%stride==0)emit(step*dt);
    }
    need(r.energy<1e-6&&r.local<1e-9&&r.latent<1e-10,"closed thermal budget failure");
    double fg=0,fe=0;for(auto& v:s.metal){fg+=v[8]/n;fe+=v[9]/n;}
    if(active)need(fg>.01&&fe>.01&&r.maxRise>0,"missing active transformation or thermal rise");
    else need(fg==0&&fe==0,"phase in disabled control");
    std::cout<<id<<','<<n<<','<<dt<<','<<r.energy<<','<<r.local<<','<<r.interface<<','<<r.latent<<','<<r.maxRise<<','<<fg<<','<<fe<<'\n';
}
}
int main(int argc,char** argv){
    need(argc==2||argc==3,"provide fresh CSV output and optional sensitivity mode");
    std::ofstream out(argv[1]);need(bool(out),"output open");
    out<<std::setprecision(17)<<"variant,cells,dt_s,latent_enabled,flow_enabled,time_s,cell,x_m,y_m,z_m,T_K,mold_T_K,fGamma,fEutectic,Qgamma_J,Qeutectic_J,Qadvection_J,Qconduction_J,Qcontact_J,Qresidual_J\n";
    std::cout<<std::setprecision(15)<<"variant,cells,dt_s,max_global_residual_J,max_local_residual_J,max_mold_residual_J,max_latent_residual_J,max_native_step_rise_K,final_gamma,final_eutectic\n";
    if(argc==2){
        for(int n:{8,16,32}){const double dt=.2/n;solve(n,dt,true,true,out);solve(n,dt,false,true,out);}
        solve(16,.0125,true,false,out);
    }else if(std::string(argv[2])=="refine"){
        // Separate spatial and temporal effects at the same physical coordinates.
        for(int n:{8,16,32,64})solve(n,.003125,true,true,out,base,"space_"+std::to_string(n));
        solve(16,.0125,true,true,out,base,"time_coarse");
        solve(16,.00625,true,true,out,base,"time_mid");
        solve(16,.0015625,true,true,out,base,"time_fine");
    }else{
        need(std::string(argv[2])=="sensitivity","unknown campaign mode");
        solve(16,.0125,true,true,out,base,"baseline");
        // One factor at a time, fixed synthetic CHT geometry and flow.
        // Keep latent heat and reaction capacity unchanged for attribution.
        for(int j=0;j<2;j++)for(int k=0;k<3;k++)for(double factor:{.5,2.}){
            Parameters p=base;double* v=k==0?&p[j].sitesM3:k==1?&p[j].barrierK:&p[j].growth;
            *v*=factor;
            const std::string label=std::string(j?"eutectic_":"gamma_")+(k==0?"sites":k==1?"barrier":"growth")+(factor<1?"_half":"_double");
            solve(16,.0125,true,true,out,p,label);
        }
    }
    need(bool(out),"output write failure");
}
