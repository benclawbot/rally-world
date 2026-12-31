'use strict';
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),crypto=require('crypto');
const [oldFile,newFile,assets]=process.argv.slice(2),ids=['works','a3','gr','i20','bmw','ferrari','supra'],dt=1/120;
const old=fs.readFileSync(oldFile,'utf8'),src=fs.readFileSync(newFile,'utf8'),base=JSON.parse(fs.readFileSync(assets+'/course.json')),round=x=>+x.toFixed(5);
function boot(s){const c={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car=works'},matchMedia:()=>({matches:false})};vm.runInNewContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.qa={Sn,ie,RallyStage,Mt,RallyRunTape,RallyReplaySession};})();',c);return c.qa}
const a=boot(old),b=boot(src);
function select(q,id){q.RallyStage.activateVehicle(q.RallyStage.describeVehicle(id));}
function flat(grip=.99,kind='ger'){return {...base,stage:{id:'v113-uniform',world:true,typ:kind,worldMaterial:{grip,rough:kind==='ger'?.06:.24,typ:kind}},length:9000,road:Array.from({length:9300},(_,i)=>[0,i-50,0,0,0,100]),solid:[]}}
function start(q,id,grip,speed=0,kind='ger'){select(q,id);const g=new q.Sn(flat(grip,kind));g.reset(false);g.d=130;g.vel=speed/3.6;g.gear=speed>65?3:1;g.rev=q.Mt(g.vel,g.gear);return g;}
function sprint(q,id,grip,kind){const g=start(q,id,grip,25,kind);let peak=0,at100=null;
 for(let i=0;i<60*120;i++){g.tick(dt,{gas:1,auto:true});const speed=g.vel*3.6;peak=Math.max(peak,speed);if(speed>=100&&at100===null)at100=(i+1)*dt;assert(Number.isFinite(speed)&&!g.hits);}
 return {peak:round(peak),at100:at100==null?null:round(at100),gear:g.gear};}
function stop(q,id,grip,kind){const g=start(q,id,grip,100,kind);let t=0,dist=g.d;while(g.vel>.28&&t<20){g.tick(dt,{brake:1,brakeAssist:true,auto:false});t+=dt;assert(Math.abs(g.yaw)<1e-9&&Math.abs(g.side)<1e-9);}
 assert(t<20);return {m:round(g.d-dist),sec:round(t)};}
function slalom(q,id,grip,kind,sign=1){
 const g=start(q,id,grip,75,kind);let minLoad=1,maxImbalance=0,maxRoll=0,maxBeta=0,maxYawRate=0,maxSpinDiff=0,impulse=0,mirror=0,maxSlipSpread=0,forceChecks=0;
 for(let i=0;i<960;i++){
  const t=i/120,turn=sign*.54*Math.sin(t*1.95),brake=t>2.6&&t<3.4?.35:.08;
  g.tick(dt,{turn,brake,gas:brake>.1?0:.18,auto:true,brakeAssist:true});
  assert(Number.isFinite(g.vel+g.side+g.yaw+g.roll)&&!g.hits);
  const ss=g.skid;
  if(ss?.wheelLoadsV90){let l=ss.wheelLoadsV90;assert(Math.abs(l.reduce((u,v)=>u+v,0)-1)<1e-9);
   minLoad=Math.min(minLoad,...l);maxImbalance=Math.max(maxImbalance,Math.abs((l[0]+l[2])-(l[1]+l[3])));
   if(ss.wheelSlipV113){maxSlipSpread=Math.max(maxSlipSpread,Math.abs(ss.wheelSlipV113[0]-ss.wheelSlipV113[1]),Math.abs(ss.wheelSlipV113[2]-ss.wheelSlipV113[3]));for(let k=0;k<4;k++){assert(Math.hypot(ss.wheelForcesV90[k]/ss.longGripScale,ss.wheelLateralV90[k])<=ss.wheelCapsV90[k]+1e-6);forceChecks++}}
  }
  maxRoll=Math.max(maxRoll,Math.abs(g.roll)*180/Math.PI);maxBeta=Math.max(maxBeta,Math.abs(Math.atan2(g.side,Math.max(.01,g.vel)))*180/Math.PI);maxYawRate=Math.max(maxYawRate,Math.abs(g.slip)*180/Math.PI);maxSpinDiff=Math.max(maxSpinDiff,Math.abs(g.frontDiffV113||0),Math.abs(g.rearDiffV113||0));impulse+=Math.abs(g.roll-(mirror||0));mirror=g.roll;
 }
 return {minLoad:round(minLoad),maxImbalance:round(maxImbalance),maxRoll:round(maxRoll),maxBeta:round(maxBeta),maxYawRate:round(maxYawRate),maxSpinDiff:round(maxSpinDiff),rollTravel:round(impulse),maxSlipSpread:round(maxSlipSpread),forceChecks,endKmh:round(g.vel*3.6),yaw:round(g.yaw),lat:round(g.lat)};
}
function lever(q,id,grip,kind){const g=start(q,id,grip,75,kind);let lock=0;for(let i=0;i<60;i++){g.tick(dt,{turn:.6,slide:1,auto:false});lock=Math.max(lock,g.rearLock);}
 const yaw=g.yaw;for(let i=0;i<180;i++)g.tick(dt,{turn:i<55?-Math.min(.6,Math.abs(g.side*.13)):0,gas:.55,auto:false});
 return {lock:round(lock),yaw:round(yaw),endBeta:round(Math.atan2(g.side,g.vel)*180/Math.PI),speed:round(g.vel*3.6),rearLock:round(g.rearLock)};}
const data={sha:crypto.createHash('sha256').update(src).digest('hex'),rows:[],replay:null,travel:[]};
for(let id of ids){
 const row={id,sprints:[],stops:[],slalom:[],lever:[]};
 for(const [name,grip,kind] of [['tarmac',.99,'ger'],['gravel',.77,'fin'],['snow',.47,'swe']]){
  const before=sprint(a,id,grip,kind),after=sprint(b,id,grip,kind);
  assert.deepEqual(before,after,id+' straight top speed/accel changed '+name);
  row.sprints.push({name,before,after});
  const beforeStop=stop(a,id,grip,kind),afterStop=stop(b,id,grip,kind);
  assert(Math.abs(afterStop.m/beforeStop.m-1)<.02,id+' stopping envelope');
  row.stops.push({name,before:beforeStop,after:afterStop});
  const x=slalom(a,id,grip,kind),y=slalom(b,id,grip,kind),z=slalom(b,id,grip,kind,-1);
  assert(y.maxImbalance>.025&&y.minLoad>.035&&y.maxSpinDiff>.02,id+' lateral transfer failed '+name);
  assert(y.maxBeta<Math.max(12,x.maxBeta+3)&&y.maxRoll<Math.max(5,x.maxRoll*1.15)&&Math.abs(y.yaw+z.yaw)<1e-4,id+' mirrored slalom');
  row.slalom.push({name,before:x,after:y,mirror:z});
 }
 const x=lever(a,id,.77,'fin'),y=lever(b,id,.77,'fin');assert(y.lock>.99&&Math.abs(y.endBeta)<Math.max(.3,Math.abs(x.endBeta)+.2)&&y.rearLock<.01,id+' handbrake recovery');row.lever.push({before:x,after:y});data.rows.push(row);
}
// Actual packed routes, not fabricated heights: measure the original joint
// wheel-to-body travel and differential rotation over moving stage samples.
select(b,'works');
for(const st of b.RallyStage.all){
 let p;if(st.id==='fir-pass'){p={};for(const n of ['course','grove','forest','plants','ranges'])p[n+'.json']=JSON.parse(fs.readFileSync(assets+'/'+n+'.json'));for(const n of ['earth','grove']){const x=zlib.gunzipSync(fs.readFileSync(assets+'/'+n+'.raw.gz'));p[n+'.raw']=x.buffer.slice(x.byteOffset,x.byteOffset+x.byteLength)}}
 else{const x=zlib.gunzipSync(fs.readFileSync(assets+'/stage-tour/'+st.pack));p=b.RallyStage.parse(x.buffer.slice(x.byteOffset,x.byteOffset+x.byteLength),st)}
 b.RallyStage.prepareBackdrop(p);const c=p['course.json'],g=new b.Sn(c);g.reset(false);g.d=100;g.vel=18;g.gear=3;
 let min=Infinity,max=-Infinity,spread=0;
 for(let i=0;i<240;i++){
  const here=b.ie(c,g.d),next=b.ie(c,g.d+10),alpha=here[3]+g.yaw,dx=next[0]-here[0]-Math.cos(here[3])*g.lat,dy=next[1]-here[1]+Math.sin(here[3])*g.lat;
  const steer=Math.max(-1,Math.min(1,Math.atan(4.9*(dx*Math.cos(alpha)-dy*Math.sin(alpha))/Math.max(8,dx*dx+dy*dy))/(.465/(1+.0047*g.vel*g.vel))));
  g.tick(dt,{turn:steer,gas:.22,auto:true});if(i%12!==0)continue;const f=g.frame(16/9,'chase'),spec=b.RallyStage.sedan;
  const travel=f.vehicle.tyre.map((m,j)=>{const row=j<2?-1:1,side=j%2?1:-1,center=spec.wheelCenters?.[j],x=center?.[0]??side*spec.track,y=center?.[1]??row*spec.half,z=center?.[2]??spec.radius??.339;
    return m[2]*x+m[6]*y+m[10]*z+m[14]-z});
  assert(travel.every(x=>Number.isFinite(x)&&x>=-.117&&x<=.141),st.id+' hub travel');min=Math.min(min,...travel);max=Math.max(max,...travel);spread=Math.max(spread,Math.max(...travel)-Math.min(...travel));
 }
 data.travel.push({stage:st.id,min:round(min),max:round(max),maxIndividualSpread:round(spread)});
}
// Record real differential travel and validate seek and angular wrapping.
const g=start(b,'works',.99,50),tape=new b.RallyRunTape(g);for(let i=0;i<600;i++){g.tick(dt,{turn:Math.sin(i/80)*.6,gas:.35,auto:true});tape.capture(g)}g.done=true;tape.seal(g);
const session=new b.RallyReplaySession(tape);for(const time of [0,1.1,2.1,4.5,1.1]){session.seek(time);const s=tape.sample(time);assert(Math.abs(session.state.frontDiffV113-s.frontDiffV113)<1e-7);assert(Math.abs(session.state.rearDiffV113-s.rearDiffV113)<1e-7);session.setView('chase');assert(session.frame(16/9,{}).vehicle.tyre.every(m=>m.every(Number.isFinite)));}
data.replay={passed:true,duration:tape.duration,bytes:tape.bytes};
console.log(JSON.stringify(data,null,2));
