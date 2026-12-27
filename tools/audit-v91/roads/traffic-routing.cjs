'use strict';
// Independently stress the actual production NPC solver at new connectors/junctions.
// No WebGL or synthetic vehicle motion: only deterministic traffic inputs.
const fs=require('fs'),vm=require('vm'),crypto=require('crypto'),assert=require('assert/strict');
function load(f){const src=fs.readFileSync(f,'utf8'),ctx={console,TextDecoder,URLSearchParams,URL,Math,performance,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false}),innerWidth:1920,innerHeight:1080,devicePixelRatio:1,addEventListener(){}};vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.audit={RallyWorld,RallyWorldTraffic,rallyRoute,RallyRegionalTrials};})();',ctx);return{src,ctx,w:ctx.audit.RallyWorld.get()};}
const old=load(process.argv[2]),cur=load(process.argv[3]),w=cur.w,A=cur.ctx.audit,connections=w.edges.filter(x=>x.v91Connector);assert.equal(connections.length,107);
function at(edge,d){let i=edge.points.findIndex(p=>p.distance>=d);if(i<=0)i=i<0?edge.points.length-1:1;const a=edge.points[i-1],b=edge.points[i],t=Math.max(0,Math.min(1,(d-a.distance)/(b.distance-a.distance||1)));return {x:a.x+(b.x-a.x)*t,z:a.z+(b.z-a.z)*t};}
let routeCount=0,maxEndpoint=0,routeEdges=[];for(const e of connections){
 const a=at(e,Math.min(27,e.length*.2)),b=at(e,Math.max(e.length-27,e.length*.8));
 for(const [u,v] of [[a,b],[b,a]]){const r=A.rallyRoute(w,u,v);assert(r&&Number.isFinite(r.length+r.time)&&r.points.length>1);assert(r.points.every(p=>Number.isFinite(p.x+p.z+p.m)));const off=Math.max(Math.hypot(u.x-r.points[0].x,u.z-r.points[0].z),Math.hypot(v.x-r.points.at(-1).x,v.z-r.points.at(-1).z));maxEndpoint=Math.max(maxEndpoint,off);assert(off<10,'bad connector route endpoint '+e.id);routeCount++;routeEdges.push({id:e.id,len:r.length,endpointError:off});}
}
// 64 arbitrary interregional route pairs, deterministic seed independent of route planner.
let rand=81,next=()=>((rand=(1664525*rand+1013904223)>>>0)/4294967296);for(let n=0;n<64;n++){
 const a=w.nodes[Math.floor(next()*w.nodes.length)],b=w.nodes[Math.floor(next()*w.nodes.length)];
 if(a.id===b.id)continue;const r=A.rallyRoute(w,a,b);assert(r&&Number.isFinite(r.length+r.time)&&r.length>0);routeCount++;
}
const nearNodes=w.nodes.slice(old.w.nodes.length),oldLeaves=old.w.nodes.filter(n=>n.links.length===1).map(n=>w.nodes[n.id]);
const chosen=[...nearNodes,...oldLeaves.filter((_,i)=>i%Math.max(1,Math.floor(oldLeaves.length/10))===0).slice(0,10)];
const fmt=x=>+x.toFixed(5);
function penetration(a,b){if(Math.abs(a.y-b.y)>2.7)return -Infinity;const sa=Math.sin(a.heading),ca=Math.cos(a.heading),sb=Math.sin(b.heading),cb=Math.cos(b.heading),dx=b.x-a.x,dz=b.z-a.z,cs=Math.abs(ca*cb+sa*sb),sn=Math.abs(sa*cb-ca*sb),l=a.length*.5,w=a.width*.5,L=b.length*.5,W=b.width*.5;return Math.min(l+L*cs+W*sn-Math.abs(dx*sa+dz*ca),w+W*cs+L*sn-Math.abs(dx*ca-dz*sa),L+l*cs+w*sn-Math.abs(dx*sb+dz*cb),W+w*cs+l*sn-Math.abs(dx*cb-dz*sb));}
function run(node,mode){
 const opts={max:mode==='dense'?22:0,radius:1800,seed:node.id*17+912},traffic=A.RallyWorldTraffic.create(w,opts),spawned=[];
 if(mode==='arms')for(let i=0;i<node.links.length;i++){
  const e=w.edges[node.links[i]],dist=Math.min(e.length*.67,45+i*5),dir=e.a===node.id?-1:1,s=dir<0?dist:e.length-dist,c=traffic.add(e,s,dir,i%3===0?'ferrari':'bmw');
  if(c)spawned.push(c.id);
 }
 let steps=0,samples=0,pairs=0,maxPen=0,maxMove=0,maxHeadingErr=0,nearNew=0,collisions=[],stalls=[],nan=0,observed=new Set(),lastPos=new Map();const player={x:node.x+200,z:node.z+140,heading:1.75,speed:0,length:4,width:1.8,weather:{wetness:.25,snowCover:0}};
 for(let i=0;i<60*60;i++){
  traffic.update(1/60,player);steps++;
  if(i%6!==0)continue;
  const cars=traffic.cars();
  for(const c of cars){samples++;observed.add(c.id);if(![c.x,c.z,c.y,c.heading,c.speed,c.s].every(Number.isFinite)){nan++;continue;}
   if(c.edge.v91Connector)nearNew++;
   const prior=lastPos.get(c.id);if(prior){const m=Math.hypot(c.x-prior.x,c.z-prior.z);maxMove=Math.max(maxMove,m);if(m>.1&&c.speed>1){let h=Math.atan2(c.x-prior.x,c.z-prior.z)-c.heading;h=Math.abs(Math.atan2(Math.sin(h),Math.cos(h)));maxHeadingErr=Math.max(maxHeadingErr,h);}prior.still=m<.03?prior.still+1:0;prior.x=c.x;prior.z=c.z;if(prior.still===250)stalls.push({id:c.id,seconds:i/60,edge:c.edge.id});}
   else lastPos.set(c.id,{still:0,x:c.x,z:c.z});
  }
  for(let a=0;a<cars.length;a++)for(let b=a+1;b<cars.length;b++){pairs++;const pen=penetration(cars[a],cars[b]);if(pen>maxPen)maxPen=pen;if(pen>.035&&collisions.length<15)collisions.push({a:cars[a].id,b:cars[b].id,penetration:pen,t:i/60,edges:[cars[a].edge.id,cars[b].edge.id]});}
 }
 const stats=traffic.stats();const result={node:node.id,degree:node.links.length,mode,seeded:spawned.length,cars:stats.cars,transitions:stats.transitions,spawns:stats.spawns,observed:observed.size,steps,samples,pairs,maxPenM:fmt(maxPen),maxStepM:fmt(maxMove),headingVsTravelMaxDeg:fmt(maxHeadingErr*180/Math.PI),newRoadPoseSamples:nearNew,overlaps:collisions,stopped25sec:stalls,nonfinite:nan};console.error(JSON.stringify(result));return result;
}
const results=chosen.map(n=>run(n,'arms'));for(const n of nearNodes.filter(x=>x.links.length>=4).slice(0,3))results.push(run(n,'dense'));
const agg={runtimeSHA:crypto.createHash('sha256').update(cur.src).digest('hex'),scope:'production NPC updates 60Hz, samples every 0.1s, fixed initial seed, deliberate approach and background density stress; no rendered player motion or physical FPS',routeCount,maxEndpointErrorM:maxEndpoint,connectors:connections.length,trafficScenarios:results.length,samplePoses:results.reduce((a,x)=>a+x.samples,0),pairTests:results.reduce((a,x)=>a+x.pairs,0),newRoadPoseSamples:results.reduce((a,x)=>a+x.newRoadPoseSamples,0),maxPenM:Math.max(...results.map(x=>x.maxPenM)),nonfinite:results.reduce((a,x)=>a+x.nonfinite,0),overlapScenarios:results.filter(x=>x.overlaps.length).length,zeroTransition:results.filter(x=>x.seeded>=2&&!x.transitions).map(x=>x.node),roadRoutes:routeEdges,results};
console.log(JSON.stringify(agg,null,2));
