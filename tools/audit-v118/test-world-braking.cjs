/* Matched full player tick on the live procedural world road geometry, not
   flattened surface fixture. No obstacle deletion or artificial yaw. */
const fs=require('fs'),vm=require('vm'),A=require('node:assert/strict');
const old=fs.readFileSync('dist/rally-5df07c16e8b69a63.js','utf8'),current=fs.readFileSync(process.env.RALLY_TEST_SOURCE||'dist/rally.js','utf8');
function boot(s){const c={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car=works'},performance,matchMedia:()=>({matches:false}),innerWidth:1280,innerHeight:720,devicePixelRatio:1};vm.runInNewContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={Sn,RallyStage,RallyWorld,ie,Mt};})();',c);return c.q;}
const a=boot(old),b=boot(current),w=a.RallyWorld.get(),ids=['works','i20','gr','a3','bmw','ferrari','supra'],kinds=['tarmac','gravel','sand','snow'],sites=[],wrap=x=>Math.atan2(Math.sin(x),Math.cos(x)),heading=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z);
for(const kind of kinds){
 const edges=w.edges.filter(e=>e.surface===kind&&e.length>120&&e.width>=6);
 let best=null;for(const e of edges.slice(0,30))for(let i=6;i<e.points.length-7;i+=5){
  const p=e.points[i],q=e.points[i+5],past=e.points[i-5],h=heading(p,q),before=heading(past,p),s=w.sample(p.x,p.z);
  // Keep test at an actual straight, long road section, not a junction/crest.
  if(s.roadWeight<.98||s.surface!==kind)continue;
  const length=Math.hypot(p.x-q.x,p.z-q.z),score=Math.abs(wrap(before-h))*5+Math.abs(q.y-p.y)/Math.max(1,length);
  if(!best||score<best.score)best={kind,edge:e.id,pose:{x:p.x,y:p.z,heading:h},score,width:e.width};
 }
 if(!best){const e=edges[0],p=e.points[Math.floor(e.points.length*.5)],q=e.points[Math.floor(e.points.length*.5)+1];best={kind,edge:e.id,pose:{x:p.x,y:p.z,heading:heading(p,q)},width:e.width}}
 sites.push(best);
}
function run(q,id,site,brake,steer){
 q.RallyStage.activateVehicle(q.RallyStage.describeVehicle(id));const c=q.RallyWorld.createCourse(),v=new q.Sn(c);v.reset(false);c.pose={...site.pose};v._wheelMaterialV90=null;
 q.RallyWorld.updateMaterial(v);const material=c.sample.road?.surface||c.sample.surface||c.stage.worldMaterial.typ,grip=c.stage.worldMaterial.grip;
 v.vel=90/3.6;v.gear=4;v.rev=q.Mt(v.vel,v.gear);let peak=0,front=0,initial=c.pose.heading,air=0;
 for(let i=0;i<96;i++){v.tick(1/120,{turn:steer,brake,auto:false,brakeAssist:true});
  if(v.airborne)air++;
  if(v.skid?.frontCapacity){const s=v.skid;A(Math.hypot(s.frontForce/s.longGripScale,s.frontLateral)<=s.frontCapacity+1e-7);A(Math.hypot(s.rearForce/s.longGripScale,s.rearLateral)<=s.rearCapacity+1e-7);front=Math.max(front,Math.abs(s.frontContact-s.frontWheel)/Math.max(3.8,Math.abs(s.frontContact)));}
  if(v.vel>4)peak=Math.max(peak,Math.abs(Math.atan2(v.side,v.vel))*180/Math.PI);
 }
 return {yaw:wrap(c.pose.heading-initial)*180/Math.PI,speed:Math.hypot(v.vel,v.side)*3.6,peak,front,hits:v.hits,material,grip,air,position:c.pose};
}
const rows=[];for(const id of ids)for(const site of sites)for(const pedal of [.55,1]){const before=run(a,id,site,pedal,.75),after=run(b,id,site,pedal,.75);rows.push({id,site:site.kind,pedal,before,after});}
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length,sum=r=>({count:r.length,beforeYaw:mean(r.map(x=>x.before.yaw)),afterYaw:mean(r.map(x=>x.after.yaw)),beforeHits:r.reduce((n,x)=>n+x.before.hits,0),afterHits:r.reduce((n,x)=>n+x.after.hits,0),worstSideslip:Math.max(...r.map(x=>x.after.peak)),worstFrontSlip:Math.max(...r.map(x=>x.after.front)),casesImproved:r.filter(x=>x.after.yaw>x.before.yaw).length,airborneCases:r.filter(x=>x.after.air||x.before.air).length});
let overview=sum(rows);A(overview.afterYaw>overview.beforeYaw*1.1&&overview.afterHits<=overview.beforeHits&&overview.worstFrontSlip<.4);
console.log(JSON.stringify({overview,sites,byMaterial:kinds.map(kind=>({kind,...sum(rows.filter(x=>x.site===kind))})),rows},null,2));
