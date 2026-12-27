'use strict';
// Exact geography invariants against original runtime. Only map art and
// viewport placement may change. Test all map-space anchors and race starts.
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const load=p=>{
 const s=fs.readFileSync(p,'utf8'),ctx={Math,console};
 const start=s.indexOf("(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WorldGeography=api;}"),end=s.indexOf('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',start);
 vm.createContext(ctx);vm.runInContext(s.slice(start,s.indexOf('});',end)+3),ctx);
 const startTrial=s.indexOf("(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.RallyRegionalTrials=api;}"),endTrial=s.indexOf('return {catalog:CATALOG,atEdge,build,routes,get,crossing',startTrial);
 vm.runInContext(s.slice(startTrial,s.indexOf('});',endTrial)+3),ctx);
 return {s,g:ctx.WorldGeography,w:ctx.WorldGeography.create(61),ctx};
};
const orig=load(process.argv[2]),now=load(process.argv[3]),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function hash(w){return sha({bounds:w.bounds,nodes:w.nodes,edges:w.edges,regions:w.regions,settlements:w.settlements,lakes:w.lakes.map(l=>({id:l.id,name:l.name,x:l.x,z:l.z,rx:l.rx,rz:l.rz,radii:l.radii,shoreline:l.shoreline})),junctions:w.junctions});}
const hashA=hash(orig.w),hashB=hash(now.w);assert.equal(hashA,hashB);
let roundTrips=0,coords=0,maxErr=0,spawnTest=0;
const w=now.w;
for(const size of [1,.5,.25])for(const u0 of [0,(1-size)*.5,1-size])for(const v0 of [0,(1-size)*.5,1-size])for(let i=0;i<=10;i++)for(let j=0;j<=10;j++){
 const u=u0+size*i/10,v=v0+size*j/10,p=w.mapToWorld(u,v),m=w.worldToMap(p.x,p.z);
 const px=(m.u-u0)/size*1280,py=(m.v-v0)/size*720,back=w.mapToWorld(u0+px/1280*size,v0+py/720*size);
 const err=Math.hypot(back.x-p.x,back.z-p.z);maxErr=Math.max(maxErr,err);assert(err<1e-8);roundTrips++;
}
for(const t of [...w.regions,...w.settlements,...w.lakes]){const m=w.worldToMap(t.x,t.z),q=w.mapToWorld(m.u,m.v);assert(Math.hypot(q.x-t.x,q.z-t.z)<1e-8);coords++;}
for(let i=0;i<11;i++)for(let j=0;j<11;j++){const p=w.mapToWorld(i/10,j/10),old=orig.w.spawnFromMap(i/10,j/10),v=w.spawnFromMap(i/10,j/10);assert.equal(old.x,v.x);assert.equal(old.z,v.z);assert.equal(old.heading,v.heading);assert.equal(old.y,v.y);spawnTest++;}
const root=now.s;assert(root.includes('WorldGeography.drawMap(canvas,w,{selected:cursor,terrainImage,view:viewport()})'));
assert.equal(root.includes('ctx.drawImage(canvas,r.u*ww,r.v*hh'),false);
const routeSig=(q)=>q.ctx.RallyRegionalTrials.routes(q.w).map(t=>({id:t.id,start:t.start,finish:t.finish,points:t.route.points,gates:t.gates,edge:t.edge,from:t.from,to:t.to}));
const trialBefore=sha(routeSig(orig)),trialAfter=sha(routeSig(now));assert.equal(trialBefore,trialAfter);
assert.equal(routeSig(now).length,8);
const out={trialRouteHashBefore:trialBefore,trialRouteHashAfter:trialAfter,identicalRaceRoutes:8,hashBefore:hashA,hashAfter:hashB,roadEdges:w.edges.length,nodes:w.nodes.length,lakes:w.lakes.length,regions:w.regions.length,settlements:w.settlements.length,coordinateRoundTrips:roundTrips,maxErrorM:maxErr,regionTownLakeAnchors:coords,exactSpawnAndElevationPairs:spawnTest};
console.log(JSON.stringify(out,null,2))
