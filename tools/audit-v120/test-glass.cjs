'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const path=process.argv[2]||'dist/rally.js',src=fs.readFileSync(path,'utf8');
const box={TextDecoder,URLSearchParams,console,location:{search:'?car=works'},performance};
const cut=src.indexOf('var bl=["cabin"');assert(cut>0);
vm.runInNewContext(src.slice(0,cut)+';globalThis.qa={Tn,rallyWiperMotorV85,rallyWiperPoseV85,rallyWiperRest,rallyWiperPeriod,rallyGlassStateV120};})();',box);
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
assert(src.includes('if(rwGlassWetV120.z>0.&&!side')&&src.includes('float fringe=wetSweep*')&&src.includes('float fresh=wetSweep*'));
assert(src.includes('rwGlassWetV120.y>0.?texture(drops'));
console.log(JSON.stringify({pass:true,dryAndTransitionChecks:checks,wetTicks,finishingTicks:finishing,parkedTicks:parked,lastActualResidueSeconds:lastResidue,wetWiperCyclesPreserved:true,snowWipersPreserved:true},null,2));
