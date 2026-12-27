'use strict';
const fs=require('node:fs'),vm=require('node:vm'),A=require('node:assert/strict'),crypto=require('node:crypto');
const src=fs.readFileSync(process.argv[2],'utf8'),ids=['works','a3','gr','i20','bmw','ferrari'];
const ctx={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false})};
vm.runInNewContext(src.slice(0,src.indexOf(';function Es(r,e,t)'))+';globalThis.q={Sn,RallyStage,Mt,rallySkidStep};})();',ctx);const q=ctx.q,road=Array.from({length:450},(_,i)=>[0,i-50,0,0,0,30]),dt=1/120,course={stage:{id:'cap-stress',world:true,worldMaterial:{grip:.77,rough:.06}},road,length:300,solid:[]};
let max=0,checks=0;
for(const id of ids){q.RallyStage.activateVehicle(q.RallyStage.describeVehicle(id));
 for(let n=0;n<100;n++){const v=new q.Sn(course);v.reset(false);Object.assign(v,{d:130,gear:3,vel:(30+(n%10)*12)/3.6});v.skid={wheel:v.vel,frontWheel:v.vel,accel:0,settle:0};v.steer=(n%2===0?1:-1)*.52;const steer=v.steer*.16,pedal=.1+(n%9)*.1,pressure=n%4===0?.85:0,wheels={frontRatio:1.04,rearRatio:.96,frontSplit:n%2===0?.35:-.35,rearSplit:n%2===0?.29:-.29,pavement:.5};
  for(let k=0;k<36;k++){q.rallySkidStep(v,dt,v.vel,{steer,drive:n%4===0?3:0,pedal,pressure,grip:.77,rough:.05,grade:0,resist:0,assist:n%2===0,wheels});
   const st=v.skid;A(Math.abs(st.wheelLoadsV90.reduce((a,b)=>a+b)-1)<1e-10);
   A(Math.abs(st.wheelForcesV90[0]+st.wheelForcesV90[1]-st.frontForce)<1e-8);
   A(Math.abs(st.wheelForcesV90[2]+st.wheelForcesV90[3]-st.rearForce)<1e-8);
   for(let i=0;i<4;i++){const f=Math.hypot(st.wheelForcesV90[i],st.wheelLateralV90[i])/st.wheelCapsV90[i];max=Math.max(max,f);A(f<=1.000001,id+' friction cap');checks++;}
   A([v.vel,v.side,v.slip].every(Number.isFinite));
  }
 }
}
console.log(JSON.stringify({sha:crypto.createHash('sha256').update(src).digest('hex'),scope:'Synthetic unequal left/right grip and load stress with actual candidate axle solver; separately tested with real road samples in test_chassis.cjs.',checks,maxCapacityFraction:max,violations:0},null,2));

