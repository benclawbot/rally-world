'use strict';
// Inspect real packed stage road/shoulder output, without constructing distant
// terrain/vegetation. V141 production worker source executed with a return at
// the exact end of the road mesh loop. No test-specific road/shoulder formula.
const fs=require('fs'),path=require('path'),zlib=require('zlib'),A=require('assert/strict'),{performance}=require('perf_hooks'),crypto=require('crypto');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist');
const original=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v141.js'),'utf8');
const anchor=' // Terrain: one world-space tile grid, no intersecting corridor strip on a';
A.equal(original.split(anchor).length,2);
const module_={exports:{}};
new Function('module','globalThis',original.replace(anchor,' {const ribbon=new Float32Array(floats);let out=0;for(const p of parts){ribbon.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":ribbon.buffer};}\n'+anchor))(module_,{});
const B=module_.exports,manifest=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages,select=manifest.filter(s=>!['monte-carlo','corsica'].includes(s.rallyId));A.equal(select.length,63);
const results=[],totalStart=performance.now();
function payload(stage){const p=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack))));
 const f=path.join(root,'assets/full-wrc-v136',stage.id+'.json.gz');if(fs.existsSync(f))p.landCover=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));return p;
}
function area(V,a,b,c){return .5*((V[b]-V[a])*(V[c+1]-V[a+1])-(V[b+1]-V[a+1])*(V[c]-V[a]));}
for(const stage of select){
 const start=performance.now(),d=payload(stage),build=B.build(JSON.parse(JSON.stringify(stage)),d),course=build['course.json'],terrain=B.terrainModel(course,d),v=new Float32Array(build['earth.raw']);
 let neg=0,down=0,areaInv=0,nearArea=0,nearRoadArea=0,shoulderArea=0,maxPerFace=0,maxDownArea=0;const centers=[],bins=new Map();
 for(let i=0;i<v.length;i+=48){
  let tag=v[i+11];if(tag!==2)continue;
  let a1=area(v,i,i+12,i+24),a2=area(v,i,i+24,i+36),size=Math.abs(a1)+Math.abs(a2);shoulderArea+=size;
  const negA=Math.max(0,-a1)+Math.max(0,-a2),downA=v[i+5]<0?size:0;
  if(v[i+5]<0)down++;
  if(negA<=1e-6&&downA<=1e-6)continue;
  if(negA>1e-6)neg++;
  const x=(v[i]+v[i+12]+v[i+24]+v[i+36])*.25,y=(v[i+1]+v[i+13]+v[i+25]+v[i+37])*.25,z=(v[i+2]+v[i+14]+v[i+26]+v[i+38])*.25;
  const nominal=(v[i+6]+v[i+18]+v[i+30]+v[i+42])*.25,s=(v[i+7]+v[i+19]+v[i+31]+v[i+43])*.25,q=terrain.nearest(x,y,2),off=q?Math.max(0,q.d-q.row[5]):1000;
  const weight=Math.max(0,1-off/8),risk=Math.max(negA,downA)*weight;
  areaInv+=negA;nearArea+=risk;nearRoadArea+=off<1.5?Math.max(negA,downA):0;
  maxPerFace=Math.max(maxPerFace,negA);maxDownArea=Math.max(maxDownArea,downA);
  const viewS=q?Math.max(0,q.index-50):s;
  const row={s,viewS,x,y,z,nominal,off,negativeArea:negA,downArea:downA,nz:v[i+5],risk};
  centers.push(row);
  // Actual nearby road branch, not necessarily the station whose ribbon
  // folded. Sum 48m station clusters (roughly a single player camera view).
  const k=Math.floor(viewS/48);const old=bins.get(k)||{bin:k,risk:0,area:0,count:0,peak:null};
  old.risk+=risk;old.area+=Math.max(negA,downA);old.count++;
  if(!old.peak||old.peak.risk<risk)old.peak=row;bins.set(k,old);
 }
 const best=[...bins.values()].sort((a,b)=>b.risk-a.risk).slice(0,6);
 const severe=centers.sort((a,b)=>b.risk-a.risk).slice(0,16);
 const row={id:stage.id,rally:stage.rallyId,type:stage.typ,length:stage.length,vertices:v.length/12,shoulderArea,negativeQuads:neg,downFacingQuads:down,invertedArea:areaInv,nearArea,nearRoadArea,maxPerFace,maxDownArea,maxViewRisk:best[0]?.risk||0,best,severe,seconds:(performance.now()-start)/1000};
 results.push(row);console.log(JSON.stringify({id:row.id,type:row.type,negativeQuads:neg,downFacingQuads:down,nearArea:Math.round(nearArea),maxViewRisk:Math.round(row.maxViewRisk),topPose:best[0]?.peak?.viewS,seconds:row.seconds.toFixed(2)}));if(global.gc)global.gc();
 fs.writeFileSync(path.join(base,'rally-v142-shoulder/proof/ranked.json'),JSON.stringify(results.sort((a,b)=>b.maxViewRisk-a.maxViewRisk),null,2));
}
console.log('PASS',results.length,'routes',results.reduce((n,r)=>n+r.vertices,0),'vertices; elapsed',((performance.now()-totalStart)/1000).toFixed(2),'s worker',crypto.createHash('sha256').update(original).digest('hex'));
