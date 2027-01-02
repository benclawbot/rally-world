'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),zlib=require('zlib'),assert=require('assert');
const base=path.resolve(__dirname,'../..'),src=path.join(base,'regional-material-v141/monte-final'),out=path.join(base,'rally-v141-seam/proof/monte-repaired');
const t=JSON.parse(fs.readFileSync(src+'.json'));const buf=Buffer.from(fs.readFileSync(src+'.bin'));
const s=fs.readFileSync(path.join(base,'rally-v141-seam/worker.js'),'utf8').replace('G.RallyFullWRCBuilder={build,makeCourse,terrainModel,attachHeight};','G.RallyFullWRCBuilder={build,makeCourse,terrainModel,attachHeight,foldRepairV141};');
const ctx={console,Buffer,atob};vm.runInNewContext(s,ctx);const B=ctx.RallyFullWRCBuilder;
const root=path.join(base,'rally-v136-cloud/dist'),stage=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages.find(x=>x.id===t.stage);
const payload=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack))));
for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes']]){
 const f=path.join(root,'assets',dir,stage.id+'.json.gz');if(fs.existsSync(f))payload[name]=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));
}
const c=B.makeCourse(stage,payload),terrain=B.terrainModel(c,payload),repair=B.foldRepairV141(c.road,terrain,stage.palette[1],true);
console.log('stage',c.length,c.road.length,'folds',repair.folded,'regions',repair.regions);
const data=t.commands.find(q=>q[0]==='bufferData'&&q[2]?.n===29090112)[2];
const v=new Float32Array(buf.buffer,buf.byteOffset+data.b,data.n/4),orig=Float32Array.from(v);let last=0;
for(let i=0;i<v.length;i+=12)if(Math.round(v[i+11])===1)last=i/12;
let endStart=10+Math.floor((c.road.length-54-10)/64)*64,end=last+1+Math.ceil((c.road.length-53-endStart)/2)*24;
console.log('last road vertex',last,'last page start',endStart,'first terrain',end,'first terrain UV',Array.from(v.slice(end*12+6,end*12+12)));
assert(v[(end-1)*12+6]<=11&&v[end*12+6]>=8);
let changed=0,neg0=0,neg1=0,maxDiff=0,avgOld=0,avgNew=0,corrected=0,nearEdge=0,origContactError=0,newContactError=0,realAffected=0,maxChangeNearEdge=0;
const points=new Map();let anchorCount=0;
for(let k=0;k<end*12;k+=12)if(Math.round(v[k+11])===2){
 if(v[k+5]<0)neg0++;
 const z=v[k+2],o=v[k+6];const key=v[k]+','+v[k+1]+','+v[k+2];
 if(repair.edit(v,k)){
  changed++;if(o===0){assert.equal(v[k+2],z);anchorCount++;}
  const diff=Math.abs(v[k+2]-z);maxDiff=Math.max(maxDiff,diff);
  if(v[k+5]<0)neg1++;
  if(Math.abs(v[k]-712)<15&&Math.abs(v[k+1]+1765)<20){
   realAffected++;
   const q=terrain.nearest(v[k],v[k+1],2),h=terrain.height(v[k],v[k+1],q,true);
   origContactError+=Math.abs(h-z);newContactError+=Math.abs(h-v[k+2]);
   if(o===0){nearEdge++;maxChangeNearEdge=Math.max(maxChangeNearEdge,diff);}
  }
  // Shared vertices at the original page and band boundaries must remain
  // identical in position after correction, regardless of draw face normals.
  if(points.has(key))assert.equal(v[k+2],points.get(key));else points.set(key,v[k+2]);
 }
}
for(let k=0;k<v.length;k+=12)if(Math.round(orig[k+11])!==2||k>=end*12)for(let q=0;q<12;q++)assert.equal(v[k+q],orig[k+q]);
console.log({folded:repair.folded,changed,neg0,neg1,maxDiff,anchorCount,realAffected,nearEdge,maxChangeNearEdge,oldError:origContactError/realAffected,newError:newContactError/realAffected,duplicates:changed-points.size});
fs.writeFileSync(out+'.bin',buf);fs.writeFileSync(out+'.json',JSON.stringify(t));fs.writeFileSync(out+'-mesh-metrics.json',JSON.stringify({folded:repair.folded,changed,neg0,neg1,maxDiff,anchorCount,realAffected,nearEdge,maxChangeNearEdge,oldError:origContactError/realAffected,newError:newContactError/realAffected,duplicates:changed-points.size}));
