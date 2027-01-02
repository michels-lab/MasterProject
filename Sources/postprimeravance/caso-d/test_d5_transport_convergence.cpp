// Independent analytic convergence reference for D5's closed fixed-density
// upwind transport; separates time integration from spatial diffusion.
// No OpenFOAM, no material calibration or solver-physics changes.
#include "fluidTransport.H"
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <vector>
using namespace caseDFluid;
const Parameters p{{{1500,1e10,60,1e-6,2,200000,.2},{1400,1e10,60,1e-6,2,220000,.8}}};
constexpr double PI=3.14159265358979323846,T=1510.,CP=800.,END=.5;
constexpr double baseline=.1,amp=.05;

Vec state(double f)
{
    // Convex mixtures of two parcel populations with same particle radius.
    // Their transported phase inventory is independent of mixed M3.
    Vec v{};const double n=1e9*(f/baseline),radius=.0004;
    for(int k=0;k<4;k++)v[k]=n*std::pow(radius,k);
    v[8]=f;v[10]=CP*T-latentInventory(p,v);return v;
}
struct Metrics {double semi,continuum,phaseMassError,enthalpyError,maxTError;};
Metrics run(int n,int steps)
{
    Graph g;g.mass.assign(n,1./n);
    for(int i=0;i<n;i++)g.faces.push_back({std::size_t(i),std::size_t((i+1)%n),1.});
    std::vector<Vec> a;std::vector<double> temp(n,T);
    for(int i=0;i<n;i++)a.push_back(state(baseline+amp*std::sin(2*PI*(i+.5)/n)));
    auto total=[&](const std::vector<Vec>& x,int k){long double z=0;for(int i=0;i<n;i++)z+=static_cast<long double>(g.mass[i])*x[i][k];return z;};
    const auto phase0=total(a,8),H0=total(a,10);
    const double dt=END/steps;
    double maxTemp=0;
    for(int k=0;k<steps;k++)
    {
        const auto b=step(p,g,a,temp,dt);
        for(double q:b.heatJkg)assert(q==0.);
        a=b.cells;
        for(const auto& v:a)maxTemp=std::max(maxTemp,std::abs((v[10]+latentInventory(p,v))/CP-T));
    }
    double eSemi=0,eCont=0;
    const double theta=2*PI/n;
    for(int i=0;i<n;i++)
    {
        const double x=(i+.5)/n;
        // Exact semidiscrete solution of d f_i/dt=n*(f_{i-1}-f_i).
        const double exactSemi=baseline+amp*std::exp(n*(std::cos(theta)-1)*END)*
                  std::sin(2*PI*x-n*std::sin(theta)*END);
        const double exactCont=baseline+amp*std::sin(2*PI*(x-END));
        eSemi+=std::pow(a[i][8]-exactSemi,2)/n;
        eCont+=std::pow(a[i][8]-exactCont,2)/n;
    }
    const Metrics m{std::sqrt(eSemi),std::sqrt(eCont),double(std::abs(total(a,8)-phase0)),
                    double(std::abs(total(a,10)-H0)),maxTemp};
    assert(m.phaseMassError<1e-11 && m.enthalpyError<1e-5 && m.maxTError<1e-7);
    return m;
}
int main()
{
    std::cout<<std::setprecision(15)
       <<"study,cells,steps,dt_s,cfl,rmse_vs_semidiscrete,rmse_vs_continuum,phase_mass_error,enthalpy_error_J,max_T_error_K,observed_order\n";
    double previous=0;
    auto report=[&](const char* study,int n,int steps,bool temporal)
    {
        auto m=run(n,steps);const double e=temporal?m.semi:m.continuum;
        const double order=previous>0?std::log(previous/e)/std::log(2.):0.;
        if(previous>0){assert(e<previous);assert(order>.65&&order<1.2);}
        previous=e;
        std::cout<<study<<','<<n<<','<<steps<<','<<END/steps<<','<<END*n/steps<<','
          <<m.semi<<','<<m.continuum<<','<<m.phaseMassError<<','<<m.enthalpyError<<','<<m.maxTError<<','<<order<<'\n';
    };
    // Same finite-volume mesh: error against its analytic semidiscrete ODE.
    for(int steps:{32,64,128,256})report("time_fixed_mesh",32,steps,true);
    // Simultaneous mesh/time refinement at fixed CFL; compare continuum wave.
    previous=0;
    for(int n:{16,32,64,128})report("space_time_fixed_cfl",n,n,false);
}
