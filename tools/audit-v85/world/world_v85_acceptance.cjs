// Production Open World simulation, no mock vehicle motion or GPU/FPS claim.
// node world_v85_acceptance.cjs path/to/dist/rally.js (optional --assets path)
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const f=path.resolve(process.argv[2]),s=fs.readFileSync(f,'utf8'),cut=s.indexOf('var Cn='),loc={search:'?mode=world&car=works'},ctx={console,TextDecoder,URLSearchParams,URL,Math,performance,location:loc,matchMedia:()=>({matches:false}),innerWidth:1280,innerHeight:720,devicePixelRatio:1,addEventListener(){}};
vm.createContext(ctx);vm.runInContext(s.slice(0,cut)+';globalThis.q={Sn,RallyWorld,RallyWorldAssets,RallyWorldTraffic,RallyDamagePrototype,RallyStage,RallyNav};})();',ctx);
const {Sn,RallyWorld:RW,RallyWorldAssets:A,RallyWorldTraffic:T,RallyDamagePrototype:D,RallyStage:RS,RallyNav:N}=ctx.q,w=RW.get(),R=ctx.WorldRender;
const assetdir=process.argv[3]||path.join(path.dirname(f),'assets/openworld'),m=JSON.parse(fs.readFileSync(path.join(assetdir,'world-assets.json'))),a=A.parse(new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(assetdir,m.pack)))));
const dummy=()=>Object.create(null),gl=new Proxy({createBuffer:dummy,createFramebuffer:dummy,createTexture:dummy,createRenderbuffer:dummy,createVertexArray:dummy},{get:(o,k)=>k in o?o[k]:(typeof k==='string'&&k===k.toUpperCase()?0:()=>null)});
R.create(gl,w,{'world.assets':a},{small:false});
const stats={exactGrid:0,wetMapFallbacks:0,smallDepthSamples:0,deeperThanTenMetres:0,blockedSites:0,roads:0};
let maxBathError=0,lastDry;
for(let i=0;i<21;i++)for(let j=0;j<21;j++){
 const orig=w.spawnFromMap(i/20,j/20),p=w.drySpawn(orig.x,orig.z),q=w.sample(orig.x,orig.z),dry=w.sample(p.x,p.z);
 assert.equal(dry.water,false);
 if(q.water){stats.wetMapFallbacks++;assert.equal(p.adjustment,'nearest dry shore');}
 else{assert.equal(orig.x,p.x);assert.equal(orig.z,p.z);stats.exactGrid++;lastDry=p;}
}
for(const l of w.lakes){
 const lake=w.lakeAt(l.x,l.z),sample=w.sample(l.x,l.z);assert(sample.water);
 const actual=lake.waterLevel-R.driveHeight(w,l.x,l.z),err=Math.abs(actual-lake.depth);
 assert(err<.02,'bad lake-bed contact '+l.name+': '+err);maxBathError=Math.max(maxBathError,err);if(actual>10)stats.deeperThanTenMetres++;
 for(const pt of l.shoreline.filter((_,i)=>i%64===0)){
  const x=pt.x-pt.nx*2,z=pt.z-pt.nz*2,q=w.sample(x,z);
  if(q.water&&q.waterDepth<.65){assert(q.waterDepth>=0);stats.smallDepthSamples++;}
 }
}
const approx=(a,b,epsilon=.0001)=>assert(Math.abs(a-b)<=epsilon,`${a} != ${b}`);
const asPlayer=(x,z)=>{loc.search='?mode=world&car=works&x='+x+'&z='+z;const c=RW.createCourse(),car=new Sn(c);car.reset(false);return car;};
const corner=w.spawnFromMap(1,1),car=asPlayer(corner.x,corner.z),course=car.c;let remote=w.nearestRoad(corner.x,corner.z);assert(remote.distance>2500);
const before={t:16.27,hits:4,running:true,clock:16.27,worldDistance:293},place={...course.pose};
Object.assign(car,before);car.vel=27;assert(car.recover());const newpos=course.pose;assert(w.sample(newpos.x,newpos.y).onRoad);assert(!w.sample(newpos.x,newpos.y).water);
for(const [k,v] of Object.entries(before))assert.equal(car[k],v);assert.equal(car.recoveries,1);assert.equal(car.vel,0);assert.equal(car.c,course);
const off=RW.createCourse();off.pose={x:corner.x,y:corner.z,heading:0};const rew=new Sn(off);rew.c.pose={x:corner.x,y:corner.z,heading:0};D.reset(rew,false,'full');
const dmg=D.state(rew);dmg.wrecked=true;dmg.wreckTime=rew.t;rew.t+=2.99;assert(!D.repairWorld(rew));rew.t+=.02;
assert(D.repairWorld(rew));assert(w.sample(rew.c.pose.x,rew.c.pose.y).onRoad);assert(!D.state(rew).wrecked);
const l=w.lakes.find(x=>/Greenvale/i.test(x.name))||w.lakes[0],p=asPlayer(l.x,l.z);assert(!p.c.sample.water);assert(p.c.spawn.adjustment);
const dryStart={...p.c.pose};p.c.pose={x:l.x,y:l.z,heading:.1};p.c.sample=null;p.vel=62.5/3.6;p.running=true;p.tick(1/120,{gas:1,turn:0,auto:true,slide:0});assert.equal(p.recoveries,1);assert.equal(p.vel,0);assert(!p.c.sample.water);
for(let i=0;i<120;i++)p.tick(1/120,{gas:.18,auto:true,turn:0});assert.equal(p.recoveries,1);
let shallow=l.shoreline.map(a=>({x:a.x-a.nx*2,z:a.z-a.nz*2})).find(a=>{const t=w.sample(a.x,a.z);return t.water&&t.waterDepth>0&&t.waterDepth<.6;});assert(shallow);
p.c.pose={x:shallow.x,y:shallow.z,heading:0};p.c.sample=null;p.vel=1;p.tick(1/120,{gas:0,turn:0,auto:true});assert.equal(p.recoveries,1);assert(p.c.sample.water);
const houses=R.layout(w).houses;for(const house of houses.slice(0,12)){const raw=w.drySpawn(house.x,house.z),safe=D.safeMapStart(w,raw);if(safe.adjustment){assert(Math.hypot(safe.x-house.x,safe.z-house.z)>1);assert(!w.sample(safe.x,safe.z).water);stats.blockedSites++;}}
assert(stats.blockedSites>0);assert(stats.wetMapFallbacks>0&&stats.smallDepthSamples>0);
const valid=ctx.RallyWorldTraffic.create(w),long=w.edges.reduce((a,b)=>a.length>b.length?a:b),c=valid.add(long,long.length*.5,1,'bmw'),dummyPlayer={x:c.x+240,z:c.z+240,heading:0,speed:0,length:4,width:2};const sim=(weather)=>{const t=ctx.RallyWorldTraffic.create(w,{max:0,radius:1300}),car=t.add(long,long.length*.5,1,'bmw');t.update(1/60,{...dummyPlayer,weather});return car.policySpeedV85;};
const dry=sim({}),wet=sim({rain:1,wetness:1,snowCover:.8,fog:.5,extreme:{tornado:{local:1}}});assert(wet<dry);
stats.remoteRecoveryMetres=+Math.hypot(place.x-newpos.x,place.y-newpos.y).toFixed(2);stats.cameraIndependentLakeBedMaxErrorM=maxBathError;stats.doubleRecovery=false;stats.shallowCrossing=true;stats.wreckRecoveredSeconds=3.01;stats.weatherPolicy={dry,wet};
console.log(JSON.stringify(stats,null,2));

