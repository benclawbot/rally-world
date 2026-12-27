// Actual German half-timber at the audited world coordinate; plus airborne two-car contacts.
const vm=require('vm'),fs=require('fs'),p=require('path'),z=require('zlib'),A=require('assert/strict');
const [, ,candidate,base,assets]=process.argv;
function check(file){
const src=fs.readFileSync(file,'utf8'),cut=src.indexOf('var Cn=');
const ctx={console,TextDecoder,URLSearchParams,location:{search:'?mode=world&car=ferrari&x=8021.49&z=1091.94'},performance,matchMedia:()=>({matches:false}),innerWidth:960,innerHeight:540,devicePixelRatio:1,addEventListener(){},atob:b=>Buffer.from(b,'base64').toString('binary')};
vm.runInNewContext(src.slice(0,cut)+';globalThis.q={Sn,RallyStage,RallyWorld,RallyWorldTraffic,RallyWorldAssets,WorldRender};})();',ctx);
const q=ctx.q,w=q.RallyWorld.get(),tr=q.RallyWorldTraffic.active(w),meta=JSON.parse(fs.readFileSync(p.join(assets,'openworld/world-assets.json'))),rows=z.gunzipSync(fs.readFileSync(p.join(assets,'openworld',meta.pack)));
const models=q.RallyWorldAssets.parse(new Uint8Array(rows));
const gl=new Proxy({createBuffer:()=>({}),createFramebuffer:()=>({}),createTexture:()=>({}),createRenderbuffer:()=>({}),createVertexArray:()=>({})},{get:(o,k)=>k in o?o[k]:(typeof k==='string'&&k===k.toUpperCase()?0:()=>null)});
q.WorldRender.create(gl,w,{'world.assets':models},{small:false});
const house=q.WorldRender.colliders(w,8021.494,1091.942,18).find(o=>o.kind==='house'&&Math.hypot(o.x-8021.494,o.z-1091.942)<.2);
A(house,'actual previously failing house not found');const {x,z:zz,y,heading:a,scale,bounds:b}=house;
const xlocal=(b[0][0]+b[1][0])*.5*scale,ylocal=b[0][1]*scale-2.35+.18,px=x+Math.cos(a)*xlocal-Math.sin(a)*ylocal,pz=zz+Math.sin(a)*xlocal+Math.cos(a)*ylocal,ground=q.WorldRender.driveHeight(w,px,pz);
const result={asset:house.asset,x,z:zz,verticalBounds:b.map(k=>k[2]*scale),sample:[]};
for(const air of [0,1.79,1.81,3,5,Math.max(11,y+b[1][2]*scale-ground+1)]){
 const c=q.RallyWorld.createCourse(),g=new q.Sn(c);c.pose={x:px,y:pz,heading:-a};g.vel=20;g.d=g.lat=g.yaw=g.side=g.slip=0;g.airborne=air>0;g.air=air;g.airWorld=ground+air;g.airV=0;
 q.RallyWorld.contact(g,1/120);result.sample.push({air,impact:g.lastImpactKind??null,speedKmh:g.vel*3.6});
}
// Actual contact solver with representative player/NPC profiles on a controlled flat plane.
for(const air of [.2,1.23,1.50,3]){
 const c=q.RallyWorld.createCourse(),g=new q.Sn(c),pose=c.pose={x:0,y:0,heading:0};c._pointsPose=pose;c._points=new Map([['0:0',[0,0,0,0,0,10000]]]);c._contactCache={x:0,y:0,objects:[]};
 g.vel=20;g.d=g.lat=g.yaw=g.side=g.slip=0;g.airborne=true;g.air=g.airWorld=air;g.airV=0;
 const npc={id:17,kind:'bmw',vehicleKind:'bmw',x:0,z:4,y:0,heading:0,trafficHeading:0,length:4.67,width:1.88,speed:0,vx:0,vz:0,omega:0,r:.94};tr.cars=()=>[npc];tr.contacts=()=>[{...npc,kind:'traffic'}];q.RallyWorld.contact(g,1/120);(result.npc??=[]).push({air,impact:g.lastImpactKind??null,speedKmh:g.vel*3.6});
}
return result;}
const b=check(base),v=check(candidate);
A.equal(b.sample[1].impact,'house');A.equal(b.sample[2].impact,null);
for(const s of v.sample.slice(0,-1))A.equal(s.impact,'house');A.equal(v.sample.at(-1).impact,null,'clear roof completely');A(v.npc.slice(0,2).every(s=>s.impact==='traffic')&&v.npc.slice(2).every(s=>s.impact===null));
console.log(JSON.stringify({baseline:b,candidate:v},null,2));
