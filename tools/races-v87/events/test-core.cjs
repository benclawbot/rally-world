'use strict';
const assert=require('node:assert/strict'),fs=require('fs'),vm=require('vm');
const file=process.argv[2]||'dist/rally.js',src=fs.readFileSync(file,'utf8'),cut=src.indexOf(';function Es(r,e,t)');
assert(cut>0);const env=vm.createContext({console,TextDecoder,URLSearchParams,URL,performance,atob,location:{search:''},matchMedia:()=>({matches:false})});
// Execute the actual source up to the browser boot; route construction now
// depends on the production shared graph router for multi-edge endurance.
vm.runInContext(src.slice(0,cut)+';})();',env);
const api=env.RallyRegionalTrials,world=env.WorldGeography.create(61),all=api.routes(world),routes=all.filter(r=>!r.endurance),endurance=all.filter(r=>r.endurance),store=new Map(),session=api.createSession({getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)}),out=[];
assert.equal(all.length,11);assert.equal(endurance.length,3);
for(const r of endurance){assert(r.length>=10000&&r.length<=20000);assert(r.gates.length>200);assert.throws(()=>api.grid(world,r,'duel'));const grid=api.grid(world,r,'solo');assert(world.nearestRoad(grid.player.x,grid.player.z).distance<1);}
const config={car:'works',mode:'solo',difficulty:'sport',damage:'surface',condition:'dry',gearbox:'auto',brakeAssist:true,steering:0,balance:0};
assert.equal(routes.length,8);assert.equal(api.difficulties.length,5);
for(const r of routes){const edge=world.authoredEdge?.(r.edge)||world.edges[r.edge],grid=api.grid(world,r),a=grid.player,b=grid.rival,sep=Math.hypot(a.x-b.x,a.z-b.z);assert(sep>2.65&&r.length>1500);for(const p of [a,b]){const n=world.nearestRoad(p.x,p.z,20);assert.equal(n.edge.v91OriginalId??n.edgeId,edge.id);assert(n.distance+1.15<edge.width/2);for(const near of [-2.4,2.4])for(const side of [-1.05,1.05]){const x=p.x+Math.sin(p.heading)*near+Math.cos(p.heading)*side,z=p.z+Math.cos(p.heading)*near-Math.sin(p.heading)*side;assert(world.sample(x,z).roadWeight>.85,'grid footprint '+r.id)}}
 session.arm(r,config);session.start();for(let j=0;j<359;j++)assert(session.countdown(1/120));assert.equal(session.state.phase,'countdown');session.countdown(1/120);assert.equal(session.state.phase,'running');assert.equal(session.state.elapsed,0);
 const sign=Math.sign(r.to-r.from),speed=22,step=1/120,point=m=>api.atEdge(edge,r.from+sign*m);let prev=point(-8),steps=0;
 for(let m=-8+speed*step;m<=r.length+speed*step;m+=speed*step){let p=point(m),s=session.tick(prev,p,step,step);prev=p;steps++;if(s==='finished'){session.finish('FINISHED');break;}}
 const e=session.state;assert.equal(e.phase,'finished',r.id);assert.equal(e.next,r.gates.length);assert.equal(e.record,true);assert(Math.abs(e.elapsed-(r.length+8)/speed)<.05);assert.equal(session.read(r,config),e.best);
 for(const field of [{car:'gr'},{damage:'full'},{condition:'snow'},{mode:'duel'},{steering:1}])assert.equal(session.read(r,{...config,...field}),null);
 session.arm(r,config);session.start();session.countdown(3);const back=point(-9),front=point(-8);session.tick(front,back,step,step);assert.equal(session.state.next,0);session.tick(back,point(5),step,step);assert.equal(session.state.next,0);assert(!session.state.valid);assert.match(session.state.reason,/Discontinuous/);
 session.arm(r,config);session.start();session.countdown(3);session.tick(front,front,step,step+.1,true);assert(!session.state.valid);assert(session.state.elapsed>.1);session.invalidate('Recovered car');assert(!session.state.record);
 out.push({id:r.id,length:r.length,checkpoints:r.gates.length,width:edge.width,separation:sep,grid,time:e.elapsed});session.cancel();
}
assert.equal(store.size,8);console.log(JSON.stringify({passed:true,routes:out},null,2));
