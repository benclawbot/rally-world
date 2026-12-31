'use strict';
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),crypto=require('crypto'),performance=require('perf_hooks').performance;
const src=fs.readFileSync(process.env.RALLY_TEST_SOURCE||'dist/rally.js','utf8'),ctx={console,TextDecoder,URLSearchParams,location:{search:'?car=works'}};
vm.runInNewContext(src.slice(0,src.indexOf(';function Es(r,e,t)'))+';globalThis.qa={Sn,ie,RallyStage,RallyReplaySession,RallyRunTape,Mt};})();',ctx);
const {Sn,ie,RallyStage,RallyReplaySession,RallyRunTape,Mt}=ctx.qa,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),dt=1/120;
function raw(path){const b=zlib.gunzipSync(fs.readFileSync(path));return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);}
function stage(st){
 let a;if(st.id==='fir-pass'){a={};for(const k of ['course','grove','forest','plants','ranges'])a[k+'.json']=JSON.parse(fs.readFileSync('dist/assets/'+k+'.json'));a['earth.raw']=raw('dist/assets/earth.raw.gz');a['grove.raw']=raw('dist/assets/grove.raw.gz');}
 else{a=RallyStage.parse(raw('dist/assets/stage-tour/'+st.pack),st);for(const k of ['forest','plants'])if(!a[k+'.json'])a[k+'.json']=JSON.parse(fs.readFileSync('dist/assets/'+k+'.json'));}
 RallyStage.prepareBackdrop(a);return a['course.json'];
}
function pilot(c,g){
 const here=ie(c,g.d),ahead=ie(c,g.d+Math.max(4,3+g.vel*.28)),hd=here[3]+g.yaw,dx=ahead[0]-here[0]-Math.cos(here[3])*g.lat,dy=ahead[1]-here[1]+Math.sin(here[3])*g.lat;
 const demand=2*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(25,dx*dx+dy*dy),limit=.465/(1+Math.abs(g.vel)**2*.0047);
 return clamp(Math.atan(demand*2.45)/limit,-1,1);
}
function mul(m,p){return [0,1,2,3].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i]*p[3]);}
const rows=[];let total=0;
for(const st of RallyStage.all){
 const c=stage(st);
 for(const requested of [9,18,30]){
  const g=new Sn(c);g.reset(false);g.d=c.length-145;g.vel=8;g.gear=2;g.rev=Mt(g.vel,g.gear);
  const tape=new RallyRunTape(g);
  // Begin near the finish for a genuine final sector drive. A faster target
  // slows for real packed curvature and surface grip; no authored-car teleport.
  for(let i=0;i<60*120&&!g.done;i++){
   const grip=RallyStage.surface(c.stage,g.d).grip;let curve=.005;
   for(let k=0;k<Math.max(24,g.vel*1.1);k+=4){const d=g.d+k;curve=Math.max(curve,Math.abs((ie(c,d+2)[3]-ie(c,d-2)[3])/4));}
   const target=Math.min(requested,Math.max(7,Math.sqrt(2.5*grip/curve)));
   g.tick(dt,{turn:pilot(c,g),gas:clamp((target-g.vel)*.55,0,1),brake:clamp((g.vel-target)*.44,0,1),auto:true});tape.capture(g);
  }
  assert(g.done&&tape.seal(g),st.id+' target '+requested+' failed actual final sector '+g.d+'/'+c.length+' hits='+g.hits);
  console.error("actual finish",st.id,requested,g.vel*3.6,g.hits);
  const replay=new RallyReplaySession(tape),begin=performance.now(),plan=RallyStage.finishClipV114(replay.state),planMs=performance.now()-begin;
  assert(plan,st.id+' no safe pass by at '+requested);replay.view='finish';
  let eye=null,shotId=null,closest=Infinity,nearTime=0,first=0,last=0,peakEdge=0,minDepth=Infinity;
  for(let i=0;i<=40;i++){
   let t=plan.start+(plan.end-plan.start)*i/40;replay.seek(t);
   for(const aspect of [16/9,19.5/9,9/16]){
    const f=replay.frame(aspect,{});
    assert(f.cinematicTripod&&f.cinematicShot==="low-pass");
    if(eye)assert.deepEqual(Array.from(f.eye.slice(0,3)),eye);else eye=Array.from(f.eye.slice(0,3));
    if(shotId!==null)assert.equal(f.cinematicShotId,shotId);else shotId=f.cinematicShotId;
    for(const x of [-1.22,1.22])for(const y of [-2.48,2.48])for(const z of [-.18,1.83]){
     const p=mul(f.world,mul(f.vehicle.model,[x,y,z,1]));minDepth=Math.min(minDepth,p[3]);peakEdge=Math.max(peakEdge,Math.abs(p[0]/p[3]),Math.abs(p[1]/p[3]));assert(p[3]>.09&&Math.abs(p[0]/p[3])<1&&Math.abs(p[1]/p[3])<1,st.id+" clipped body");
    }
    const dist=Math.hypot(...f.vehicle.model.slice(12,15).map((x,k)=>x-eye[k]));
    if(i===0)first=dist;if(i===40)last=dist;if(dist<closest){closest=dist;nearTime=t;}
    total++;
   }
  }
  assert(first>closest&&last>closest&&nearTime>plan.start&&nearTime<plan.end,st.id+" invalid pass by");
  rows.push({stage:st.id,requestedKmh:requested*3.6,actualFinishKmh:g.vel*3.6,recordedSeconds:tape.duration,clipSeconds:plan.end-plan.start,planMs,first,closest,last,minDepth,peakEdge,hits:g.hits});
 }
}
console.log(JSON.stringify({passed:true,total,rows},null,2));
