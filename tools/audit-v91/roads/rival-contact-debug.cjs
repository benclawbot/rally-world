'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),zlib=require('node:zlib');
function instrument(raw){
 let s=raw;const one=(a,b)=>{if(s.split(a).length!==2)throw Error('instrument anchor '+a);s=s.replace(a,b)};
 one("let hit=null;const test=(B)=>{const a=hitTest(A,B,dx,dz,0,0,margin);if(a&&(!hit||a.t<hit.t))hit=a;};","let hit=null,objectHit=null;const test=(B,obstacle)=>{const a=hitTest(A,B,dx,dz,0,0,margin);if(a&&(!hit||a.t<hit.t)){hit=a;objectHit=obstacle;}};"); 
 one("test(rect(o.x+cs*lx-sn*lz,o.z+sn*lx+cs*lz,-o.heading,(b[0]-a[0])*.5*s,(b[1]-a[1])*.5*s));","test(rect(o.x+cs*lx-sn*lz,o.z+sn*lx+cs*lz,-o.heading,(b[0]-a[0])*.5*s,(b[1]-a[1])*.5*s),o);");
 one("}else if(o.r>.13)test(rect(o.x,o.z,0,o.r,o.r));","}else if(o.r>.13)test(rect(o.x,o.z,0,o.r,o.r),o);");
 one("test(rect(p.x,p.y,p.heading,d[0],d[1],d[2]));","test(rect(p.x,p.y,p.heading,d[0],d[1],d[2]),{kind:'player',...p});");
 one(" return hit;\n}\nfunction tick(car,dt){\n const q=run;"," if(hit)globalThis.auditRivalContact={x,z,h,dx,dz,dh,dt,progress:q.m,clock:q.clock,speed:n.speed,hit,obstacle:objectHit};\n return hit;\n}\nfunction tick(car,dt){\n const q=run;");return s;
}
const source=path.resolve(process.argv[2]),canonical=path.resolve(process.argv[3]),src=instrument(fs.readFileSync(source,'utf8')),ctx={console,TextDecoder,URLSearchParams,Math,location:{search:'?mode=world&car='+(process.env.CAR||'works')},matchMedia:()=>({matches:false}),innerWidth:1920,innerHeight:1080,devicePixelRatio:1,addEventListener(){}};
vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.audit={Sn,RallyWorld,Greenvale,RallyWorldAssets,RallyStage};})();',ctx);const {Sn,RallyWorld:W,Greenvale:E,RallyWorldAssets:A}=ctx.audit;const w=W.get(),R=ctx.WorldRender,base=path.join(canonical,'dist/assets/openworld'),meta=JSON.parse(fs.readFileSync(path.join(base,'world-assets.json'))),assets=A.parse(new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(base,meta.pack)))));const dummy=()=>Object.create(null),gl=new Proxy({createBuffer:dummy,createFramebuffer:dummy,createTexture:dummy,createRenderbuffer:dummy,createVertexArray:dummy},{get:(o,k)=>k in o?o[k]:(typeof k==='string'&&k===k.toUpperCase()?0:()=>null)});R.create(gl,w,{'world.assets':assets},{small:false});
const Trials=ctx.RallyRegionalTrials,r=ctx.RallyTrialRival,traffic=ctx.RallyWorldTraffic.active(w);
const data=[];const dt=1/(+process.env.HZ||120);
function grid(t){
 const e=w.authoredEdge?.(t.edge)||w.edges[t.edge],dir=Math.sign(t.to-t.from),d=t.from-dir*8,p=Trials.atEdge(e,d),a=Trials.atEdge(e,d-dir*2.7),b=Trials.atEdge(e,d+dir*2.7),h=Math.atan2(b.x-a.x,b.z-a.z);
 return {rival:{x:p.x-1.45*Math.cos(h),z:p.z+1.45*Math.sin(h),heading:h},player:{x:p.x+1.45*Math.cos(h),z:p.z-1.45*Math.sin(h),heading:h}};
}
const trials=Trials.routes(w).filter(t=>!process.env.TRIAL||t.id===process.env.TRIAL),levels=Object.keys(r.levels).filter(t=>!process.env.LEVEL||t===process.env.LEVEL);
for(const trial of trials){
 for(const level of levels){
  const g=grid(trial),car={c:{world:w,pose:{x:g.player.x,y:g.player.z,heading:g.player.heading},weather:{wetness:+process.env.WET||0,snowCover:+process.env.SNOW||0}},vel:0};r.start(car,trial,level,g);
  const old=traffic; if(traffic.cars().length!==1||!traffic.cars()[0])throw Error('Missing rival');
  let s=r.status(),peak=0,maxDelta=0,maxHeading=0,stuck=0,last=0,roadOff=0,wrong=0,maxErr=0,prior=s,oldGate=0,gateError=0,stalledAt=null;
  for(let i=0;i<480/dt;i++){
   s=r.tick(car,dt);if(s.collisions>prior.collisions)console.error('CONTACT '+JSON.stringify(ctx.auditRivalContact));peak=Math.max(peak,s.speed);const n=ctx.RallyTrialRival.carsFor(w)[0];
   if(i%30===0){const nearest=w.nearestRoad(n.x,n.z);if(nearest.distance>nearest.edge.width*.5)roadOff+=30*dt;maxErr=Math.max(maxErr,nearest.distance);}
   const disp=Math.hypot(s.x-prior.x,s.z-prior.z);maxDelta=Math.max(maxDelta,disp);maxHeading=Math.max(maxHeading,Math.abs(Math.atan2(Math.sin(s.heading-prior.heading),Math.cos(s.heading-prior.heading))));
   if(s.next<oldGate)throw Error('checkpoint rewind');oldGate=s.next;
   if(s.progress<prior.progress-.001)wrong+=dt;prior=s;
   if(s.progress>last+.5){last=s.progress;stuck=0;}else stuck+=dt;
   if(stuck>30&&!s.finished){stalledAt={x:s.x,z:s.z,heading:s.heading,speed:s.speed,m:s.progress,gates:s.next};break;}
   if(s.finished)break;
  }
  const row={trial:trial.id,level,finish:s.finished,time:+s.elapsed.toFixed(3),progress:+s.progress.toFixed(2),gates:s.next,expectedGates:trial.gates.length,peakKmh:+(peak*3.6).toFixed(1),offRoadSecs:+roadOff.toFixed(3),maxErr:+maxErr.toFixed(2),maxStep:+maxDelta.toFixed(3),maxYawDeg:+(maxHeading*180/Math.PI).toFixed(2),contacts:s.collisions,wrongWay:+wrong.toFixed(2),stalledAt};console.error(JSON.stringify(row));data.push(row);r.stop(car);
  if(old.cars().length!==0||r.status().active)throw Error('Resident traffic or rival leak');
 }
}
if(process.env.ASSERT==='1'){
 if(!data.length||data.some(x=>!x.finish||x.gates!==x.expectedGates||x.wrongWay>0))throw Error('Incomplete or wrong-way rival route');
 if(!process.env.TRIAL&&!process.env.LEVEL){if(data.length!==40)throw Error('Expected 40 route/level results');for(let i=0;i<40;i+=5)for(let j=i+1;j<i+5;j++)if(!(data[j-1].time>data[j].time))throw Error('Difficulty must be monotonic: '+data[j].trial);}
}
console.log(JSON.stringify(data,null,2))
