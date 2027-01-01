'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const path=process.argv[2]||'dist/rally.js',src=fs.readFileSync(path,'utf8');
const box={TextDecoder,URLSearchParams,console,location:{search:'?car=works'},performance};
const cut=src.indexOf('var bl=["cabin"');assert(cut>0);
vm.runInNewContext(src.slice(0,cut)+';globalThis.qa={Tn,rallyWiperMotorV85,rallyWiperPoseV85,rallyWiperRest,rallyWiperPeriod,rallyGlassStateV120,rallyWiperBoundsV122,rallyWiperTouchesV122,rallyWiperExtension};})();',box);
const {Tn,rallyWiperMotorV85:motor,rallyWiperPoseV85:pose,rallyWiperRest:rest,rallyWiperPeriod:period,rallyGlassStateV120:state}=box.qa;
const array=x=>Array.from(x);
let checks=0;
for(const dynamic of [false,true]){
 const owner={},sheet=new Tn(dynamic);sheet.intensity=0;
 for(let i=0;i<=600;i++){
  const t=i/60,m=motor(owner,t,0,dynamic),p=pose(m,t);
  assert.equal(m.mode,'parked');assert.equal(p.rate,0);assert.equal(p.angle,rest().angle);
  const L=sheet.advance(t,22,.05,{motor:m,forward:22,side:0});
  assert.equal(L.length,0);assert.deepEqual(array(state({glassMotion:{motor:m},t},0,L.length)),[0,0,0,0]);checks++;
 }
}
const wetOwner={},sheet=new Tn(true);sheet.intensity=1;let wetTicks=0;
for(let i=0;i<=180;i++){
 const t=i/60,m=motor(wetOwner,t,1,true),actual=sheet.advance(t,22,.12,{motor:m,forward:22,side:1});
 const g=state({glassMotion:{motor:m},t},1,actual.length);assert.equal(g[0],1);assert.equal(g[2],1);assert.equal(g[1],actual.length>0?1:0);assert(Math.abs(g[3]-(t-m.start))<1e-8);assert(actual.length>0);wetTicks++;
}
let finishing=0,parked=0,lastResidue=0;
sheet.intensity=0;
for(let i=181;i<=1200;i++){
 const t=i/60,m=motor(wetOwner,t,0,true),actual=sheet.advance(t,22,.12,{motor:m,forward:22,side:1});
 const g=state({glassMotion:{motor:m},t},0,actual.length);assert.equal(g[0],0,'no invented sweep after rain stops');assert.equal(g[1],actual.length>0?1:0);
 if(m.mode==='finishing'){assert.equal(g[2],1);finishing++;}else{assert.equal(g[2],0);assert.equal(pose(m,t).rate,0);parked++;}
 if(actual.length)lastResidue=t;
 if(t>13){assert.equal(actual.length,0);assert.equal(g[1],0);}
 checks++;
}
assert(finishing>0&&parked>0,'motor should physically finish then park');
// Snow-only stage still has physical moving blade, but no rain shading.
const snowy=motor({},.4,true,false);assert.deepEqual(array(state({glassMotion:{motor:snowy},t:.4},0,0)),[0,0,1,.4]);
assert(src.includes('if(glassWetV120[2]){Ni.use();Bi(x,!0);}'));
const shader=src.split('var Bs=`')[1].split('`;var zs')[0];assert(shader.includes('RW_PHYSICAL_GLASS_V122')&&shader.includes('if(rwGlassWetV120.z>0.&&!side')&&!shader.includes('float fresh=')&&!shader.includes('fringe')&&!shader.includes('fract(phase')&&!shader.includes('wetSweep'));assert(shader.indexOf('if(amount>.024)')<shader.indexOf('if(rwGlassWetV120.z>0.&&!side'));
// Compare swept interval to 512 exact motor poses at each frame, both directions and reversals.
const bound=box.qa.rallyWiperBoundsV122,touch=box.qa.rallyWiperTouchesV122,ext=box.qa.rallyWiperExtension;let intervals=0,points=0;for(const dyn of [false,true]){const m=motor({},0,1,dyn);for(const dt of [1/240,1/120,1/60,1/24,.1,.23])for(let t=0;t<3.56;t+=.031){const B=bound(m,t,t+dt);let lo=Infinity,hi=-Infinity;for(let q=0;q<=512;q++){const a=pose(m,t+dt*q/512).angle;lo=Math.min(lo,a);hi=Math.max(hi,a);assert(a>=B.lo-1e-9&&a<=B.hi+1e-9);points++;}assert(B.lo<=lo+1e-9&&B.hi>=hi-1e-9&&lo-B.lo<.0001&&B.hi-hi<.0001);intervals++;}}
// At 120Hz a rendered blade contacts a preexisting static bead before the normal 60Hz solver executes.
const dryTest=new Tn(true);dryTest.intensity=0;const m=motor({},.20,1,true);dryTest.reset(0,{motor:m},.20);dryTest.first=false;dryTest.fall=()=>{};dryTest.credit=0;const t=.20+1/120,p0=pose(m,.20),p1=pose(m,t),a=(p0.angle+p1.angle)/2,d=.38+ext(a);const bead={x:d*Math.sin(a),y:d*Math.cos(a),r:.001,side:false,trail:true,key:0,life:8,age:0,dx:0,dy:0,slip:.004};const side={...bead,x:1.1,y:.30,side:true};dryTest.beads=[bead,side];const shown=dryTest.advance(t,0,0,{motor:m,forward:0});assert.equal(shown.length,8);assert.equal(dryTest.beads.length,2);assert.equal(Math.round(shown[0]*10),11);const next=dryTest.advance(.20+1/60,0,0,{motor:m,forward:0});assert.equal(next.length,8);assert.equal(dryTest.beads.length,1);console.log({exactMotorIntervals:intervals,sampledActualPoses:points,substepBladeClear:true});
assert(src.includes('rwGlassWetV120.y>0.?texture(drops'));
console.log(JSON.stringify({pass:true,dryAndTransitionChecks:checks,wetTicks,finishingTicks:finishing,parkedTicks:parked,lastActualResidueSeconds:lastResidue,wetWiperCyclesPreserved:true,snowWipersPreserved:true},null,2));
