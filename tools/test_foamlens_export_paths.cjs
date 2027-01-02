// Exercise existing FoamLens owner functions against generated MasterProject
// output paths. Pinned source is retrieved transiently, never vendored.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8'),root=process.argv[3];
function slice(a,b){const i=html.indexOf(a),j=html.indexOf(b,i);assert.ok(i>=0&&j>i,'Missing parser owner '+a);return html.slice(i,j)}
const src=slice('function fileParts(','function stripFoamComments(')+
 slice('function isTimeSegment(','function caseDescriptorFromFile(')+
 slice('function caseDescriptorFromFile(','function updateOperationElapsed(')+
 slice('function profileTimeFromFile(','function profileLineFromFile(')+
 slice('function profileOutputPathFromFile(','function profileHeaderTokens(')+
 ';return {profileTimeFromFile,profileOutputPathFromFile,caseDescriptorFromFile};';
const api=new Function(src)();
function walk(p){return fs.readdirSync(p,{withFileTypes:true}).flatMap(d=>d.isDirectory()?walk(path.join(p,d.name)):[path.join(p,d.name)])}
const xy=walk(root).filter(p=>p.endsWith('.xy'));assert.equal(xy.length,6);
const keys=new Map();
for(const p of xy){
 const relative='fixture/'+path.relative(root,p).split(path.sep).join('/');
 const f={webkitRelativePath:relative,name:path.basename(p)};
 const t=api.profileTimeFromFile(f).value,key=api.profileOutputPathFromFile(f);
 const desc=api.caseDescriptorFromFile(f);
 assert.ok(Number.isFinite(t));assert.ok(key.includes('virtualSensorTau_'));assert.ok(key.includes('metal'));assert.ok(desc);
 if(!keys.has(key))keys.set(key,[]);keys.get(key).push(t);
}
assert.equal(keys.size,2);for(const times of keys.values())assert.deepEqual(times.sort((a,b)=>a-b),[0,.1,.2]);
console.log('FOAMLENS_EXISTING_PATH_PARSER_PASS generated_xy='+xy.length+' distinct_sensor_families='+keys.size+'; numeric column import NOT tested');
