/* Foundation 14: one saved mesh state, native field ordering and true cell containment.
   No solver, mesh write, function-object execution, or boundary correction. */
#include "fvMesh.H"
#include "volFields.H"
#include "Time.H"
#include "argList.H"
#include "timeSelector.H"
#include "meshSearch.H"
#include <cstdio>
#include <cmath>
#include <fstream>
#include <memory>
#include <vector>
using namespace Foam;

static void fail(const char* s)
{
    FatalErrorInFunction << s << exit(FatalError);
}

int main(int argc, char *argv[])
{
    timeSelector::addOptions();
    argList::addOption("region", "word", "Mesh region, default region if omitted");
    argList::addOption("temperature", "word", "Temperature field");
    argList::addOption("phase", "word", "Phase fraction field");
    argList::addOption("occupancy", "word", "Optional metal occupancy field");
    argList::addOption("points", "path", "Whitespace separated fixed x y z coordinates");
    argList::addOption("cellsOut", "path", "New external cell CSV");
    argList::addOption("mapOut", "path", "New external probe mapping CSV");
    #include "setRootCaseNoFunctionObjects.H"
    #include "createTimeNoFunctionObjects.H"
    word region(polyMesh::defaultRegion), tempName, phaseName, occName;
    fileName pointPath, cellPath, mapPath;
    args.optionReadIfPresent("region",region);
    if (!args.optionReadIfPresent("temperature",tempName)
     || !args.optionReadIfPresent("phase",phaseName)
     || !args.optionReadIfPresent("points",pointPath)
     || !args.optionReadIfPresent("cellsOut",cellPath)
     || !args.optionReadIfPresent("mapOut",mapPath)
     || cellPath == mapPath || Pstream::parRun())
        fail("Required fields, distinct outputs and reconstructed serial mesh");
    const bool hasOcc=args.optionReadIfPresent("occupancy",occName);
    const instantList dirs=timeSelector::select0(runTime,args);
    if (dirs.size()!=1) fail("Exactly one explicit saved time required");
    runTime.setTime(dirs[0],0);
    fvMesh mesh(IOobject(region,runTime.name(),runTime,IOobject::MUST_READ));
    const volScalarField T
    (
        IOobject(tempName,runTime.name(),mesh,IOobject::MUST_READ,IOobject::NO_WRITE,false),
        mesh
    );
    const volScalarField phase
    (
        IOobject(phaseName,runTime.name(),mesh,IOobject::MUST_READ,IOobject::NO_WRITE,false),
        mesh
    );
    std::unique_ptr<volScalarField> occupancy;
    if (hasOcc)
        occupancy.reset(new volScalarField
        (
            IOobject(occName,runTime.name(),mesh,IOobject::MUST_READ,IOobject::NO_WRITE,false),
            mesh
        ));
    if (T.dimensions()!=dimTemperature || phase.dimensions()!=dimless
        || (hasOcc && occupancy->dimensions()!=dimless))
        fail("Native thermal field dimensions mismatch");
    std::ifstream points(pointPath.c_str());
    if (!points) fail("Cannot open requested point file");
    std::vector<point> requested;
    scalar x,y,z;
    while (points >> x)
    {
        if (!(points >> y >> z) || !std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z))
            fail("Malformed requested point");
        requested.emplace_back(x,y,z);
    }
    if (!points.eof()) fail("Malformed requested point file");
    const auto& C=mesh.C().primitiveField();
    const auto& V=mesh.V();
    if (mesh.nCells()<1 || C.size()!=mesh.nCells() || V.size()!=mesh.nCells()
       || T.size()!=mesh.nCells() || phase.size()!=mesh.nCells()
       || (hasOcc && occupancy->size()!=mesh.nCells()))
        fail("Native cell field shape mismatch");
    FILE* fc=std::fopen(cellPath.c_str(),"wx");
    if (!fc) fail("Cannot exclusively create cell CSV");
    FILE* fm=std::fopen(mapPath.c_str(),"wx");
    if (!fm) {std::fclose(fc);fail("Cannot exclusively create mapping CSV");}
    std::fputs("time_s,cell_id,x_m,y_m,z_m,volume_m3,T_K,phase,occupancy\n",fc);
    std::fputs("candidate_index,cell_id\n",fm);
    forAll(C,i)
    {
        const auto& c=C[i];const scalar v=V[i],t=T[i],a=phase[i],o=hasOcc?(*occupancy)[i]:1;
        if (!std::isfinite(c.x()) || !std::isfinite(c.y()) || !std::isfinite(c.z())
            || !std::isfinite(v) || v<=0 || !std::isfinite(t)
            || !std::isfinite(a) || !std::isfinite(o))
            fail("Nonfinite native field or invalid cell volume");
        if (std::fprintf(fc,"%.17g,%lld,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
            runTime.value(),static_cast<long long>(i),c.x(),c.y(),c.z(),v,t,a,o)<0)
            fail("Cell CSV write failed");
    }
    const auto& search=meshSearch::New(mesh);
    for (std::size_t i=0;i<requested.size();++i)
    {
        const label cell=search.findCell(requested[i]);
        if (std::fprintf(fm,"%zu,%lld\n",i,static_cast<long long>(cell))<0)
            fail("Mapping CSV write failed");
    }
    const int closeC=std::fclose(fc),closeM=std::fclose(fm);
    if(closeC || closeM)fail("CSV close failed");
    Info<<"THERMAL_NATIVE_STATE_READ_ONLY_PASS cells="<<mesh.nCells()
        <<" probes="<<requested.size()<<endl;
    return 0;
}
