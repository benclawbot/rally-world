'use strict';const fs=require('fs'),path=require('path'),zlib=require('zlib'),A=require('assert/strict'),vm=require('vm'),{performance}=require('perf_hooks');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist');
const src=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v141.js'),'utf8'),anchor=' // Terrain: one world-space tile grid, no intersecting corridor strip on a';
const m={exports:{}};new Function('module','globalThis',src.replace(anchor,' {const ribbon=new Float32Array(floats);let out=0;for(const p of parts){ribbon.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":ribbon.buffer};}\n'+anchor))(m,{});
const B=m.exports,manifest=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages,R=new Map(manifest.map(x=>[x.id,x]));
const gameSrc=fs.readFileSync(path.join(root,'rally.js'),'utf8'),cut=gameSrc.indexOf('var Cn=');A(cut>0);
const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1&graphics=high&damage=off&car=works'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){},document:{createElement(){return {getContext(){return {}}}}}};
vm.runInNewContext(gameSrc.slice(0,cut)+';globalThis.qa={Sn,RallyStage};})();',ctx);
const W=320,H=180;
function draw(v,frame){
 const P=frame.world,eye=frame.eye,depth=new Float64Array(W*H);depth.fill(Infinity);const tags=new Uint8Array(depth.length),up=new Float32Array(depth.length),ss=new Float32Array(depth.length);
 function project(k){const x=v[k],y=v[k+1],z=v[k+2],w=P[3]*x+P[7]*y+P[11]*z+P[15];if(w<=.08)return null;return [(1+(P[0]*x+P[4]*y+P[8]*z+P[12])/w)*W*.5,(1-(P[1]*x+P[5]*y+P[9]*z+P[13])/w)*H*.5,(P[2]*x+P[6]*y+P[10]*z+P[14])/w];}
 const cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
 for(let i=0;i<v.length;i+=48){
  if(Math.abs(v[i]-eye[0])>110||Math.abs(v[i+1]-eye[1])>110)continue;
  const tag=v[i+11];if(tag!==1&&tag!==2)continue;
  const pp=[project(i),project(i+12),project(i+24),project(i+36)];
  for(const ids of [[0,1,2],[0,2,3]]){
   const [a,b,c]=ids.map(i=>pp[i]);if(!a||!b||!c)continue;
   const den=cross(a,b,c);if(Math.abs(den)<.0001)continue;
   const vx=ids.map(k=>i+k*12);const xy=((v[vx[1]]-v[vx[0]])*(v[vx[2]+1]-v[vx[0]+1])-(v[vx[1]+1]-v[vx[0]+1])*(v[vx[2]]-v[vx[0]]));
   const fold=tag===2&&(v[i+5]<0||xy<0);
   const x0=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0]))),x1=Math.min(W-1,Math.ceil(Math.max(a[0],b[0],c[0])));
   const y0=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1]))),y1=Math.min(H-1,Math.ceil(Math.max(a[1],b[1],c[1])));
   for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const p=[x+.5,y+.5],u=cross(a,p,c)/den,q=cross(a,b,p)/den;if(u<0||q<0||u+q>1)continue;const k=y*W+x,z=a[2]*(1-u-q)+b[2]*u+c[2]*q;if(z<depth[k]){depth[k]=z;tags[k]=tag===1?1:fold?3:2;up[k]=v[i+5];ss[k]=v[i+7]*(1-u-q)+v[i+12+7]*u+v[i+24+7]*q;}}
  }
 }
 let fold=0,down=0,road=0,seams=0,maxNeg=0,minX=W,minY=H,maxX=0,maxY=0;
 for(let y=20;y<H-5;y++)for(let x=0;x<W;x++){
  // Match typical chase car footprint. Exact renderer must establish
  // whether nearby vegetation/car actually obscures the geometry.
  if(x>=116&&x<=204&&y>=67&&y<=145)continue;
  const k=y*W+x;if(tags[k]===1){road++;continue;}if(tags[k]!==3)continue;
  fold++;minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y);
  if(up[k]<0){down++;maxNeg=Math.min(maxNeg,up[k]);}
  for(const n of [k-1,k+1,k-W,k+W])if(tags[n]===2||tags[n]===1)seams++;
 }
 return {foldPixels:fold,downPixels:down,roadPixels:road,seamEdges:seams,maxNeg,box:[minX,minY,maxX,maxY],score:fold+down*1.1+seams*.40};
}
const ranked=JSON.parse(fs.readFileSync(path.join(base,'rally-v142-shoulder/proof/ranked.json'))).filter(x=>x.type!=='swe').slice(0,12),res=[];
for(const r of ranked){
 const stage=R.get(r.id),p=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack)))),start=performance.now();
 const cover=path.join(root,'assets/full-wrc-v136',stage.id+'.json.gz');if(fs.existsSync(cover))p.landCover=JSON.parse(zlib.gunzipSync(fs.readFileSync(cover)));
 const a=B.build(JSON.parse(JSON.stringify(stage)),p),course=B.attachHeight(a['course.json'],p),v=new Float32Array(a['earth.raw']),q=ctx.qa;
 q.RallyStage.activateVehicle(q.RallyStage.describeVehicle('works'));const game=new q.Sn(course);
 const visited=new Set(),views=[];
 for(const best of r.best.slice(0,2))for(const delta of [-18,-12,-7,-2,4,10]){
  const station=Math.max(0,Math.min(course.length-10,best.peak.viewS+delta));if(visited.has(station))continue;visited.add(station);
  game.reset(false);game.d=station;game.yaw=game.steer=0;game.t=1;game.vel=10;
  const f=game.frame(640/360,'chase'),view=draw(v,f);views.push({station,peak:best.peak.viewS,...view});
 }
 views.sort((a,b)=>b.score-a.score);const row={stage:r.id,type:r.type,maxGeometryRisk:r.maxViewRisk,best:views.slice(0,4),seconds:(performance.now()-start)/1000};res.push(row);console.log(JSON.stringify(row));if(global.gc)global.gc();
 fs.writeFileSync(path.join(base,'rally-v142-shoulder/proof/visible-ranked.json'),JSON.stringify(res.sort((a,b)=>b.best[0].score-a.best[0].score),null,2));
}
