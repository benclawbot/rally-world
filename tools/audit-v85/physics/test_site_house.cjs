// Actual German half-timber at the audited historical world coordinate; plus airborne two-car contacts.
// V91 expands the procedural village frontage. Require matching actual rendered/collider geometry at the historical anchor or explicitly verify regenerated same-settlement tall house, with the original fixed V90 proof retained.
const vm=require('vm'),fs=require('fs'),p=require('path'),z=require('zlib'),A=require('assert/strict');
const [, ,candidate,base,assets,preExpansionArg]=process.argv;
function check(file,relocation=null){
const src=fs.readFileSync(file,'utf8'),cut=src.indexOf('var Cn=');
const ctx={console,TextDecoder,URLSearchParams,location:{search:'?mode=world&car=ferrari&x=8021.49&z=1091.94'},performance,matchMedia:()=>({matches:false}),innerWidth:960,innerHeight:540,devicePixelRatio:1,addEventListener(){},atob:b=>Buffer.from(b,'base64').toString('binary')};
vm.runInNewContext(src.slice(0,cut)+';globalThis.q={Sn,RallyStage,RallyWorld,RallyWorldTraffic,RallyWorldAssets,WorldRender};})();',ctx);
const q=ctx.q,w=q.RallyWorld.get(),tr=q.RallyWorldTraffic.active(w),meta=JSON.parse(fs.readFileSync(p.join(assets,'openworld/world-assets.json'))),rows=z.gunzipSync(fs.readFileSync(p.join(assets,'openworld',meta.pack)));
const models=q.RallyWorldAssets.parse(new Uint8Array(rows));
const gl=new Proxy({createBuffer:()=>({}),createFramebuffer:()=>({}),createTexture:()=>({}),createRenderbuffer:()=>({}),createVertexArray:()=>({})},{get:(o,k)=>k in o?o[k]:(typeof k==='string'&&k===k.toUpperCase()?0:()=>null)});
q.WorldRender.create(gl,w,{'world.assets':models},{small:false});
const ox=8021.494,oz=1091.942,ix=Math.floor(ox/256),iz=Math.floor(oz/256),atAnchor=o=>o.kind==='house'&&Math.hypot(o.x-ox,o.z-oz)<.2;
let house=q.WorldRender.colliders(w,ox,oz,18).find(atAnchor),rendered=q.WorldRender.features(w,ix,iz,models).find(atAnchor),repl=null;
A.equal(!!house,!!rendered,'Historical house render/collision parity');
if(!house&&relocation){
 // This is a genuine regenerated village plot, not permission to skip an
 // absent collider/mesh. Require admitted expansion inside original village.
 const settlement=w.settlements.find(s=>s.id===relocation.settlementId);A(settlement,'Original settlement missing');
 const connector=w.querySegments(settlement.x-settlement.radius,settlement.z-settlement.radius,settlement.x+settlement.radius,settlement.z+settlement.radius).find(e=>e.edge.v91Connector&&Math.hypot((e.a.x+e.b.x)*.5-settlement.x,(e.a.z+e.b.z)*.5-settlement.z)<settlement.radius);A(connector,'No new connector inside original village; refuse to relocate regression fixture');
 const replacements=[];for(let i=ix-1;i<=ix+1;i++)for(let j=iz-1;j<=iz+1;j++)for(const o of q.WorldRender.features(w,i,j,models))if(o.kind==='house'&&o.asset===relocation.asset&&o.settlementId===relocation.settlementId&&o.bounds[1][2]*o.scale>=relocation.verticalBounds[1]&&Math.hypot(o.x-ox,o.z-oz)<180)replacements.push(o);
 replacements.sort((a,b)=>Math.hypot(a.x-ox,a.z-oz)-Math.hypot(b.x-ox,b.z-oz));rendered=replacements[0];A(rendered,'No equally tall actual same-model house in original village');
 house=q.WorldRender.colliders(w,rendered.x,rendered.z,18).find(o=>o.kind==='house'&&Math.hypot(o.x-rendered.x,o.z-rendered.z)<.001);A(house,'Actual replacement rendered house lacks collider');
 repl={historicalAnchorRenderAndColliderAbsent:true,newConnector:connector.edge.id,settlementId:relocation.settlementId,displacementM:Math.hypot(house.x-ox,house.z-oz)};
}
A(house&&rendered,'actual previously failing house not found');A.equal(house.asset,rendered.asset,'Rendered/collision asset identity');A.equal(JSON.stringify(house.bounds),JSON.stringify(rendered.bounds),'Rendered/collision bounds identity');const {x,z:zz,y,heading:a,scale,bounds:b}=house;
const xlocal=(b[0][0]+b[1][0])*.5*scale,ylocal=b[0][1]*scale-2.35+.18,px=x+Math.cos(a)*xlocal-Math.sin(a)*ylocal,pz=zz+Math.sin(a)*xlocal+Math.cos(a)*ylocal,ground=q.WorldRender.driveHeight(w,px,pz);
const result={asset:house.asset,x,z:zz,settlementId:house.settlementId,verticalBounds:b.map(k=>k[2]*scale),relocation:repl,sample:[]};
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
const b=check(base);
A.equal(b.sample[1].impact,'house');A.equal(b.sample[2].impact,null);
function assertCorrected(v){for(const s of v.sample.slice(0,-1))A.equal(s.impact,'house');A.equal(v.sample.at(-1).impact,null,'clear roof completely');A(v.npc.slice(0,2).every(s=>s.impact==='traffic')&&v.npc.slice(2).every(s=>s.impact===null));}
const expanded=fs.readFileSync(candidate,'utf8').includes('v91Connector');let previous=null;
if(expanded){const preExpansion=preExpansionArg||p.join(p.dirname(candidate),'rally-d217b26197f7e975.js');A(fs.existsSync(preExpansion),'Missing historical V90 actual-house corrected control');previous=check(preExpansion);assertCorrected(previous);}
const v=check(candidate,previous);assertCorrected(v);
console.log(JSON.stringify({baseline:b,preExpansionCorrected:previous,candidate:v},null,2));
