// Read-only C14-3DB cooling-curve analysis on pinned archived previews.
import {readFileSync,writeFileSync,realpathSync,mkdirSync} from 'node:fs';
import {resolve,dirname,relative,isAbsolute,basename,sep} from 'node:path';
import {createHash} from 'node:crypto';
const paths={
  "T": "temperatureProbe/0/T",
  "local": "temperatureProbe/0/phaseChangeSource:alpha1",
  "mean": "metalMeanLiquidFraction/0/volFieldValue.dat",
  "latent": "metalLatentHeatPower/0/volFieldValue.dat",
  "U": "temperatureProbe/0/U"
};
const pins={
  "fixed": {
    "commit": "6b012725c860c16cbe3a72cfe7c4a57a6824685c",
    "T": "75557f41cba695bb103f985f5c2e2be3db9ad735",
    "local": "82cfc15056dfc06fdeb0055d3ad2fde9335cfcda",
    "mean": "12aae6f8754fe537bb8c7e6f234132cb3e92e785",
    "latent": "cb0b779f79591ece021e10dd92b13579586112e3",
    "U": "053101bb7422bb0a7844a6b6ef4eb0826d00b3bb"
  },
  "cap": {
    "commit": "e763cdd5debb16177071be4016b66049266bdc79",
    "T": "6a38e3b9d6799ce660cfb299e257758d41f675ad",
    "local": "221ed3a0909045a8707e99ca8c9648cbba910130",
    "mean": "07a9fe0bae1cea15a9533781aa3721a0d8b5160b",
    "latent": "07c77a8be13f317d7cee495ec17aa26bc3a3aba3",
    "U": "705421d601a88827bd06f4d10e98d9fbc9ae2ddf"
  },
  "uncap": {
    "commit": "d416a79f30ca3fa66db00bfc215af59e4855e2f8",
    "T": "cbb757ad96239919de47d259dc827bc3d7fcbb2e",
    "local": "0bf4e56c48a5a3ffbd782a318c16ee25f249cb32",
    "mean": "82af3555d05e03e71b267a1d9c5d2e5931ee9bda",
    "latent": "c61625ba779de2b58440b6a37b7d6b7c3b676313",
    "U": "1ee329e6b04ede0b4a285056987069e264319303"
  }
};
function need(ok,msg){if(!ok)throw Error(msg)}
function parse(kind,raw){
 const ls=raw.split(/\r?\n/),h=ls.filter(l=>/^#\s*Time\b/.test(l)),expected={T:"0",local:"0",mean:"volAverage(phaseChangeSource:alpha1)",latent:"volIntegrate(latentHeatRateVol)",U:"0"};
 need(h.length===1&&h[0].replace(/^#\s*Time\s*/,"").trim()===expected[kind],"header "+kind);
 if(["T","local","U"].includes(kind))need(ls.some(l=>/^# Probe 0 \(0\.0259 -0\.02 0\.0259\)\s*$/.test(l)),"coordinate");
 else need(ls.some(l=>/^# Cells\s*:\s*92200\s*$/.test(l))&&ls.some(l=>/^# Selection\s*:\s*all\s*$/.test(l))&&ls.some(l=>/^# Volume\s*:\s*4\.797540e-05\s*$/.test(l)),"reduction support");
 const rows=ls.filter(l=>l.trim()&&!l.trim().startsWith("#")).map((l,i)=>{let m=kind==="U"?l.trim().match(/^(\S+)\s+\(([^()]*)\)$/):null;let v=kind==="U"?(m?[Number(m[1]),...m[2].trim().split(/\s+/).map(Number)]:[]):l.trim().split(/\s+/).map(Number);need(v.length===(kind==="U"?4:2)&&v.every(Number.isFinite)&&Math.abs(v[0]-i/10)<=1e-7,"cadence/value "+kind);if(kind==="T")need(v[1]>0,"Kelvin");if(["mean","local"].includes(kind))need(v[1]>=0&&v[1]<=1,"phase");return kind==="U"?v.slice(1):v[1]});need(rows.length===2001,"coverage "+kind);return rows
}
function derivatives(v,half,method){
 need(Number.isInteger(half)&&half>=1&&v.length>=2*half+1&&v.every(Number.isFinite),"invalid derivative support");need(method==="central"||method==="quadratic","unknown method");
 const dt=.1,out=Array(v.length).fill(null);let s2=0,s4=0;for(let j=-half;j<=half;j++){let x=j*dt;s2+=x*x;s4+=x**4}const n=2*half+1,den=n*s4-s2*s2;
 for(let i=half;i<v.length-half;i++){let d1,d2;if(method==="central"){let h=half*dt;d1=(v[i+half]-v[i-half])/(2*h);d2=((v[i+half]-v[i])+(v[i-half]-v[i]))/(h*h)}else{let sy=0,sxy=0,sx2y=0;for(let j=-half;j<=half;j++){let x=j*dt,y=v[i+j]-v[i];sy+=y;sxy+=x*y;sx2y+=x*x*y}d1=sxy/s2;d2=2*(n*sx2y-s2*sy)/den}need(Number.isFinite(d1)&&Number.isFinite(d2),"nonfinite derivative");out[i]=[d1,d2]}return out
}
function analyze(s){
 const n=s.T.length,db={};const first=p=>{let i=s.T.findIndex((v,i)=>p(v,i));return i<0?null:i},lastPositive=s.local.reduce((a,v,i)=>v>0?i:a,-1);
 const row=i=>i===null?null:{time_s:i/10,T_K:s.T[i],alpha_probe:s.local[i],alpha_volume:s.mean[i],latent_metal_W:s.latent[i],speed_probe_m_s:Math.hypot(...s.U[i])};
 const event=(d,k,lo,hi,max)=>{let best=null;for(let i=Math.max(0,Math.ceil(lo*10));i<=Math.min(n-1,Math.floor(hi*10));i++)if(d[i]!==null&&(best===null||(max?d[i][k]>d[best][k]:d[i][k]<d[best][k])))best=i;return best===null?null:{...row(best),value:d[best][k]}};
 const changes=s.T.slice(1).map((v,i)=>v-s.T[i]),windows=[];
 for(const method of ["central","quadratic"])for(const h of [1,5,10,25]){let d=derivatives(s.T,h,method);db[method+"_"+h]=d;const valid=d.filter(x=>x!==null);windows.push({method,half_width_s:h/10,span_s:2*h/10,valid_samples:valid.length,positive_dTdt_count:valid.filter(v=>v[0]>1e-9).length,near_zero_dTdt_count:valid.filter(v=>Math.abs(v[0])<=1e-9).length,global_min_dTdt:event(d,0,0,200,false),early_relaxation_max_dTdt:event(d,0,4,10,true),late_min_dTdt:event(d,0,110,130,false),early_max_d2Tdt2:event(d,1,1,10,true),late_min_d2Tdt2:event(d,1,100,130,false)})}
 return {summary:{samples:n,grid_s:.1,probe_xyz_m:[.0259,-.02,.0259],raw_temperature_increases:changes.filter(v=>v>0).length,raw_equal_adjacent:changes.filter(v=>v===0).length,raw_max_increment_K:Math.max(...changes),first_local_alpha_below_one:row(first((_,i)=>s.local[i]<1)),first_volume_alpha_below_one:row(first((_,i)=>s.mean[i]<1)),first_positive_latent_metal:row(first((_,i)=>s.latent[i]>0)),first_T_below_prescribed_1473K:row(first(v=>v<1473)),first_T_below_prescribed_1423K:row(first(v=>v<1423)),first_local_zero:row(first((_,i)=>s.local[i]===0)),sustained_local_zero:lastPositive===n-1?null:row(lastPositive+1),first_mean_zero:row(first((_,i)=>s.mean[i]===0)),peak_latent_metal:row(s.latent.reduce((a,v,i)=>v>s.latent[a]?i:a,0)),windows,TAS_experimental_K:null,case_d_kinetics:"out_of_scope",physical_validation:false},db,la:derivatives(s.local,5,"quadratic"),ma:derivatives(s.mean,5,"quadratic")}
}
function csv(s,a){const keys=Object.keys(a.db),fmt=v=>v===null?"":String(Number(v.toPrecision(11)));let rows=[["time_s","T_probe_K","alpha_probe","alpha_volume","latent_metal_W","Ux_probe_m_s","Uy_probe_m_s","Uz_probe_m_s","speed_probe_m_s",...keys.flatMap(k=>["dTdt_K_s_"+k,"d2Tdt2_K_s2_"+k]),"dAlphaProbe_dt_s_inv_quadratic_5","dAlphaVolume_dt_s_inv_quadratic_5"].join(",")];for(let i=0;i<s.T.length;i++)rows.push([i/10,s.T[i],s.local[i],s.mean[i],s.latent[i],...s.U[i],Math.hypot(...s.U[i]),...keys.flatMap(k=>a.db[k][i]??[null,null]),a.la[i]?.[0]??null,a.ma[i]?.[0]??null].map(fmt).join(","));return rows.join("\n")+"\n"}
function svg(data,outputs){
 const left=105,right=865,top=52,ph=103,gap=19,colors={fixed:"#254f81",cap:"#b33b24",uncap:"#238367"},panels=[{label:"T sonda (K)",get:(s,a,i)=>s.T[i]},{label:"dT/dt (K/s)",get:(s,a,i)=>a.db.quadratic_5[i]?.[0]??null},{label:"d²T/dt² (K/s²)",get:(s,a,i)=>a.db.quadratic_5[i]?.[1]??null},{label:"f_s local",get:(s,a,i)=>1-s.local[i],range:[0,1]},{label:"P latente (W)",get:(s,a,i)=>s.latent[i]},{label:"|U| (mm/s)",get:(s,a,i)=>1000*Math.hypot(...s.U[i])}];
 let out=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="806" viewBox="0 0 900 806"><rect width="100%" height="100%" fill="white"/><g font-family="Arial,sans-serif" fill="#202124"><text x="22" y="23" font-size="17" font-weight="bold">C14-3DB · curvas de enfriamiento publicadas · sonda central</text><text x="22" y="41" font-size="11">Derivadas: ajuste cuadrático local, ventana total 1 s; potencia latente es integral del metal.</text>'];
 for(let k=0;k<panels.length;k++){let p=panels[k],y=top+k*(ph+gap),series=Object.fromEntries(Object.entries(data).map(([mode,s])=>[mode,s.T.map((_,i)=>p.get(s,outputs[mode],i))])),vals=Object.values(series).flat().filter(v=>v!==null),[lo,hi]=p.range??[Math.min(...vals),Math.max(...vals)];if(lo===hi){lo-=1;hi+=1}const X=i=>left+(right-left)*i/2000,Y=v=>y+ph*(hi-v)/(hi-lo);
 out.push(`<text x="12" y="${y+12}" font-size="10">${p.label}</text><rect x="${left}" y="${y}" width="${right-left}" height="${ph}" fill="none" stroke="#bfc4cb"/>`);
 for(let j=0;j<=4;j++){let v=lo+(hi-lo)*j/4,yy=Y(v);out.push(`<path d="M${left} ${yy}H${right}" stroke="#e1e4e8"/><text x="${left-6}" y="${yy+3}" font-size="9" text-anchor="end">${Number(v.toPrecision(4))}</text>`)}
 for(let t=0;t<=200;t+=25){let x=X(t*10);out.push(`<path d="M${x} ${y}V${y+ph}" stroke="#e9eaec"/>`);if(k===5)out.push(`<text x="${x}" y="${y+ph+14}" text-anchor="middle" font-size="10">${t}</text>`)}
 for(const [mode,values] of Object.entries(series)){let d="",prev=false;values.forEach((v,i)=>{if(v===null){prev=false;return}d+=(prev?"L":"M")+X(i).toFixed(2)+" "+Y(v).toFixed(2)+" ";prev=true});out.push(`<path d="${d}" fill="none" stroke="${colors[mode]}" stroke-width="1.15" ${mode==="uncap"?'stroke-dasharray="4 3"':""}/>`)}}
 out.push('<text x="455" y="792" font-size="11">Tiempo (s)</text>');Object.entries(colors).forEach(([mode,c],i)=>out.push(`<path d="M${110+i*105} 788h18" stroke="${c}" stroke-width="2"/><text x="${132+i*105}" y="792" font-size="11">${mode}</text>`));return out.join("")+"</g></svg>\n"
}
function selfTest(){let n=0;const check=(v,m)=>{need(v,m);n++},bad=(f,m)=>{let ok=false;try{f()}catch{ok=true}check(ok,m)},near=(a,b)=>Math.abs(a-b)<1e-8;const t=Array.from({length:2001},(_,i)=>i/10),linear=t.map(x=>1500-2*x),quad=t.map(x=>1500-2*x+.01*x*x);for(let method of ["central","quadratic"])for(let h of [1,5,10,25]){let d=derivatives(linear,h,method),q=derivatives(quad,h,method);check(d.slice(0,h).every(x=>x===null)&&d.slice(-h).every(x=>x===null),"edge");check(near(d[100][0],-2)&&near(d[100][1],0),"linear");check(near(q[100][0],-1.8)&&near(q[100][1],.02),"quadratic")}bad(()=>derivatives([1,2],1,"central"),"short");bad(()=>derivatives([1,NaN,2],1,"central"),"nonfinite");bad(()=>derivatives([1,2,3],1,"bad"),"method");const raw="# Probe 0 (0.0259 -0.02 0.0259)\n# Time 0\n"+t.map((x,i)=>x+" "+linear[i]).join("\n");check(parse("T",raw).length===2001,"valid probe");bad(()=>parse("T",raw.replace("0.0259 -0.02","0.0259 0.02")),"coord");bad(()=>parse("T",raw.replace("\n0.1 ","\n0 ")),"duplicate");bad(()=>parse("T",raw.replace("\n0.1 1499.8","")),"gap");bad(()=>parse("T",raw.replace("1499.8","NaN")),"nonfinite");bad(()=>parse("local",raw),"alpha range");const s={T:linear,local:t.map(x=>x<5?1:0),mean:t.map(x=>x<10?1:0),latent:t.map(()=>1),U:t.map(()=>[3,4,0])},a=analyze(s);check(a.summary.first_local_alpha_below_one.speed_probe_m_s===5,"speed");const u="# Probe 0 (0.0259 -0.02 0.0259)\n# Time 0\n"+t.map(x=>x+" (3 4 0)").join("\n");check(parse("U",u)[0][1]===4,"vector grammar");bad(()=>parse("U",u.replace("(3 4 0)","3 4 0")),"invalid vector");check(a.summary.raw_temperature_increases===0&&a.summary.TAS_experimental_K===null,"no fabricated TAS");check(a.summary.case_d_kinetics==="out_of_scope"&&!Object.hasOwn(a.summary,"physical_recalescence_verified"),"B1 scope");check(a.summary.first_local_alpha_below_one.time_s===5&&a.summary.first_mean_zero.time_s===10,"local/global distinct");check(csv(s,a).trim().split("\n").length===2002,"CSV coverage");check(svg({fixed:s,cap:s,uncap:s},{fixed:a,cap:a,uncap:a}).startsWith("<svg"),"figure");return n}
function summarize(outputs,pins){return {scope:"C14-3DB archived preview, 0.1 s; not native ddt, physical calibration or experimental TAS",source:pins,methods:"centered secant and second difference; unweighted local quadratic least squares on uniform grid, no endpoint extrapolation",series_count:15,rows_count:30015,modes:Object.fromEntries(Object.entries(outputs).map(([m,a])=>[m,a.summary]))}}
const args=process.argv.slice(2);
if(args.length===1&&args[0]==='--self-test'){console.log('PASS '+selfTest()+' checks');}
else {need(args.length===4,'usage: node case_b_200s_cooling.mjs FIXED_PREVIEW CAP_PREVIEW UNCAP_PREVIEW NEW_DIRECTORY');const roots=args.slice(0,3).map(x=>realpathSync(x)),dest=resolve(realpathSync(dirname(args[3])),basename(args[3]));const inside=(a,b)=>{const r=relative(a,b);return r===''||(!r.startsWith('..'+sep)&&r!=='..'&&!isAbsolute(r));};need(new Set(roots).size===3&&roots.every(r=>!inside(r,dest)&&!inside(dest,r)),'output overlaps input');const data={};for(const [i,mode] of ['fixed','cap','uncap'].entries()){data[mode]={};for(const [k,p] of Object.entries(paths)){const f=realpathSync(resolve(roots[i],'postProcessing/metal',p));need(inside(roots[i],f),'input escape');const raw=readFileSync(f);need(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')===pins[mode][k],'Git blob mismatch '+mode+'/'+k);data[mode][k]=parse(k,raw.toString('utf8'));}}const outputs=Object.fromEntries(Object.entries(data).map(([mode,s])=>[mode,analyze(s)]));const summary=summarize(outputs,pins);mkdirSync(dest);for(const mode of Object.keys(data))writeFileSync(resolve(dest,mode+'.csv'),csv(data[mode],outputs[mode]),{flag:'wx'});writeFileSync(resolve(dest,'cooling.svg'),svg(data,outputs),{flag:'wx'});writeFileSync(resolve(dest,'summary.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});}
