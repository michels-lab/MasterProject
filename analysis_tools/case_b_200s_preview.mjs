// Case B, 200 s archived preview audit; Node standard library only.
import {readFileSync,writeFileSync,realpathSync} from 'node:fs';
import {resolve,dirname,relative,isAbsolute} from 'node:path';
import {createHash} from 'node:crypto';
const paths={
  "T": "temperatureProbe/0/T",
  "local": "temperatureProbe/0/phaseChangeSource:alpha1",
  "mean": "metalMeanLiquidFraction/0/volFieldValue.dat",
  "boundary": "metalBoundaryEnergyPower/0/surfaceFieldValue.dat",
  "sensible": "metalSensibleEnthalpy/0/volFieldValue.dat",
  "latent": "metalLatentHeatPower/0/volFieldValue.dat",
  "mold": "metalMoldEnergyPower/0/surfaceFieldValue.dat",
  "top": "metalTopEnergyPower/0/surfaceFieldValue.dat"
};
const pins={
  "fixed": {
    "commit": "6b012725c860c16cbe3a72cfe7c4a57a6824685c",
    "T": "75557f41cba695bb103f985f5c2e2be3db9ad735",
    "local": "82cfc15056dfc06fdeb0055d3ad2fde9335cfcda",
    "mean": "12aae6f8754fe537bb8c7e6f234132cb3e92e785",
    "boundary": "0b2850ec4a89c23dd9b3a2b269bb23f2fc47ceba",
    "sensible": "3e6cfc40619aacfa3c6ab4478a7fade879d35bfc",
    "latent": "cb0b779f79591ece021e10dd92b13579586112e3",
    "mold": "a60a5938b5cbbf621911af49843299eaae46b354",
    "top": "2986ec4936d05ad363a2a7f404c0b39d239fd64a"
  },
  "cap": {
    "commit": "e763cdd5debb16177071be4016b66049266bdc79",
    "T": "6a38e3b9d6799ce660cfb299e257758d41f675ad",
    "local": "221ed3a0909045a8707e99ca8c9648cbba910130",
    "mean": "07a9fe0bae1cea15a9533781aa3721a0d8b5160b",
    "boundary": "7f70564a83cb453859373fa59ac9bbed0e7f9d22",
    "sensible": "14f61c7f588a6bed33b5e9c8c2109cfe280837b3",
    "latent": "07c77a8be13f317d7cee495ec17aa26bc3a3aba3",
    "mold": "f5d4c78f10dc02cf3647447b25915890a9300e38",
    "top": "cbcef484257cf04237dfb5cc35c44e9135f84d09"
  },
  "uncap": {
    "commit": "d416a79f30ca3fa66db00bfc215af59e4855e2f8",
    "T": "cbb757ad96239919de47d259dc827bc3d7fcbb2e",
    "local": "0bf4e56c48a5a3ffbd782a318c16ee25f249cb32",
    "mean": "82af3555d05e03e71b267a1d9c5d2e5931ee9bda",
    "boundary": "1870924bb8b488a6ee037dd0139da928c6282d17",
    "sensible": "259c643c106304b72042a58a29835e9fc6359d68",
    "latent": "c61625ba779de2b58440b6a37b7d6b7c3b676313",
    "mold": "af520e989e1933fcd0800b94608ba94f1aa54b1f",
    "top": "b556158f28ff540dff756158230839de09a2694d"
  }
};
function parse(k,raw){
 const lines=raw.split(/\r?\n/),h=lines.find(l=>/^#\s*Time\b/.test(l));
 const expected={T:/^#\s*Time\s+0\s*$/,local:/^#\s*Time\s+0\s*$/,mean:/volAverage\(phaseChangeSource:alpha1\)/,boundary:/sum\(energyAdvectiveFlux\)\s+sum\(heatFlux\)\s+sum\(energyFlux\)/,top:/sum\(energyAdvectiveFlux\)\s+sum\(heatFlux\)\s+sum\(energyFlux\)/,mold:/sum\(energyAdvectiveFlux\)\s+sum\(heatFlux\)\s+sum\(energyFlux\)/,sensible:/volIntegrate\(rho,h\)/,latent:/volIntegrate\(latentHeatRateVol\)/};
 if(!expected[k]||!h||!expected[k].test(h))throw Error("unexpected header "+k);
 if((k==="T"||k==="local")&&!lines.some(l=>/^# Probe 0 \(0\.0259 -0\.02 0\.0259\)\s*$/.test(l)))throw Error("probe coordinate mismatch");
 if(["mean","sensible","latent"].includes(k)&&!lines.some(l=>/^# Cells\s*:\s*92200\s*$/.test(l)))throw Error("metal cell count mismatch");
 const sels={boundary:"patches(metalTop metal_to_mold)",top:"patch(metalTop)",mold:"patch(metal_to_mold)"};
 if(sels[k]&&!lines.some(l=>l.replace(/^# Selection\s*:\s*/,"").trim()===sels[k]))throw Error("patch selection mismatch");
 const n=sels[k]?4:2, rows=lines.filter(l=>l.trim()&&!l.trim().startsWith("#")).map(l=>l.trim().split(/\s+/).map(Number));
 if(rows.length!==2001||rows.some((v,i)=>v.length!==n||v.some(x=>!Number.isFinite(x))||Math.abs(v[0]-i/10)>1e-7))throw Error("missing, duplicate, non-finite or off-grid time in "+k);
 let out=rows.map(v=>v[n-1]);if(["local","mean"].includes(k)&&out.some(v=>v<0||v>1))throw Error("fraction outside [0,1]");
 if(k==="T"&&out.some(v=>v<=0))throw Error("nonpositive Kelvin");
 return out;
}
function analyze(s){
 const sum=a=>a.reduce((x,y)=>x+y,0),first=(a,p)=>{let i=a.findIndex(p);return i<0?null:i/10},trap=(a,i,j,step=1)=>{let z=0;for(let k=i+step;k<j;k+=step)z+=a[k];return step/10*(z+(a[i]+a[j])/2)};
 const T=s.T,a=s.mean,local=s.local;
 const crossings=[1424,1423,1422.99,1422.9,1422,1420,1400].map(K=>{let last=T.reduce((l,v,i)=>v>=K?i:l,-1);return {K,first_s:first(T,v=>v<K),sustained_s:last===2000?null:(last+1)/10}});
 const t=first(T,v=>v<1423),eq=T.map((v,i)=>v===1423?i:-1).filter(i=>i>=0);
 const windows=[[0,1],[1,10],[10,40],[40,80],[80,120],[120,160],[160,200],[0,200]].map(([lo,hi])=>{let i=lo*10,j=hi*10,q=trap(s.boundary,i,j),l=trap(s.latent,i,j),dh=s.sensible[j]-s.sensible[i];return {lo_s:lo,hi_s:hi,boundary_J:q,latent_J:l,sensible_delta_J:dh,partial_R_J:dh+q-l,split_difference_J:trap(s.top,i,j)+trap(s.mold,i,j)-q}});
 const cadence=[1,2,5,10].map(step=>{let q=trap(s.boundary,0,2000,step),l=trap(s.latent,0,2000,step);return {sample_interval_s:step/10,boundary_J:q,latent_J:l,partial_R_J:s.sensible[2000]-s.sensible[0]+q-l}});
 return {scope:"published preview samples, not discrete conservation or physical validation",n_times:2001,crossings,plateau:{count:eq.length,first_s:eq.length?eq[0]/10:null,last_s:eq.length?eq[eq.length-1]/10:null},phase:{probe_half_s:first(local,v=>v<.5),probe_zero_s:first(local,v=>v===0),volume_half_s:first(a,v=>v<.5),volume_zero_s:first(a,v=>v===0),probe_at_T_cross:t===null?null:local[Math.round(t*10)],volume_at_T_cross:t===null?null:a[Math.round(t*10)]},stations:[81,107.8,129.4,130].map(t=>({t_s:t,T_K:T[Math.round(t*10)],local_alpha:local[Math.round(t*10)],mean_alpha:a[Math.round(t*10)]})),windows,cadence,max_pointwise_split_W:Math.max(...s.boundary.map((v,i)=>Math.abs(v-s.mold[i]-s.top[i]))),physical_validation:false};
}
function selfTest(){
 let n=0;const check=(x,m)=>{if(!x)throw Error("test "+m);n++},bad=(f,m)=>{let rejected=false;try{f()}catch{rejected=true}check(rejected,m)};
 const txt="# Probe 0 (0.0259 -0.02 0.0259)\n# Time 0\n"+Array.from({length:2001},(_,i)=>`${i/10} ${1500-i/10}`).join("\n");
 check(parse("T",txt).length===2001,"positive");
 bad(()=>parse("T",txt.replace("# Time 0","# Time 1")),"header");
 bad(()=>parse("T",txt.replace("0.0259 -0.02","0.0259 0.02")),"coordinate");
 bad(()=>parse("T",txt.replace("\n0.1 ","\n0 ")),"duplicate");
 bad(()=>parse("T",txt.replace("\n0.1 1499.9","")),"gap");
 bad(()=>parse("T",txt.replace("1499.9","NaN")),"nonfinite");
 bad(()=>parse("T",txt.replace("1499.9","-1")),"Kelvin");
 bad(()=>parse("local",txt),"range");
 const zero=Array(2001).fill(0),ones=Array(2001).fill(1),T=Array.from({length:2001},(_,i)=>i<1000?1423:1422);
 let s={T,local:ones,mean:ones,boundary:ones,latent:zero,sensible:Array.from({length:2001},(_,i)=>-i/10),top:zero,mold:ones};
 let a=analyze(s);check(a.crossings[1].first_s===100,"strict threshold");check(a.phase.volume_zero_s===null,"unreached not zero");check(a.windows.at(-1).partial_R_J===0,"exact synthetic closure");check(a.cadence.every(x=>x.partial_R_J===0),"constant power quadrature");check(a.max_pointwise_split_W===0,"split");T[1500]=1424;check(analyze(s).crossings[1].sustained_s===150.1,"recrossing");check(analyze({...s,T:Array(2001).fill(1500)}).crossings[1].first_s===null,"unreached threshold");
 return n;
}
const args=process.argv.slice(2);
if(args.length===1&&args[0]==='--self-test'){console.log('PASS '+selfTest()+' checks');}
else {
 if(args.length!==3||!Object.hasOwn(pins,args[0]))throw Error('usage: node case_b_200s_preview.mjs fixed|cap|uncap analysis_preview NEW.json');
 const [mode,input,output]=args,root=realpathSync(input),dest=resolve(realpathSync(dirname(output)),output.split(/[\\/]/).at(-1));
 const inside=(parent,child)=>{const r=relative(parent,child);return r===''||(!r.startsWith('..'+(process.platform==='win32'?'\\':'/'))&&r!=='..'&&!isAbsolute(r));};
 if(inside(root,dest))throw Error('output cannot be within input preview');
 const s={};for(const [k,p] of Object.entries(paths)){const f=realpathSync(resolve(root,'postProcessing/metal',p));if(!inside(root,f))throw Error('input escapes preview');const raw=readFileSync(f);const sha=createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex');if(sha!==pins[mode][k])throw Error('Git blob mismatch '+k);s[k]=parse(k,raw.toString('utf8'));}
 writeFileSync(dest,JSON.stringify({mode,source:pins[mode],...analyze(s)},null,2)+'\n',{flag:'wx'});
}
