// Pinned archive rate/inventory comparison; no solver.
import {readFileSync,writeFileSync,realpathSync} from 'node:fs';
import {resolve,relative,isAbsolute,sep,dirname,basename} from 'node:path';
import {createHash} from 'node:crypto';
const paths={
  "cooling": "metalMeanCoolingRate/0/volFieldValue.dat",
  "solid": "metalMeanSolidificationRate/0/volFieldValue.dat",
  "H": "metalSensibleEnthalpy/0/volFieldValue.dat"
},pins={
  "fixed": {
    "commit": "6b012725c860c16cbe3a72cfe7c4a57a6824685c",
    "H": "3e6cfc40619aacfa3c6ab4478a7fade879d35bfc",
    "solid": "2f0fa9924c075608d10a404d3a84f8057c8d84cf",
    "cooling": "1b513eb42ff9488895fed2e2931f8c3da1cb49ca",
    "csv": "318000b3935714248815199cd59c83ca482f0b1c"
  },
  "cap": {
    "commit": "e763cdd5debb16177071be4016b66049266bdc79",
    "cooling": "f5791d1c9197e485be7574cd9fcb08b8200958b7",
    "H": "14f61c7f588a6bed33b5e9c8c2109cfe280837b3",
    "solid": "69e41fd53048b56ba1fc6d21dcda9d47b501f281",
    "csv": "5358700a7ee5451c2eb1b8e7245921a133f660ba"
  },
  "uncap": {
    "commit": "d416a79f30ca3fa66db00bfc215af59e4855e2f8",
    "cooling": "6da885a89ced857caf36f88a5ac3f16d7304fd6d",
    "solid": "490b69444fad530a02f38128f0813d63f64b582b",
    "H": "259c643c106304b72042a58a29835e9fc6359d68",
    "csv": "3072409af0005b71130942981faf76ef072664fe"
  }
},baseline={
  "rho_kg_m3": 6820,
  "Cp_J_kg_K": 827,
  "L_J_kg": 228600,
  "volume_m3": 0.0000479754,
  "source_commit": "1da96eb8cfc3c9fd1ceb5078afb7a716f6f0a9c4",
  "source_blobs": {
    "researchDiagnostics": "1a8d321b90961ebcdb5182abe1e0a3f5f3b0ea70",
    "castIron": "135d272b849f329bfd8a1208d4a0b5987d6e59e8",
    "fvModels": "67903ac9804f63e9c40d734d9038f628c6076a95"
  },
  "source_report_sha256": {
    "researchDiagnostics": "58cf0db3e07fce65ba7b2cb797ef9cb62949dc233a716ad63d64af491a6d1ff3",
    "castIron": "e8afabda3f03b9f7b8b2d906179b008b4ef722c1ba8be23323d98de31126ac93",
    "fvModels": "a4747af8974998e3fe69e3931b80f6d82f92d3ee4d19f471d5179936fa8e6525"
  },
  "note": "constant reference from C14 source; report SHA declarations; source-byte comparison performed in CI if available; volume rounded in output"
};
function need(x,m){if(!x)throw Error(m)}
function parseRate(k,raw){const ls=raw.split(/\r?\n/),hdr={cooling:"volAverage(coolingRate)",solid:"volAverage(solidificationRate)",H:"volIntegrate(rho,h)"};need(ls.some(l=>/^# Selection\s*:\s*all\s*$/.test(l))&&ls.some(l=>/^# Cells\s*:\s*92200\s*$/.test(l))&&ls.some(l=>/^# Volume\s*:\s*4\.797540e-05\s*$/.test(l)),"support");need(ls.filter(l=>/^#\s*Time\b/.test(l)).length===1&&ls.some(l=>l.replace(/^#\s*Time\s*/,"").trim()===hdr[k]),"header");let rows=ls.filter(l=>l.trim()&&!l.trim().startsWith("#")).map((l,i)=>{let v=l.trim().split(/\s+/).map(Number);need(v.length===2&&v.every(Number.isFinite)&&Math.abs(v[0]-i/10)<=1e-7,"grid");return v[1]});need(rows.length===2001,"coverage");return rows}
function parseCsv(raw){const ls=raw.trimEnd().split(/\r?\n/),h=ls[0].split(","),keys=["time_s","T_probe_K","alpha_probe","alpha_volume","latent_metal_W","dTdt_K_s_quadratic_5","dAlphaVolume_dt_s_inv_quadratic_5"],idx=keys.map(k=>h.indexOf(k));need(new Set(h).size===h.length&&idx.every(i=>i>=0),"CSV header");const rows=ls.slice(1).map((l,i)=>{let v=l.split(",");need(v.length===h.length,"CSV width");let q=idx.map(j=>v[j]===""?null:Number(v[j]));need(q.slice(0,5).every(Number.isFinite)&&q.slice(5).every(x=>x===null||Number.isFinite(x))&&q[0]===i/10&&q[1]>0&&q[2]>=0&&q[2]<=1&&q[3]>=0&&q[3]<=1,"CSV row");need(q.slice(5).every(x=>(i<5||i>1995)?x===null:x!==null),"CSV derivative support");return q});need(rows.length===2001,"CSV coverage");return rows}
function audit(s,base){const rows=s.csv,C=base.rho_kg_m3*base.Cp_J_kg_K*base.volume_m3,E=base.rho_kg_m3*base.L_J_kg*base.volume_m3,trap=(a,i,j)=>.1*(a.slice(i+1,j).reduce((x,y)=>x+y,0)+(a[i]+a[j])/2),alpha=rows.map(v=>v[3]),latent=rows.map(v=>v[4]),dT=rows.map(v=>v[5]),da=rows.map(v=>v[6]),err=latent.map((v,i)=>v-E*s.solid[i]),meanTdrop=s.H.map(v=>(s.H[0]-v)/C),twin=Array.from({length:1991},(_,i)=>i+5),rms=a=>Math.sqrt(a.reduce((z,v)=>z+v*v,0)/a.length),max=(a)=>{let i=a.reduce((j,v,i)=>v>a[j]?i:j,0);return {time_s:i/10,value:a[i]}},windows=[[0,1],[1,10],[10,40],[40,80],[80,120],[120,160],[160,200],[0,200]].map(([a,b])=>{let i=a*10,j=b*10,integral=trap(s.solid,i,j),actual=alpha[i]-alpha[j],cool=trap(s.cooling,i,j),drop=meanTdrop[j]-meanTdrop[i],J=trap(latent,i,j);return {lo_s:a,hi_s:b,integrated_rate:integral,observed_alpha_drop:actual,rate_integral_minus_alpha_drop:integral-actual,integrated_cooling_K:cool,sensible_derived_drop_K:drop,cooling_minus_sensible_drop_K:cool-drop,latent_integral_J:J,latent_reference_from_alpha_J:E*actual,latent_integral_minus_reference_J:J-E*actual}});
return {reference_heat_capacity_J_K:C,reference_latent_inventory_J:E,peak_mean_cooling_K_s:max(s.cooling),peak_mean_solidification_s_inv:max(s.solid),latent_identity_max_abs_W:Math.max(...err.map(Math.abs)),latent_identity_rmse_W:rms(err),negative_mean_cooling_samples:s.cooling.filter(v=>v<0).length,negative_mean_solidification_samples:s.solid.filter(v=>v<0).length,point_vs_volume_cooling_rmse_K_s:rms(twin.map(i=>-dT[i]-s.cooling[i])),centered_mean_alpha_rate_vs_native_sample_rmse_s_inv:rms(twin.map(i=>-da[i]-s.solid[i])),windows,stations:[.1,.3,1,2.5,3.6,5,7,7.1,10,40,80,100,110,114.5,116.9,130,200].map(t=>{let i=Math.round(t*10);return {time_s:t,probe_T_K:rows[i][1],mean_cooling_K_s:s.cooling[i],probe_centered_cooling_K_s:dT[i]===null?null:-dT[i],alpha_volume:alpha[i],mean_solidification_s_inv:s.solid[i],centered_alpha_rate_s_inv:da[i]===null?null:-da[i],latent_W:latent[i],sensible_derived_mean_temperature_drop_K:meanTdrop[i]}})}}
function selfTest(){const base={rho_kg_m3:2,Cp_J_kg_K:3,L_J_kg:4,volume_m3:5},E=40,C=30,t=Array.from({length:2001},(_,i)=>i/10),s={cooling:t.map(()=>2),solid:t.map(()=>.005),H:t.map(x=>1000-2*C*x),csv:t.map((x,i)=>[x,1500-2*x,1-x*.005,1-x*.005,E*.005,i<5||i>1995?null:-2,i<5||i>1995?null:-.005])};let a=audit(s,base);need(Math.abs(a.windows.at(-1).rate_integral_minus_alpha_drop)<1e-10&&Math.abs(a.windows.at(-1).cooling_minus_sensible_drop_K)<1e-10&&a.latent_identity_max_abs_W===0,"exact synthetic inventory");need(a.point_vs_volume_cooling_rmse_K_s===0&&a.centered_mean_alpha_rate_vs_native_sample_rmse_s_inv===0,"rate alignment");const raw="# Selection : all\n# Cells : 92200\n# Volume : 4.797540e-05\n# Time volAverage(coolingRate)\n"+t.map(x=>x+" 2").join("\n");need(parseRate("cooling",raw).length===2001,"valid rate");let count=0;for(let v of [raw.replace("# Cells : 92200","# Cells : 1"),raw.replace("\n0.1 2","\n0 2"),raw.replace("\n0.1 2","\n0.1 NaN"),raw.replace("volAverage(coolingRate)","volAverage(T)")])try{parseRate("cooling",v)}catch{count++}need(count===4,"negative parser");return 7}
if(process.argv.length===3&&process.argv[2]==='--self-test')console.log('PASS '+selfTest()+' checks');else{need(process.argv.length===7,'usage: node case_b_200s_rate_audit.mjs FIXED_PREVIEW CAP_PREVIEW UNCAP_PREVIEW COOLING_CSV_DIR NEW.json');const roots=process.argv.slice(2,6).map(x=>realpathSync(x)),dest=resolve(realpathSync(dirname(process.argv[6])),basename(process.argv[6]));const inside=(a,b)=>{let r=relative(a,b);return r===''||(!r.startsWith('..'+sep)&&r!=='..'&&!isAbsolute(r));};need(roots.every(r=>!inside(r,dest)),'output overlaps inputs');const load=(root,rel,sha)=>{let f=realpathSync(resolve(root,rel));need(inside(root,f),'input escape');let b=readFileSync(f);need(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')===sha,'blob mismatch '+rel);return b.toString('utf8')};const data={};for(const [i,m] of ['fixed','cap','uncap'].entries()){data[m]={csv:parseCsv(load(roots[3],m+'.csv',pins[m].csv))};for(const [k,rel] of Object.entries(paths))data[m][k]=parseRate(k,load(roots[i],'postProcessing/metal/'+rel,pins[m][k]));}const summary={scope:"Archived 200 s reductions vs reconstructed probe and volume-fraction derivatives. No new CFD; quadrature not discrete solver closure; no phase-specific assignment.",baseline,pins,csv_source_commit:"1da96eb8cfc3c9fd1ceb5078afb7a716f6f0a9c4",series_count:9,rate_rows:18009,joined_csv_rows:6003,modes:Object.fromEntries(Object.entries(data).map(([m,s])=>[m,audit(s,baseline)])),physical_validation:false};writeFileSync(dest,JSON.stringify(summary,null,2)+'\n',{flag:'wx'});}
