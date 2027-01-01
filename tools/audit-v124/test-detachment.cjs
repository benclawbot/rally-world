'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),{performance}=require('perf_hooks');
const [file,assets]=process.argv.slice(2),s=fs.readFileSync(file,'utf8'),base=JSON.parse(fs.readFileSync(assets+'/course.json'));
const c={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false})};
vm.runInNewContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.qa={Sn,ie,RallyStage,RallyDamagePrototype,RallyCompetitionV124,RallyDetachedWheelV124};})();',c);
const {Sn,RallyStage:stage,RallyDamagePrototype:damage,RallyCompetitionV124:comp,RallyDetachedWheelV124:debris}=c.qa;
const ids=['works','a3','gr','i20','bmw','ferrari','supra'];
function begin(id,enabled=true,mode='full'){stage.activateVehicle(stage.describeVehicle(id));comp.configure({enabled},false);damage.setMode(mode);const road=Array.from({length:2000},(_,n)=>[0,n-50,0,0,0,12]),course={...base,stage:{id:'detachment-test',typ:'ger',world:true,worldMaterial:{grip:.95,rough:.1}},length:1900,road,solid:[],heightAt:(x,y)=>.01*Math.sin(y*.1)};const g=new Sn(course);g.reset(false);g.d=100;g.vel=40;g.t=2;return g;}
function collision(g,wheel,closing=48){const x=wheel%2?stage.sedan.track:-stage.sedan.track,y=wheel<2?-stage.sedan.half:stage.sedan.half;const zone=['rl','rr','fl','fr'][wheel],cx=x-.02,cy=g.d+y+.08;
 const shape={kind:'curb',b:[cx-.1,cx+.1,cy-.1,cy+.1,.10,.32],p:[[cx-.1,cy-.1],[cx+.1,cy-.1],[cx+.1,cy+.1],[cx-.1,cy+.1]]};
 // Same geometry-derived evidence as normal stage contact.
 damage.stageContact(g,shape,[0,g.d,0],x,y,0,-1,0,0,closing,0);
 return damage.state(g);
}
function transform(m,x,y,z){return [m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14]];}
const report={cars:[],assertions:0};
for(const id of ids){
 for(let wheel=0;wheel<4;wheel++){
  const g=begin(id),before=g.frame(16/9,'chase'),t0=performance.now(),st=collision(g,wheel),elapsed=performance.now()-t0;
  assert.equal(st.detachedMask,1<<wheel,id+' wheel '+wheel+' evidence '+JSON.stringify(st.lastContact));assert.equal(st.detached,1);assert(st.wrecked);assert(st.pieces.length===1);assert.equal(st.pieces[0].trajectory.length,73*4);
  const p=st.pieces[0],trace=p.trajectory,r=p.r;
  for(let i=0;i<trace.length;i+=4){assert(trace[i+2]>=g.c.heightAt(trace[i],trace[i+1])+r-1e-8);assert(Math.hypot(trace[i]-trace[0],trace[i+1]-trace[1])<=7.000001);report.assertions+=2;}
  for(const time of [0,.25,.65,1.2]){
   g.t=p.t+time;const frame=g.frame(16/9,'chase');const local=transform(frame.vehicle.tyre[wheel],...p.center),world=transform(frame.vehicle.model,...local),expected=debris.at(p,time);
   for(let j=0;j<3;j++)assert(Math.abs(world[j]-expected[j])<.001,id+' detached transformed center');
   const mask=st.detachedMask;st.detachedMask=0;const intact=g.frame(16/9,'chase');st.detachedMask=mask;for(let j=0;j<4;j++)if(j!==wheel)assert.deepEqual([...frame.vehicle.tyre[j]],[...intact.vehicle.tyre[j]]);assert.deepEqual([...frame.vehicle.model],[...intact.vehicle.model]);
   report.assertions+=6;
  }
  const snap=damage.snapshot(g);assert.equal(snap.pieces[0],p);assert(Object.isFrozen(p.trajectory));damage.reset(g,false);assert(!damage.state(g).detachedMask);
  report.cars.push({id,wheel,ms:elapsed,triangleRole:wheel+1,maxTravel:Math.hypot(trace.at(-4)-trace[0],trace.at(-3)-trace[1]),groundContacts:trace.filter((z,i)=>i%4===2&&Math.abs(z-g.c.heightAt(trace[i-2],trace[i-1])-r)<1e-6).length});report.assertions+=8;
 }
}
let g=begin('works',false),st=collision(g,2);assert.equal(st.detachedMask,0);
g=begin('works',true,'surface');st=collision(g,2);assert.equal(st.detachedMask,0);
g=begin('works');st=collision(g,2,15);assert.equal(st.detachedMask,0);report.assertions+=3;
console.log(JSON.stringify(report,null,2));
