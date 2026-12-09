// Read-only spatial screening of pinned historical B profiles. No CFD.
import {readFileSync,writeFileSync,realpathSync} from 'node:fs';
import {resolve,relative,isAbsolute,sep,dirname,basename} from 'node:path';
import {createHash} from 'node:crypto';
const specs=[
  {
    "name": "vertical_center",
    "axis": "y",
    "path": "C14CanonicalverticalProfilesB3D",
    "file": "line_x20mm",
    "times": [
      0,
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8,
      9,
      10
    ],
    "n": 80,
    "start": -0.03975,
    "end": -0.00025,
    "y": null
  },
  {
    "name": "horizontal_10",
    "axis": "x",
    "path": "C14CanonicalhorizontalProfilesB3D",
    "file": "line_y10mm",
    "times": [
      5,
      10
    ],
    "n": 68,
    "start": 0.009149999999999998,
    "end": 0.04265,
    "y": -0.03
  },
  {
    "name": "horizontal_20",
    "axis": "x",
    "path": "C14CanonicalhorizontalProfilesB3D",
    "file": "line_y20mm",
    "times": [
      5,
      10
    ],
    "n": 70,
    "start": 0.008649999999999998,
    "end": 0.04315,
    "y": -0.02
  },
  {
    "name": "horizontal_30",
    "axis": "x",
    "path": "C14CanonicalhorizontalProfilesB3D",
    "file": "line_y30mm",
    "times": [
      5,
      10
    ],
    "n": 72,
    "start": 0.008149999999999998,
    "end": 0.04365,
    "y": -0.010000000000000002
  }
];
const pins={
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/0/line_x20mm.xy": "30ada4eca6af37a6783e6ffbc5fed78c4b20897e",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/2/line_x20mm.xy": "e8429c760a72347ee1bba461b7852478a1d31763",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/3/line_x20mm.xy": "b20201cf691bc3d5588331c3b7b78c915567fddc",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/1/line_x20mm.xy": "e7bbab91a322234cf236d3ff2a32738ab4e961ef",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/4/line_x20mm.xy": "12900c9cb3fbd425a7443ef407f5f75de144d83a",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/5/line_x20mm.xy": "ee176e45661eb52e9f3303de2f9b4b25cdd2e701",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/6/line_x20mm.xy": "5aa3efd72df832f706dfd0994a40487086096557",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/7/line_x20mm.xy": "08990bb16c3dc61ef67647f4d80589fef6e3f319",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/9/line_x20mm.xy": "91aaa7225e243690f4e9484bcfaac10f16a7c9f8",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/8/line_x20mm.xy": "b08704bc02bdb05708576d4b1b4bb8fca981a279",
  "postProcessing/metal/C14CanonicalhorizontalProfilesB3D/5/line_y10mm.xy": "4ec8ee29ad7cb3a71a38d8992ca3f7056f554589",
  "postProcessing/metal/C14CanonicalhorizontalProfilesB3D/10/line_y10mm.xy": "ea88c13e1295bf6fe5daab39d07161abd13a9446",
  "postProcessing/metal/C14CanonicalverticalProfilesB3D/10/line_x20mm.xy": "211db6c96a42216eeb92b2e4ca7ce15df660cf05",
  "postProcessing/metal/C14CanonicalhorizontalProfilesB3D/10/line_y20mm.xy": "e7f751b5a941f637741bd4d41ecef13702816526",
  "postProcessing/metal/C14CanonicalhorizontalProfilesB3D/5/line_y20mm.xy": "42b3314450897111e6da6dcdddc53fe561d6767d",
  "postProcessing/metal/C14CanonicalhorizontalProfilesB3D/5/line_y30mm.xy": "ab74b64d42f50b8f444be1622031961afb09f5dd",
  "postProcessing/metal/C14CanonicalhorizontalProfilesB3D/10/line_y30mm.xy": "4ea43115f55b5e0a57318512f8332f54d96dd5fc"
};
const meta={
  "scope": "Historical C14 B corrected saved-time profiles, 0–10 s, not 200 s campaign; selected 1 s vertical and 5/10 s horizontal snapshots; sample brackets only, no interpolated front or area fraction.",
  "source_commit": "8f8135876275434363f8cd37a32f73190417f578",
  "source_prefix": "analysis_results/C3D05_B_C14/corrected-20261124-162048",
  "report_blob": "483ffaa77a24e3fbbda6f6e3b28d564dfed08e0b",
  "profile_files": 17,
  "point_rows": 1300,
  "physical_validation": false
};
function need(x,m){if(!x)throw Error(m)}
function parse(s,raw){const lines=raw.trimEnd().split(/\r?\n/),h=lines[0].replace(/^#\s*/,"").trim().split(/\s+/);need(h[0]===s.axis&&new Set(h).size===h.length,"header/axis");const keys=["T","phaseChangeSource:alpha1","U_x","U_y","U_z","magGradT"],idx=keys.map(k=>h.indexOf(k));need(idx.every(i=>i>0),"missing field");let rows=lines.slice(1).filter(l=>l.trim()&&!l.trim().startsWith("#")).map(l=>{let v=l.trim().split(/\s+/).map(Number);need(v.length===h.length&&v.every(Number.isFinite),"invalid row");let [T,a,u,w,z,g]=idx.map(i=>v[i]);need(T>0&&a>=0&&a<=1&&g>=0,"range");return {c:v[0],T,a,U:Math.hypot(u,w,z),g}});need(rows.length===s.n,"point count");need(rows.every((r,i)=>Math.abs(r.c-(s.start+i*.0005))<=1e-7)&&Math.abs(rows.at(-1).c-s.end)<=1e-7,"physical grid");return rows}
function calculate(specs,data){let snapshots=[],crossings=[],stations=[];for(const s of specs){let series=data[s.name];need(s.times.every(t=>series[t]?.length===s.n),"missing time");for(const t of s.times){const a=series[t],min=a.reduce((u,v)=>u.T<=v.T?u:v),max=a.reduce((u,v)=>u.T>=v.T?u:v);const p=r=>s.axis==="y"?(r.c+.04)*1000:(r.c-.0259)*1000;for(const threshold of [.99,.9,.8,.5]){let mask=a.map(r=>r.a<=threshold),brackets=[];for(let i=1;i<a.length;i++)if(mask[i]!==mask[i-1])brackets.push({from_mm:p(a[i-1]),to_mm:p(a[i]),from_alpha:a[i-1].a,to_alpha:a[i].a});crossings.push({line:s.name,t_s:t,threshold,samples_at_or_below:mask.filter(Boolean).length,n:s.n,brackets})}
snapshots.push({line:s.name,t_s:t,n:a.length,min_T_K:min.T,min_T_coordinate_mm:p(min),max_T_K:max.T,max_T_coordinate_mm:p(max),range_K:max.T-min.T,min_alpha:Math.min(...a.map(r=>r.a)),max_alpha:Math.max(...a.map(r=>r.a)),mean_line_alpha:a.reduce((z,r)=>z+r.a,0)/a.length,max_gradT_K_m:Math.max(...a.map(r=>r.g)),max_U_m_s:Math.max(...a.map(r=>r.U))});
}
if(s.axis==="y"){for(let i=0;i<s.n;i++){const h=(series[s.times[0]][i].c+.04)*1000;if(![.25,9.75,10.25,19.75,20.25,29.75,30.25,39.75].some(v=>Math.abs(v-h)<1e-6))continue;for(let k=0;k<s.times.length;k++){let t=s.times[k],v=series[t][i],d=null;if(k>0&&k<s.times.length-1){let lo=s.times[k-1],hi=s.times[k+1];need(t-lo===hi-t,"nonuniform");d=(series[hi][i].T-series[lo][i].T)/(hi-lo)}stations.push({height_mm:h,time_s:t,T_K:v.T,alpha:v.a,speed_m_s:v.U,gradT_K_m:v.g,dTdt_centered_K_s:d})}}}}
return {snapshots,crossings,stations}}
function selfTest(){let s={name:"test",axis:"y",n:3,start:-.03975,end:-.03875,times:[0,1,2]},raw="# y T phaseChangeSource:alpha1 U_x U_y U_z magGradT\n-.03975 1500 1 3 4 0 0\n-.03925 1490 .9 0 0 0 2\n-.03875 1480 .8 0 0 0 3";let a=parse(s,raw),b=calculate([s],{test:{0:a,1:a,2:a}});need(a[0].U===5&&b.crossings[0].brackets.length===1,"positive");let failed=0;for(let v of [raw.replace("-.03925","-.03975"),raw.replace("1490 .9","1490 1.1"),raw.replace("1490 .9","NaN .9"),raw.replace("# y","# x")])try{parse(s,v)}catch{failed++}need(failed===4,"negative");return 5}
if(process.argv.length===3&&process.argv[2]==='--self-test')console.log('PASS '+selfTest()+' checks');else{need(process.argv.length===4,'usage: node case_b_spatial_10s.mjs CORRECTED_ROOT NEW.json');const root=realpathSync(process.argv[2]),dest=resolve(realpathSync(dirname(process.argv[3])),basename(process.argv[3]));const inside=(a,b)=>{let r=relative(a,b);return r===''||(!r.startsWith('..'+sep)&&r!=='..'&&!isAbsolute(r));};need(!inside(root,dest),'output overlaps input');const data={};for(const s of specs){data[s.name]={};for(const t of s.times){const rel='postProcessing/metal/'+s.path+'/'+t+'/'+s.file+'.xy',f=realpathSync(resolve(root,rel));need(inside(root,f),'input escape');const raw=readFileSync(f);need(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')===pins[rel],'blob mismatch '+rel);data[s.name][t]=parse(s,raw.toString('utf8'));}}writeFileSync(dest,JSON.stringify({...meta,source_blobs:pins,specs,...calculate(specs,data)},null,2)+'\n',{flag:'wx'});}
