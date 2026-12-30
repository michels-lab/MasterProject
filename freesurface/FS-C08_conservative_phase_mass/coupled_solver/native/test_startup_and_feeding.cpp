#include "FS_C08_StartupVolumeSplit.H"
#include "FS_C08_DiscreteVolumeBudget.H"
#include <cassert>
#include <cmath>
#include <iostream>
#include <limits>
#include <vector>
using Foam::fsC08::StartupVolumeSplit;
using Foam::fsC08::startupVolumeSplit;
using Foam::fsC08::DiscreteVolumeBudget;
using Foam::fsC08::discreteVolumeBudget;

static bool close(double a,double b,double eps=2e-13)
{
    return std::abs(a-b)<=eps;
}
static double sum(const StartupVolumeSplit<double>& s)
{
    return s.geometry+s.pressure+s.thermal+s.conversion+s.reference;
}
// Independent manufactured 1D bar: stationary solid, no moving mesh,
// constant A, intrinsic rho and prescribed Gamma. Units are SI test
// values only, not a cast-iron material. div(u)=Gamma*(1/rho_s-1/rho_l),
// u(0)=0, u(x)=S*x. Positive Gamma and rho_s>rho_l require inward feed
// at the open x=L face. Solve face mass balances independently of helper.
static void bar(const std::vector<double>& faces,double gamma,double rhoS)
{
    const double A=0.03, rhoL=2., dt=0.01, S=gamma*(1/rhoS-1/rhoL);
    const double ml0=0.6*rhoL, ms0=0.4*rhoS;
    double totalStorage=0, signedFeed=0;
    for (std::size_t j=1;j<faces.size();++j)
    {
        const double V=A*(faces[j]-faces[j-1]);
        const double left=rhoL*A*S*faces[j-1], right=rhoL*A*S*faces[j];
        const double Atransport=dt*(left-right)/V, G=gamma*dt;
        const double ml=ml0+Atransport-G, ms=ms0+G;
        assert(ml>=0 && ms>=0);
        // Analytic feeding admits exactly unchanged total occupied volume.
        assert(close(ml/rhoL+ms/rhoS,1.));
        DiscreteVolumeBudget<double> b{};
        assert(discreteVolumeBudget(ml0,ms0,ml,ms,rhoL,rhoS,rhoL,rhoS,Atransport,G,b));
        assert(close(b.transport,-b.conversion));
        assert(close(b.newVolume-b.oldVolume,0.));
        assert(close(b.residual,0.) && close(b.liquidMassResidual,0.) && close(b.solidMassResidual,0.));
        totalStorage+=V*(ml+ms-ml0-ms0);
        signedFeed+=dt*(left-right);
        // Negative control: no feeding fails the occupied-volume target.
        if (S!=0.)
            assert(!close((ml0-G)/rhoL+(ms0+G)/rhoS,1.,1e-9));
    }
    const double length=faces.back();
    assert(close(signedFeed,-dt*rhoL*A*S*length));
    assert(close(totalStorage,signedFeed));
    if (S<0.) assert(signedFeed>0.);
    if (S>0.) assert(signedFeed<0.);
}
int main()
{
    StartupVolumeSplit<double> s{};
    const double ml=0.8, ms=0.6, rL=2., rS=3., p0=1e5, K=1e8, p=2e5;
    const double oldV=ml/rL+ms/rS, f=0.7;
    const double ratio=std::exp((p-p0)/K);
    const double rl=2.2*ratio, rs=3.1*ratio, eq=1./((1-f)/rl+f/rs);
    assert(startupVolumeSplit(ml,ms,rL,rS,rl,rs,eq,oldV,p0,p,K,true,s));
    assert(close(s.total,(ml+ms)/eq-oldV) && close(sum(s),s.total));
    assert(s.pressure<0 && s.thermal<0 && s.conversion<0 && s.reference==0.);
    // Old geometry mismatch, cold compression alone, thermal-only and phase-only.
    assert(startupVolumeSplit(ml,ms,rL,rS,rL,rS,(ml+ms)/oldV,oldV-0.01,p0,p0,0.,true,s));
    assert(close(s.geometry,0.01) && close(sum(s),s.total) && close(s.conversion,0.));
    assert(startupVolumeSplit(ml,ms,rL,rS,rL*ratio,rS*ratio,(ml+ms)*ratio/oldV,oldV,p0,p,K,true,s));
    assert(s.pressure<0 && close(s.thermal,0.) && close(s.conversion,0.) && close(sum(s),s.total));
    assert(startupVolumeSplit(ml,ms,rL,rS,rl,rs,(ml+ms)/(ml/rl+ms/rs),oldV,p0,p0,0.,true,s));
    assert(s.thermal<0 && close(s.pressure,0.) && close(s.conversion,0.) && close(sum(s),s.total));
    assert(startupVolumeSplit(ml,ms,rL,rS,rL,rS,1./((1-f)/rL+f/rS),oldV,p0,p0,0.,true,s));
    assert(s.conversion<0 && close(s.thermal,0.) && close(s.pressure,0.) && close(sum(s),s.total));
    // A fully evacuated row must not be reported as measured thermal change.
    assert(startupVolumeSplit(1.,0.,2.,3.,2.,3.,4.,0.5,p0,p,K,false,s));
    assert(close(s.reference,-0.25) && s.pressure==0. && s.thermal==0. && s.conversion==0.);
    assert(startupVolumeSplit(0.,0.,2.,3.,2.,3.,4.,0.,p0,p,K,true,s));
    assert(close(sum(s),0.) && s.reference==0.);
    const double nan=std::numeric_limits<double>::quiet_NaN();
    assert(!startupVolumeSplit(nan,0.,2.,3.,2.,3.,4.,0.,p0,p,K,true,s));
    assert(!startupVolumeSplit(1.,0.,0.,3.,2.,3.,4.,0.5,p0,p,K,true,s));
    assert(!startupVolumeSplit(1.,0.,2.,3.,2.,3.,4.,1.1,p0,p,K,true,s));
    assert(!startupVolumeSplit(1.,0.,2.,3.,2.,3.,4.,0.5,p0,0.,K,true,s));
    assert(!startupVolumeSplit(1.,0.,2.,3.,2.,3.,4.,0.5,p0,p,-K,true,s));
    // Exact manufactured solution on uniform and deliberately irregular
    // partitions. Include contraction, melting, expansion and zero source.
    for (const auto& faces: {std::vector<double>{0.,1.},
         std::vector<double>{0.,0.25,0.5,0.75,1.},
         std::vector<double>{0.,0.01,0.2,0.8,1.}})
    {
        bar(faces,0.5,3.);
        bar(faces,-0.5,3.);
        bar(faces,0.5,1.5);
        bar(faces,0.,3.);
    }
    std::cout<<"PASS: startup split (12 scenarios) and manufactured 1D feeding (12 mesh/sign combinations); NO native CFD\n";
}
