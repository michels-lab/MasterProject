#ifndef FS_C08_FEEDING_SNAPSHOT_H
#define FS_C08_FEEDING_SNAPSHOT_H
#include "fvMesh.H"
#include "volFields.H"
#include "surfaceFields.H"
#include "OSspecific.H"
#include "FS_C08_PhaseMassTransport.H"
#include <fstream>
#include <iomanip>
#include <limits>

namespace Foam { namespace fsC08 {
// Observe the accepted native state, not a second integration of Gamma.
// Native cells and face rates use the same mesh ordering. Complete marker
// is emitted last; an interrupted snapshot cannot pass the offline reader.
inline void writeFeedingSnapshot
(
    const fvMesh& mesh,
    const PhaseMassTransport& phase,
    const volScalarField& temperature,
    const volScalarField& pressure,
    const scalar dt
)
{
    const fileName dir=mesh.time().path()/"postProcessing"/mesh.name()
        /"fsC08FeedingTopology"/mesh.time().name();
    if (isDir(dir) || !mkDir(dir))
        FatalErrorInFunction << "FS-C08 feeding snapshot requires fresh directory "
            << dir << exit(FatalError);
    std::ofstream cells((dir/"cells.csv").c_str());
    std::ofstream faces((dir/"faces.csv").c_str());
    if (!cells || !faces)
        FatalErrorInFunction << "FS-C08 cannot create feeding snapshot" << exit(FatalError);
    cells<<std::setprecision(std::numeric_limits<scalar>::max_digits10);
    faces<<std::setprecision(std::numeric_limits<scalar>::max_digits10);
    cells<<"cell_id,x_m,y_m,z_m,volume_m3,old_liquid_kg_m3,old_solid_kg_m3,liquid_kg_m3,solid_kg_m3,old_rho_liquid_kg_m3,old_rho_solid_kg_m3,rho_liquid_kg_m3,rho_solid_kg_m3,converted_kg_m3,T_K,p_Pa\n";
    const auto& l=phase.liquidMass();
    const auto& s=phase.solidMass();
    const auto& rl=phase.liquidDensity();
    const auto& rs=phase.solidDensity();
    const auto& C=mesh.C();
    const auto& V=mesh.V();
    forAll(V,i)
        cells<<i<<','<<C[i].x()<<','<<C[i].y()<<','<<C[i].z()<<','<<V[i]<<','
            <<l.oldTime()[i]<<','<<s.oldTime()[i]<<','<<l[i]<<','<<s[i]<<','
            <<rl.oldTime()[i]<<','<<rs.oldTime()[i]<<','<<rl[i]<<','<<rs[i]<<','
            <<dt*phase.gamma()[i]<<','<<temperature[i]<<','<<pressure[i]<<'\n';
    faces<<"face_id,owner,neighbour,patch,liquid_mass_flux_out_owner_kg_s\n";
    const auto& own=mesh.owner();
    const auto& nei=mesh.neighbour();
    const auto& flux=phase.liquidMassFlux();
    forAll(nei,i)
        faces<<i<<','<<own[i]<<','<<nei[i]<<",,"<<flux[i]<<'\n';
    forAll(mesh.boundary(),patchi)
    {
        const auto& patch=mesh.boundary()[patchi];
        const auto& pp=patch.poly();
        const auto& fc=patch.faceCells();
        forAll(fc,j)
            faces<<pp.start()+j<<','<<fc[j]<<",-1,"<<patch.name()<<','
                <<flux.boundaryField()[patchi][j]<<'\n';
    }
    cells.close();faces.close();
    if (!cells || !faces)
        FatalErrorInFunction << "FS-C08 failed to complete feeding snapshot" << exit(FatalError);
    std::ofstream meta((dir/"snapshot.complete").c_str());
    meta<<std::setprecision(std::numeric_limits<scalar>::max_digits10)
        <<"schema=C1_NATIVE_FEEDING_SNAPSHOT_V1\n"
        <<"time_s="<<mesh.time().value()<<"\ndt_s="<<dt
        <<"\ncells="<<mesh.nCells()<<"\nfaces="<<mesh.nFaces()<<"\n";
    meta.close();
    if (!meta)
        FatalErrorInFunction << "FS-C08 failed to finalize feeding snapshot" << exit(FatalError);
    Info<<"FS_C08_FEEDING_SNAPSHOT_WRITTEN time_s="<<mesh.time().value()
        <<" cells="<<mesh.nCells()<<" faces="<<mesh.nFaces()
        <<" diagnosticOnly=1"<<nl;
}
}}
#endif
