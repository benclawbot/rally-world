"use strict";
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
function load(f,full=false){
 const s=fs.readFileSync(f,'utf8'),ctx={Math,console,TextDecoder,URLSearchParams,URL,performance,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false}),innerWidth:1920,innerHeight:1080,devicePixelRatio:1,addEventListener(){}};
 vm.createContext(ctx);
 if(full){vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.audit={Sn,RallyWorld,RallyRegionalTrials,RallyWorldAssets,rallyRoute,RallyWorldTraffic,RallyStage};})();',ctx);return {s,ctx,w:ctx.audit.RallyWorld.get()};}
 const a=s.indexOf("(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WorldGeography=api;}"),b=s.indexOf('return {create,drawMap,loadMapTerrain,terrainColor,SURFACES};',a);
 vm.runInContext(s.slice(a,s.indexOf('});',b)+3),ctx);
 const r=s.indexOf("(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.RallyRegionalTrials=api;}"),e=s.indexOf('return {catalog:CATALOG,atEdge,build,routes,get,crossing',r);
 vm.runInContext(s.slice(r,s.indexOf('});',e)+3),ctx);
 return {s,ctx,w:ctx.WorldGeography.create(61)};
}
const before=load(process.argv[2]),now=load(process.argv[3],true),w=now.w,old=before.w,ctx=now.ctx,R=ctx.WorldRender,fmt=x=>+x.toFixed(5),hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const originalShapes=old.edges.map(e=>({id:e.id,a:e.a,b:e.b,surface:e.surface,width:e.width,major:e.major,length:e.length,points:e.points}));
const sameShapes=old.edges.map((e,i)=>{const a=w.authoredEdge(i);return {id:a.id,a:a.a,b:a.b,surface:a.surface,width:a.width,major:a.major,length:a.length,points:a.points};});
assert.equal(hash(originalShapes),hash(sameShapes),'Original road geometry/stations changed');
const tA=before.ctx.RallyRegionalTrials.routes(old),tB=ctx.audit.RallyRegionalTrials.routes(w);
assert.equal(hash(tA),hash(tB),'Original race routes changed');
let gridPairs=0;for(let i=0;i<tA.length;i++){assert.equal(hash(before.ctx.RallyRegionalTrials.grid(old,tA[i])),hash(ctx.audit.RallyRegionalTrials.grid(w,tB[i])));gridPairs++;}
const lake=x=>x.lakes.map(l=>({id:l.id,x:l.x,z:l.z,rx:l.rx,rz:l.rz,level:l.level,maxDepth:l.maxDepth,radii:l.radii,shoreline:l.shoreline,shapeScale:l.shapeScale}));
assert.equal(hash(lake(old)),hash(lake(w)),'Lake geometry changed');
const degree=w.nodes.filter(n=>n.links.length===1).map(n=>n.id);assert.equal(degree.length,0,'remaining terminal');
let seen=new Set(),stack=[0];while(stack.length){let i=stack.pop();if(seen.has(i))continue;seen.add(i);for(let id of w.nodes[i].links){const e=w.edges[id];stack.push(e.a===i?e.b:e.a)}}assert.equal(seen.size,w.nodes.length);
const conn=w.edges.filter(e=>e.v91Connector),newNodes=w.nodes.slice(old.nodes.length),points=conn.flatMap(e=>e.points.map((p,i)=>({x:p.x,z:p.z,p,edge:e,i})));
const rows=[];let minLake=Infinity,maxGrade=0,maxShoulder=0,maxNearShoulder=0,maxRoadContactError=0,maxShoulderStep=0,wet=0,nonfinite=0,offRoad=0,contactChecks=0,criticalShoulders=[],badRoute=0;
for(const e of conn){
 let grade=0,shore=Infinity,shoulder=0,step=0,routeError=0;for(let j=0;j<e.points.length;j++){
  const p=e.points[j];if(j){const q=e.points[j-1];grade=Math.max(grade,Math.abs((p.y-q.y)/Math.hypot(p.x-q.x,p.z-q.z))*100);}
  const l=w.lakeAt(p.x,p.z);shore=Math.min(shore,l.signedDistance);if(l.water)wet++;
  if(j%5!==0&&j!==e.points.length-1)continue;
  const prev=e.points[Math.max(0,j-1)],next=e.points[Math.min(e.points.length-1,j+1)],dx=next.x-prev.x,dz=next.z-prev.z,N=Math.hypot(dx,dz)||1;
  const c=R.driveHeight(w,p.x,p.z);if(!Number.isFinite(c))nonfinite++;
  const s=w.sample(p.x,p.z);if(!s.onRoad)offRoad++;maxRoadContactError=Math.max(maxRoadContactError,Math.abs(c-p.y));contactChecks++;
  if(Math.min(p.distance,e.length-p.distance)<28)continue;
  for(const sign of [-1,1]){let last=c,D=0;for(const m of [e.width*.5-.25,e.width*.5+.5,e.width*.5+1.5,e.width*.5+3,e.width*.5+6,e.width*.5+10]){
   const y=R.driveHeight(w,p.x+sign*m*dz/N,p.z-sign*m*dx/N);if(!Number.isFinite(y))nonfinite++;shoulder=Math.max(shoulder,Math.abs(y-c));if(m<=e.width*.5+3)maxNearShoulder=Math.max(maxNearShoulder,Math.abs(y-c));step=Math.max(step,Math.abs(y-last)/Math.max(.5,m-D));last=y;D=m;
   if(m<=e.width*.5+3&&Math.abs(y-c)>5.0)criticalShoulders.push({edge:e.id,m:p.distance,offset:m,dy:Math.abs(y-c),x:p.x,z:p.z});
  }}
 }
 const f=e.points[Math.min(4,e.points.length-1)],t=e.points[Math.max(0,e.points.length-5)],route=ctx.audit.rallyRoute(w,f,t);if(!route||!route.points.every(p=>Number.isFinite(p.x+p.z)))badRoute++;
 minLake=Math.min(minLake,shore);maxGrade=Math.max(maxGrade,grade);maxShoulder=Math.max(maxShoulder,shoulder);maxShoulderStep=Math.max(maxShoulderStep,step);rows.push({id:e.id,a:e.a,b:e.b,length:fmt(e.length),grade:fmt(grade),shore:fmt(shore),shoulderMaxM:fmt(shoulder),shoulderSlope:fmt(step),routeM:fmt(route?.length??-1)});
}
// Actual road crossings outside nodes: check all distinct centerline segment intersections.
const B=w.bounds,qs=w.querySegments(B.minX,B.minZ,B.maxX,B.maxZ),cross=(x,z,u,v)=>x*v-z*u,unjoined=[];
for(const q of qs){for(const r of w.querySegments(q.minX,q.minZ,q.maxX,q.maxZ)){if(r.id<=q.id||r.edge.id===q.edge.id)continue;const den=cross(q.dx,q.dz,r.dx,r.dz);if(Math.abs(den)<1e-8)continue;let dx=r.a.x-q.a.x,dz=r.a.z-q.a.z,t=cross(dx,dz,r.dx,r.dz)/den,u=cross(dx,dz,q.dx,q.dz)/den;if(t<.00001||t>.99999||u<.00001||u>.99999)continue;const x=q.a.x+t*q.dx,z=q.a.z+t*q.dz,angle=Math.acos(Math.min(1,Math.abs((q.dx*r.dx+q.dz*r.dz)/Math.sqrt(q.len2*r.len2))))*180/Math.PI,offset=Math.min(...[q.edge.a,q.edge.b,r.edge.a,r.edge.b].map(n=>Math.hypot(x-w.nodes[n].x,z-w.nodes[n].z)));if(offset>15&&angle>12&&!w.junctionAt(x,z,0))unjoined.push({x,z,edges:[q.edge.id,r.edge.id],angle});}}
const crossingTests=[];for(const n of newNodes.filter(n=>n.links.length===4)){
 const [a,b]=n.links.map(id=>w.edges[id]).filter(e=>e.a===n.id||e.b===n.id);const point=(e)=>{const ps=e.a===n.id?e.points:e.points.slice().reverse();return ps.find(v=>Math.hypot(v.x-n.x,v.z-n.z)>23)||ps.at(-1);};
 const aP=point(a),bP=point(b),rt=ctx.audit.rallyRoute(w,aP,bP);crossingTests.push({id:n.id,legs:n.links.length,routeM:fmt(rt?.length??-1),directM:fmt(Math.hypot(aP.x-n.x,aP.z-n.z)+Math.hypot(bP.x-n.x,bP.z-n.z))});
}
console.log(JSON.stringify({oldRoads:old.edges.length,newRoads:w.edges.length,oldNodes:old.nodes.length,newNodes:w.nodes.length,connected:seen.size,oldDeadEnds:old.nodes.filter(n=>n.links.length===1).length,newDeadEnds:degree.length,connectors:conn.length,addedKm:fmt(conn.reduce((n,e)=>n+e.length,0)/1000),totalKm:fmt(w.edges.reduce((n,e)=>n+e.length,0)/1000),authoredHashBefore:hash(originalShapes),authoredHashAfter:hash(sameShapes),racesHashOld:hash(tA),racesHashNew:hash(tB),identicalGrids:gridPairs,lakeHashBefore:hash(lake(old)),lakeHashAfter:hash(lake(w)),minLake:fmt(minLake),maxGrade:fmt(maxGrade),maxShoulder:fmt(maxShoulder),maxNearShoulder:fmt(maxNearShoulder),maxRoadContactError:fmt(maxRoadContactError),maxShoulderSlope:fmt(maxShoulderStep),wet,nonfinite,offRoad,contactChecks,badRoute,unjoined,criticalShoulders,crossingTests,rows},null,2));
assert.equal(wet,0);assert.equal(nonfinite,0);assert.equal(offRoad,0);assert.equal(badRoute,0);assert.equal(unjoined.length,0);assert(maxGrade<14);
