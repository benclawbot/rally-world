'use strict';
const fs=require('node:fs'),vm=require('node:vm'),{performance}=require('node:perf_hooks'),crypto=require('node:crypto');
const [candidate,baseline]=process.argv.slice(2),src=fs.readFileSync(candidate,'utf8'),old=fs.readFileSync(baseline,'utf8');
function boot(s){const c={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car=works'},performance,matchMedia:()=>({matches:false})};vm.runInNewContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={Sn,RallyStage,RallyWorld,ie,rallySkidStep,Chassis:typeof RallyChassisV90==="undefined"?null:RallyChassisV90};})();',c);return c.q}
const a=boot(old),b=boot(src);
const road=Array.from({length:450},(_,i)=>[0,i-50,0,0,0,30]),course={road,length:300,solid:[],stage:{world:true,worldMaterial:{grip:.77,rough:.06}}};
const dt=1/120,quant=(x,p)=>{const a=x.slice().sort((a,b)=>a-b);return a[Math.floor(a.length*p)]},summary=x=>({p50:quant(x,.5),p95:quant(x,.95),p99:quant(x,.99)});
function solver(kit,mixed=false){const v=new kit.Sn(course);v.reset(false);v.d=130;v.skid={wheel:25,frontWheel:25,accel:0,settle:0};v.steer=.55;const cmd={steer:.12,drive:0,pedal:.55,pressure:0,grip:.77,rough:0,grade:0,resist:0,assist:true,wheels:mixed?{frontRatio:1.04,rearRatio:.96,frontSplit:.35,rearSplit:.29,pavement:.5}:{frontRatio:1,rearRatio:1,frontSplit:0,rearSplit:0,pavement:0}};
 return () => {v.vel=25;v.side=.2;v.slip=.1;v.skid.wheel=24;v.skid.frontWheel=23;v.skid.accel=0;kit.rallySkidStep(v,dt,v.vel,cmd)};
}
function world(kit,kind){const c=kit.RallyWorld.createCourse(),v=new kit.Sn(c);v.reset(false);const w=c.world,edge=w.edges.find(e=>e.surface===kind&&e.length>550&&e.width>4),i=Math.floor(edge.points.length*.4),p=edge.points[i],next=edge.points[i+1];let cursor=0;
 return ()=>{const d=Math.min(edge.length-1,p.distance+((cursor++)%650)*.24),j=edge.points.findIndex(p=>p.distance>=d),u=edge.points[Math.max(0,j-1)],f=edge.points[Math.max(1,j)],t=(d-u.distance)/Math.max(.00001,f.distance-u.distance),heading=Math.atan2(f.x-u.x,f.z-u.z);c.pose={x:u.x+(f.x-u.x)*t,y:u.z+(f.z-u.z)*t,heading};kit.RallyWorld.updateMaterial(v);v.d=v.lat=v.yaw=0;v.vel=28.8;v.side=v.slip=0;v.gear=4;v.running=true;v.skid=null;
  const start=performance.now();v.tick(dt,{gas:.4,auto:true,turn:0,brake:0});return performance.now()-start;
 };
}
const report={sha:crypto.createHash('sha256').update(src).digest('hex'),baselineSha:crypto.createHash('sha256').update(old).digest('hex'),scope:'CPU only, sequential randomized-order paired V89 and V90 JS calls. No renderer or target-PC FPS. World tick measured from identical posed road samples, not a human route race.',solver:[],world:[]};
for(const mixed of [false,true]){const aa=solver(a,mixed),bb=solver(b,mixed),old=[],now=[],delta=[];for(let i=0;i<60;i++){
 const run=f=>{const t=performance.now();for(let j=0;j<120;j++)f();return (performance.now()-t)/120};let x,y;if(i%2){x=run(aa);y=run(bb)}else{y=run(bb);x=run(aa)}if(i>=10){old.push(x);now.push(y);delta.push(y-x)}}
 report.solver.push({mixed,baseline:summary(old),candidate:summary(now),delta:summary(delta)});
}
for(const kind of ['tarmac','snow','gravel']){const aa=world(a,kind),bb=world(b,kind),old=[],now=[],delta=[];for(let i=0;i<1400;i++){let x,y;if(i%2){x=aa();y=bb()}else{y=bb();x=aa()}if(i>=100){old.push(x);now.push(y);delta.push(y-x)}}report.world.push({kind,baseline:summary(old),candidate:summary(now),pairedDelta:summary(delta),samples:old.length})}
console.log(JSON.stringify(report,null,2))

