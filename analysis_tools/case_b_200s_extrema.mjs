// Case B spatial extremum and vector audit; no CFD. Node standard library.
import {readFileSync,writeFileSync,realpathSync} from 'node:fs';
import {resolve,dirname,relative,isAbsolute,basename,sep} from 'node:path';
import {createHash} from 'node:crypto';
const paths={
  "U": "temperatureProbe/0/U",
  "co": "metalMaxCourant/0/volFieldValue.dat",
  "grad": "metalMaxThermalGradient/0/volFieldValue.dat",
  "local": "temperatureProbe/0/phaseChangeSource:alpha1",
  "mean": "metalMeanLiquidFraction/0/volFieldValue.dat"
};
const pins={
  "fixed": {
    "commit": "6b012725c860c16cbe3a72cfe7c4a57a6824685c",
    "co": "3a730d7499f18c819cbaa4f2119c7b41e1a93986",
    "mean": "12aae6f8754fe537bb8c7e6f234132cb3e92e785",
    "local": "82cfc15056dfc06fdeb0055d3ad2fde9335cfcda",
    "U": "053101bb7422bb0a7844a6b6ef4eb0826d00b3bb",
    "grad": "1fd6389639b6e7940cba146ee40ff2b039a652e5"
  },
  "cap": {
    "commit": "e763cdd5debb16177071be4016b66049266bdc79",
    "U": "705421d601a88827bd06f4d10e98d9fbc9ae2ddf",
    "local": "221ed3a0909045a8707e99ca8c9648cbba910130",
    "co": "6273fc28b8bfcc42ea06028557ec648e62faf1a2",
    "grad": "5943fbf26ccb1e99f13d861c461daba5bd5bfad6",
    "mean": "07a9fe0bae1cea15a9533781aa3721a0d8b5160b"
  },
  "uncap": {
    "commit": "d416a79f30ca3fa66db00bfc215af59e4855e2f8",
    "co": "8bd2987b5231e663410649ee8d6cc058a4ca8438",
    "grad": "2a193d5d0bc0606ec1174a8f4c77f7a952672b2a",
    "local": "0bf4e56c48a5a3ffbd782a318c16ee25f249cb32",
    "U": "1ee329e6b04ede0b4a285056987069e264319303",
    "mean": "82af3555d05e03e71b267a1d9c5d2e5931ee9bda"
  }
};
function need(ok,msg){if(!ok)throw Error(msg)}
function parse(kind,raw){
 const lines=raw.split(/\r?\n/),header=lines.filter(l=>/^#\s*Time\b/.test(l));
 const columns={U:"0",local:"0",mean:"volAverage(phaseChangeSource:alpha1)",co:"max(CoCell) location cell processor",grad:"max(magGradT) location cell processor"};
 need(Object.hasOwn(columns,kind)&&header.length===1&&header[0].replace(/^#\s*Time\s*/,"").trim().replace(/\s+/g," ")===columns[kind],"header "+kind);
 if(kind==="U"||kind==="local")need(lines.some(l=>/^# Probe 0 \(0\.0259 -0\.02 0\.0259\)\s*$/.test(l)),"probe coordinate");
 else need(lines.some(l=>/^# Cells\s*:\s*92200\s*$/.test(l))&&lines.some(l=>/^# Selection\s*:\s*all\s*$/.test(l))&&lines.some(l=>/^# Volume\s*:\s*4\.797540e-05\s*$/.test(l)),"metal reduction support");
 let rows=lines.filter(l=>l.trim()&&!l.trim().startsWith("#")).map((line,i)=>{
  let l=line.trim(),v;
  if(kind==="U"){let m=l.match(/^(\S+)\s+\(([^()]*)\)$/);need(m,"vector grammar");v=[Number(m[1]),...m[2].trim().split(/\s+/).map(Number)];need(v.length===4,"vector width")}
  else if(kind==="co"||kind==="grad"){let m=l.match(/^(\S+)\s+(\S+)\s+\(([^()]*)\)\s+(\d+)\s+(\d+)$/);need(m,"extremum grammar");v=[Number(m[1]),Number(m[2]),...m[3].trim().split(/\s+/).map(Number),Number(m[4]),Number(m[5])];need(v.length===7&&v[1]>=0&&Number.isSafeInteger(v[5])&&v[5]>=0&&Number.isSafeInteger(v[6])&&v[6]>=0&&v[6]<8,"extremum width/rank/value")}
  else{v=l.split(/\s+/).map(Number);need(v.length===2&&v[1]>=0&&v[1]<=1,"phase value")}
  need(v.every(Number.isFinite)&&Math.abs(v[0]-i/10)<=1e-7,"time grid or nonfinite "+kind);return v.slice(1)
 });
 need(rows.length===2001,"coverage "+kind);return rows
}
function analyze(s){
 const norm=v=>Math.hypot(...v),max=(a,f)=>a.reduce((best,v,i)=>f(v)>f(a[best])?i:best,0),speed=s.U.map(norm);
 const at=(arr,i)=>arr[i][0],ext=(k,i)=>({t_s:i/10,value:s[k][i][0],xyz_m:s[k][i].slice(1,4),local_cell:s[k][i][4],processor:s[k][i][5],alpha_probe:s.local[i][0],alpha_volume:s.mean[i][0]});
 const location=(k,i)=>s[k][i].slice(1,4),count=(a,f)=>a.filter(f).length;
 const firstZero=a=>a.findIndex(v=>v[0]===0),lastPositive=a=>a.reduce((last,v,i)=>v[0]>0?i:last,-1);
 const j=firstZero(s.local),last=lastPositive(s.local);
 const w=[[0,1],[1,10],[10,40],[40,80],[80,120],[120,160],[160,200]].map(([lo,hi],index)=>{
  const start=lo*10,end=hi*10,idx=Array.from({length:end-start+1},(_,n)=>start+n);
  const im=(k)=>idx.reduce((a,i)=>s[k][i][0]>s[k][a][0]?i:a,start);
  const u=idx.reduce((a,i)=>speed[i]>speed[a]?i:a,start);
  return {lo_s:lo,hi_s:hi,endpoint_inclusive:true,peak_speed_m_s:speed[u],peak_speed_t_s:u/10,peak_co:ext("co",im("co")),peak_gradT_K_m:ext("grad",im("grad")),alpha_volume_start:at(s.mean,start),alpha_volume_end:at(s.mean,end)}
 });
 const peak=max(speed,x=>x),pc=max(s.co,x=>x[0]),pg=max(s.grad,x=>x[0]);
 const summary=k=>{
  const y=s[k].map(v=>v[2]);return {y_min_m:Math.min(...y),y_max_m:Math.max(...y),samples_y_below_minus_0p03:count(y,v=>v<-.03),samples_y_minus_0p03_to_minus_0p01:count(y,v=>v>=-.03&&v<-.01),samples_y_at_least_minus_0p01:count(y,v=>v>=-.01)}
 };
 return {n:2001,peak_speed:{t_s:peak/10,value_m_s:speed[peak],components_m_s:s.U[peak],alpha_probe:at(s.local,peak),alpha_volume:at(s.mean,peak)},peak_Co:ext("co",pc),peak_gradT:ext("grad",pg),Co_samples_gt_0p25:count(s.co,v=>v[0]>.25),Co_location_y:summary("co"),gradT_location_y:summary("grad"),probe_first_recorded_zero_s:j<0?null:j/10,probe_sustained_zero_s:last===2000?null:(last+1)/10,probe_speed_after_sustained_zero_max_m_s:last===2000?null:Math.max(...speed.slice(last+1)),probe_speed_end_m_s:speed.at(-1),phase_mean_zero_s:firstZero(s.mean)<0?null:firstZero(s.mean)/10,windows:w,physical_validation:false}
}
function compare(a,b){
 const rms=xs=>Math.sqrt(xs.reduce((s,x)=>s+x*x,0)/xs.length),d=(x,y)=>Math.hypot(...x.map((v,i)=>v-y[i])),norm=v=>Math.hypot(...v);
 const result={vector_rmse_m_s:rms(a.U.map((v,i)=>d(v,b.U[i]))),speed_rmse_m_s:rms(a.U.map((v,i)=>norm(v)-norm(b.U[i])))};
 for(const k of ["co","grad"]){
  const dist=a[k].map((v,i)=>d(v.slice(1,4),b[k][i].slice(1,4))),sorted=[...dist].sort((a,b)=>a-b),diff=a[k].map((v,i)=>v[0]-b[k][i][0]);
  let im=dist.reduce((j,v,i)=>v>dist[j]?i:j,0);
  result[k]={value_rmse:rms(diff),location_distance_median_m:sorted[1000],location_distance_p95_m:sorted[1900],location_distance_max_m:dist[im],max_distance_t_s:im/10,locations_within_0p5mm:dist.filter(v=>v<=.0005).length}
 }
 return result
}
function selfTest(){
 let n=0;const check=(b,m)=>{need(b,"test "+m);n++},reject=(fn,m)=>{let bad=false;try{fn()}catch{bad=true}check(bad,m)};
 const probe="# Probe 0 (0.0259 -0.02 0.0259)\n# Time 0\n",vol="# Selection : all\n# Cells : 92200\n# Volume : 4.797540e-05\n",series=(h,f)=>h+Array.from({length:2001},(_,i)=>`${i/10} ${f(i)}`).join("\n");
 let U=series(probe,()=>"(3 4 0)"),local=series(probe,i=>i<1000?"1":"0"),mean=series(vol+"# Time volAverage(phaseChangeSource:alpha1)\n",i=>i<1200?"1":"0"),co=series(vol+"# Time max(CoCell) location cell processor\n",i=>`${i===100?0.3:0.1} (0 -0.02 0) 3 7`),grad=series(vol+"# Time max(magGradT) location cell processor\n",()=>`2 (0 -0.03 0) 7 1`);
 let s={U:parse("U",U),local:parse("local",local),mean:parse("mean",mean),co:parse("co",co),grad:parse("grad",grad)};
 let x=analyze(s);check(x.peak_speed.value_m_s===5,"vector norm");check(x.peak_Co.t_s===10&&x.Co_samples_gt_0p25===1,"Co peak");check(x.probe_sustained_zero_s===100&&x.phase_mean_zero_s===120,"phase separation");check(x.gradT_location_y.samples_y_minus_0p03_to_minus_0p01===2001,"bin boundary");check(compare(s,s).co.location_distance_max_m===0&&compare(s,s).vector_rmse_m_s===0,"self comparison");
 let shifted={...s,co:s.co.map(v=>[v[0],v[1]+.001,...v.slice(2)])};check(Math.abs(compare(s,shifted).co.location_distance_median_m-.001)<1e-12,"physical distance not cell ID");
 reject(()=>parse("U",U.replace("(3 4 0)","3 4 0")),"vector grammar");reject(()=>parse("U",U.replace("0.0259 -0.02","0.0259 0.02")),"probe");reject(()=>parse("co",co.replace("3 7","3 8")),"rank");reject(()=>parse("co",co.replace("0.1 (","-0.1 (")),"negative Co");reject(()=>parse("grad",grad.replace("92200","92201")),"cells");reject(()=>parse("grad",grad.replace("max(magGradT)","max(CoCell)")),"wrong field");reject(()=>parse("local",local.replace("\n0.1 1","\n0 1")),"duplicate time");reject(()=>parse("mean",mean.replace("\n0.1 1","")),"gap");reject(()=>parse("local",local.replace("\n0.1 1","\n0.1 2")),"phase bounds");reject(()=>parse("U",U.replace("(3 4 0)","(NaN 4 0)")),"nonfinite");
 return n
}
const args=process.argv.slice(2);
if(args.length===1&&args[0]==='--self-test'){console.log('PASS '+selfTest()+' checks');}
else {
 need(args.length===4,'usage: node case_b_200s_extrema.mjs FIXED_PREVIEW CAP_PREVIEW UNCAP_PREVIEW NEW.json');
 const roots=args.slice(0,3).map(x=>realpathSync(x)),out=resolve(realpathSync(dirname(args[3])),basename(args[3]));
 const inside=(a,b)=>{const r=relative(a,b);return r===''||(!r.startsWith('..'+sep)&&r!=='..'&&!isAbsolute(r));};
 need(new Set(roots).size===3&&roots.every(root=>!inside(root,out)),'distinct read-only input roots and independent output required');
 const data={};for(const [i,mode] of ['fixed','cap','uncap'].entries()){data[mode]={};for(const [k,p] of Object.entries(paths)){const f=realpathSync(resolve(roots[i],'postProcessing/metal',p));need(inside(roots[i],f),'input escapes preview');const raw=readFileSync(f);need(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')===pins[mode][k],'Git blob mismatch '+mode+'/'+k);data[mode][k]=parse(k,raw.toString('utf8'));}}
 const result={scope:'C14-3DB 200s Git preview only; maximum locations are not field support or Lagrangian tracks',source:pins,modes:Object.fromEntries(Object.entries(data).map(([k,s])=>[k,analyze(s)])),comparisons:{fixed_cap:compare(data.fixed,data.cap),fixed_uncap:compare(data.fixed,data.uncap),cap_uncap:compare(data.cap,data.uncap)},physical_validation:false};
 writeFileSync(out,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
}
