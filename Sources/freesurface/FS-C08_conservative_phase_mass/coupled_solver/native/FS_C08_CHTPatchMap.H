#ifndef FS_C08_CHT_PATCH_MAP_H
#define FS_C08_CHT_PATCH_MAP_H
#include "fvMesh.H"
#include "mappedPatchBaseBase.H"
namespace Foam { namespace fsC08 {
// Native mapper metadata only: no equation, flux or field changes.
inline void logCHTPatchMap(const fvMesh& mesh,const label patchi,const scalar time)
{
    const polyPatch& patch=mesh.boundary()[patchi].poly();
    const auto* mapped=dynamic_cast<const mappedPatchBaseBase*>(&patch);
    Info<<"FS_C08_CHT_PATCH_MAP time_s="<<time
        <<" region="<<mesh.name()<<" patch="<<patch.name()
        <<" patchType="<<patch.type()<<" mapped="<<(mapped?1:0);
    if(mapped)
        Info<<" neighbourRegion="<<mapped->nbrRegionName()
            <<" neighbourPatch="<<mapped->nbrPatchName();
    Info<<nl;
}
}}
#endif
