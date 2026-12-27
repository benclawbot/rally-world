'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),zlib=require('node:zlib');
const source=path.resolve(process.argv[2]),canonical=path.resolve(process.argv[3]),src=fs.readFileSync(source,'utf8'),ctx={console,TextDecoder,URLSearchParams,Math,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false}),innerWidth:1920,innerHeight:1080,devicePixelRatio:1,addEventListener(){}};
vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.audit={Sn,RallyWorld,Greenvale,RallyWorldAssets,RallyStage};})();',ctx);const {Sn,RallyWorld:W,Greenvale:E,RallyWorldAssets:A}=ctx.audit;const w=W.get(),R=ctx.WorldRender,base=path.join(canonical,'dist/assets/openworld'),meta=JSON.parse(fs.readFileSync(path.join(base,'world-assets.json'))),assets=A.parse(new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(base,meta.pack)))));const dummy=()=>Object.create(null),gl=new Proxy({createBuffer:dummy,createFramebuffer:dummy,createTexture:dummy,createRenderbuffer:dummy,createVertexArray:dummy},{get:(o,k)=>k in o?o[k]:(typeof k==='string'&&k===k.toUpperCase()?0:()=>null)});R.create(gl,w,{'world.assets':assets},{small:false});
const Trials=ctx.RallyRegionalTrials,r=ctx.RallyTrialRival,traffic=ctx.RallyWorldTraffic.active(w);
const data=[];const dt=1/(+process.env.HZ||120);
function grid(t){
 const e=w.authoredEdge?.(t.edge)||w.edges[t.edge],dir=Math.sign(t.to-t.from),d=t.from-dir*8,p=Trials.atEdge(e,d),a=Trials.atEdge(e,d-dir*2.7),b=Trials.atEdge(e,d+dir*2.7),h=Math.atan2(b.x-a.x,b.z-a.z);
 return {rival:{x:p.x-1.45*Math.cos(h),z:p.z+1.45*Math.sin(h),heading:h},player:{x:p.x+1.45*Math.cos(h),z:p.z-1.45*Math.sin(h),heading:h}};
}

const TrialsAll=Trials.routes(w);
const tuning=Object.keys(r.levels);

let gridReport=[];
for(const trial of TrialsAll){
 const gg=grid(trial),c={c:{world:w,pose:{x:gg.player.x,y:gg.player.z,heading:gg.player.heading},weather:{wetness:0,snowCover:0}},vel:0};r.start(c,trial,'sport',gg);const n=traffic.cars()[0],d=ctx.audit.RallyStage.sedan;const nearest=w.nearestRoad(n.x,n.z),pn=w.nearestRoad(gg.player.x,gg.player.z);
 const margin=nearest.edge.width*.5-nearest.distance-n.width*.5;
 const separation=Math.hypot(n.x-gg.player.x,n.z-gg.player.z)-(n.width+1.9)*.5;
 const nq=traffic.contacts(n.x,n.z,n.y,6),vis=traffic.visible(n.x,n.z,45,2);
 gridReport.push({id:trial.id,roadWidth:nearest.edge.width,margin,separation,visible:vis.length,contacts:nq.length,stationary:n.speed===0});
 if(margin<.25||separation<.2||nq.length!==1||vis.length!==1)throw Error('grid');r.stop(c);
}
const trial=TrialsAll.find(t=>t.id==='lake-shore'),gg=grid(trial);
const c=W.createCourse(),g=new Sn(c);g.reset(false);
g.vel=19;g.gear=3;let h=gg.rival.heading;c.pose={x:gg.rival.x-12*Math.sin(h),y:gg.rival.z-12*Math.cos(h),heading:h};r.start(g,trial,'rookie',gg);
let col=null,maxOverlap=0,after=null,prior=r.status();
for(let i=0;i<180;i++){
 g.tick(1/120,{turn:0,gas:.9,auto:true});const s=r.tick(g,1/120);
 if(g.lastTrafficImpact&&!col){col={tick:i,driverBefore:g.lastTrafficImpact.preA,driverAfter:g.lastTrafficImpact.postA,opponentBefore:g.lastTrafficImpact.preB,opponentAfter:g.lastTrafficImpact.postB,normal:g.lastTrafficImpact.normalImpulse,postKmh:g.vel*3.6};}
 if(i===179)after={npc:s,playerKmh:g.vel*3.6,hits:g.hits};
 prior=s;
}

r.stop(g);
const graphSpawn=(station,kind)=>{const e=w.edges.find(x=>(x.v91OriginalId??x.id)===trial.edge&&station>=(x.v91StationStart??0)&&station<=(x.v91StationStart??0)+x.length);if(!e)throw Error('Missing local graph receiver');return traffic.add(e,station-(e.v91StationStart??0),Math.sign(trial.to-trial.from),kind)};
const near=graphSpawn(trial.from+8,'bmw');
const far=graphSpawn(trial.from+120,'ferrari');
const farPose=far?JSON.stringify([far.x,far.z,far.heading]):null;
if(!near||!far)throw Error('fixture traffic spawn');
const p=g.c.pose;
r.closeCourse(g);let closed={cars:traffic.cars().length,visible:traffic.visible(far.x,far.z,80).length,contacts:traffic.contacts(far.x,far.z,far.y,8).length,status:r.status().active};traffic.update(.1,{x:p.x,z:p.y,heading:p.heading,speed:0});closed.unchanged=farPose===JSON.stringify([far.x,far.z,far.heading]);
r.stop(g);closed.restoredSameObject=traffic.cars().includes(far);closed.withoutRival=!traffic.cars().some(o=>o.id<0);
console.log(JSON.stringify({gridReport,col,after,residual:traffic.cars().length,active:r.status().active,closed},null,2));
if(!col||!col.driverBefore||col.normal<=0||r.status().active||traffic.cars().some(o=>o.id<0)||closed.cars||closed.visible||closed.contacts||!closed.unchanged||!closed.restoredSameObject||!closed.withoutRival)throw Error('contact or release failure');
