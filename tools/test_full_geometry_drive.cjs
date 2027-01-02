/* Drive the eight authored practice routes end-to-end with ordinary player inputs
   and loaded collision geometry. For the 80 long archival WRC routes, validate
   every loaded production geometry pack and exercise five local driving
   checkpoints plus the normal finish gate. This is not a complete 1,463 km race,
   an independent survey, or a test of maximum corner speed. */
'use strict';const assert=require('node:assert/strict'),fs=require('node:fs'),zlib=require('node:zlib'),crypto=require('node:crypto');
const html=fs.readFileSync('dist/index.html','utf8'),entry=html.match(/<script src="(rally-[a-f0-9]{16}\.js)"/)[1],src=fs.readFileSync(process.env.RALLY_TEST_BUNDLE||'dist/'+entry,'utf8');
if(!process.env.RALLY_TEST_BUNDLE)assert.equal(entry,'rally-'+crypto.createHash('sha256').update(src).digest('hex').slice(0,16)+'.js');
const {boot,loadStage}=require('./audit-v124/test-competition.cjs');
const q=boot(process.env.RALLY_TEST_BUNDLE||'dist/'+entry,'dist/assets',{search:'?qa=1'});
const {Sn,ie,RallyStage}=q,clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
assert.equal(RallyStage.all.length,88);assert.equal(RallyStage.find('missing').id,'fir-pass');
const authored=RallyStage.all.filter(x=>!x.fullWrc),full=RallyStage.all.filter(x=>x.fullWrc);
assert.equal(authored.length,8);assert.equal(full.length,80);
(async()=>{
const results=[];
for(const st of authored){
 const data=await loadStage(q,st),course=data['course.json'],earth=new Float32Array(data['earth.raw']),groups=data['grove.json'];
 if(st.id!=='fir-pass'){
  const zip=fs.readFileSync('dist/assets/stage-tour/'+st.pack);assert.equal(crypto.createHash('sha256').update(zip).digest('hex'),st.sha);const raw=zlib.gunzipSync(zip),buf=raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength);
  assert.ok(earth.every(Number.isFinite));assert.ok(course.road.every(r=>r.length===6&&r.every(Number.isFinite)&&r[5]>2));assert.ok(course.lights.every(Number.isFinite));assert.ok(course.solid.every(r=>r.every(Number.isFinite)));assert.throws(()=>RallyStage.parse(buf,RallyStage.find('nope')));
  const rs=data['ranges.json'];assert.equal(rs.reduce((n,row)=>n+row[3],0),earth.length/12);assert.ok(rs.every(r=>r[2]>0&&r[3]>=r[2]));assert.ok(groups.every(q=>Number.isInteger(q)&&q>=0));
 }
 RallyStage.prepareBackdrop(data);
 assert.ok(course.roadside&&course.roadside.shapes.length>100,'rendered collision index missing');const g=new Sn(course);assert.ok(g.demo);g.tick(.1,{});assert.ok(g.frame(2.0,false).world.every(Number.isFinite));g.reset(false);assert.ok(!g.demo);
 // Test recovery before driving: a stopped car recovers to the same progress and retains stage clock.
 g.lat=8;g.clock=9;let recoverS=g.d;assert.ok(g.recover());assert.equal(g.d,recoverS);assert.equal(g.clock,9);assert.equal(g.lat,0);assert.equal(g.recoveries,1);g.reset(false);
 let maxLat=0,maxAir=0,airEvents=0,air=false,maxSp=0,gripMin=1,gripMax=0,lastD=0,stalled=0,ticks=0;
 const kappa=d=>(ie(course,d+2)[3]-ie(course,d-2)[3])/4;
 while(!g.done&&ticks++<240*120){
  // Watch upcoming curvature; slow well before tight turns instead of cutting the road.
  const tyre=RallyStage.surface(course.stage,g.d);let maxCurve=.006;
  for(let off=0;off<=Math.max(20,g.vel*1.45);off+=4)maxCurve=Math.max(maxCurve,Math.abs(kappa(g.d+off)));
  const target=Math.max(5.8,Math.min(18,Math.sqrt(2.5*tyre.grip/maxCurve)));
  const here=ie(course,g.d),ahead=ie(course,g.d+Math.max(3.5,2.5+g.vel*.27)),hd=here[3]+g.yaw;
  const dx=ahead[0]-here[0]-Math.cos(here[3])*g.lat,dy=ahead[1]-here[1]+Math.sin(here[3])*g.lat;
  const demand=2*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(25,dx*dx+dy*dy),limit=.465/(1+Math.abs(g.vel)**2*.0047);
  const turn=clamp(Math.atan(demand*2.45)/limit,-1,1);
  g.tick(1/120,{turn,gas:clamp((target-g.vel)*.45,0,1),brake:clamp((g.vel-target)*.34,0,1),slide:0,back:0,auto:true,brakeAssist:process.env.RALLY_BRAKE_ASSIST!=="off"});
  if(!Number.isFinite(g.d)||!Number.isFinite(g.lat))throw Error(st.id+' nonfinite driving state');
  maxAir=Math.max(maxAir,g.air||0);maxSp=Math.max(maxSp,g.vel);maxLat=Math.max(maxLat,Math.abs(g.lat));assert.equal(g.hits,0,st.id+' unintended contact at '+g.d);gripMin=Math.min(gripMin,tyre.grip);gripMax=Math.max(gripMax,tyre.grip);
  if(g.air>.035&&!air)airEvents++;air=g.air>.035;
  if(ticks%120===0){if(g.d-lastD<.30)stalled++;lastD=g.d;assert.ok(g.frame(19.5/9,ticks%240===0).world.every(Number.isFinite))}
 }
 assert.ok(g.done,st.id+' did not finish '+g.d.toFixed(1)+'/'+course.length+'; lat='+g.lat+' hits='+g.hits);
 assert.equal(g.d,course.length);assert.ok(g.clock>30);assert.equal(g.recoveries,0);results.push({id:st.id,length:course.length,time:+g.clock.toFixed(2),contacts:g.hits,lateral:+maxLat.toFixed(2),speedKmh:Math.round(maxSp*3.6),longestAirHeightM:+maxAir.toFixed(2),airEvents,surfaceGrip:[+gripMin.toFixed(2),+gripMax.toFixed(2)]});
 console.error('Authored route continuously driven:',st.id,course.length+' m');
}
assert.equal(results.length,8);
console.log('PASS all 8 authored practice stages, '+results.reduce((n,r)=>n+r.length,0)+' m of uninterrupted ordinary driving with loaded geometry, zero wall hits, no recoveries.');
// The selected full routes use a different JSON/DEM payload, geometry worker
// and optional sidecars, not the authored FIRTOUR1 pack format. Check the entire
// generated road mesh as well as every terrain vertex/range; exercise the same
// loaded course in actual Sn.tick/Frame, without falsely claiming an end-to-end drive.
const manifest=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json'));
assert.equal(manifest.stages.length,80);
assert.deepEqual(Array.from(full,st=>st.id).sort(),manifest.stages.map(st=>st.id).sort());
const fullResults=[];
for(const st of full){
 const data=await loadStage(q,st),course=data['course.json'];
 assert.equal(course.stage.id,st.id);assert.equal(course.length,st.length);assert.ok(course.fullWrc);
 const payloadZip=fs.readFileSync('dist/'+st.fullPack);
 assert.equal(crypto.createHash('sha256').update(payloadZip).digest('hex'),st.fullSha,st.id+' route hash');
 const payload=JSON.parse(zlib.gunzipSync(payloadZip));
 assert.equal(payload.id,st.id);assert.equal(payload.terrain.coverage,1,st.id+' route terrain coverage');
 assert.ok(course.road.length>=course.length+100);assert.ok(course.road.every(r=>r.length===6&&r.every(Number.isFinite)&&r[5]>=1.4),st.id+' invalid road');
 assert.ok(course.lights.every(Number.isFinite));assert.ok(course.solid.every(r=>r.every(Number.isFinite)));
 const original=course.road[50],end=course.road[course.length+50];
 assert.ok(Math.hypot(original[0]-payload.points[0][0],original[1]-payload.points[0][1])<.02,st.id+' route start');
 assert.ok(Math.hypot(end[0]-payload.points.at(-1)[0],end[1]-payload.points.at(-1)[1])<.02,st.id+' route finish');
 const earth=new Float32Array(data['earth.raw']),grove=new Float32Array(data['grove.raw']),ranges=data['ranges.json'],groups=data['grove.json'];
 assert.ok(earth.length>0&&earth.every(Number.isFinite),st.id+' terrain contains nonfinite vertices');
 assert.ok(grove.every(Number.isFinite),st.id+' vegetation contains nonfinite vertices');
 assert.equal(ranges.reduce((n,r)=>n+r[3],0),earth.length/12,st.id+' range size');
 assert.ok(ranges.every(r=>r[1]>=0&&r[2]>=0&&r[3]>=r[2]&&r[3]%4===0&&r[1]+r[3]<=earth.length/12),st.id+' range bounds');
 assert.equal(groups.length,19);assert.ok(groups.every(q=>Number.isInteger(q)&&q>=0));assert.equal(groups.reduce((n,x)=>n+x,0)*12,grove.length);
 let roadQuads=0,minArea=Infinity;
 for(const [,base,n]of ranges)for(let i=base*12;i<(base+n)*12;i+=48){
   // The same indexed quadrilateral split used by the production builder.
   // Positive orientation and a tiny floating point tolerance at tight curves.
   const U=(earth[i+12]-earth[i])*(earth[i+25]-earth[i+1])-(earth[i+13]-earth[i+1])*(earth[i+24]-earth[i]);
   const V=(earth[i+24]-earth[i])*(earth[i+37]-earth[i+1])-(earth[i+25]-earth[i+1])*(earth[i+36]-earth[i]);
   assert.ok(U>-.002&&V>-.002,st.id+' inverted road '+[U,V]);minArea=Math.min(minArea,U,V);roadQuads++;
 }
 assert.ok(roadQuads>0);assert.equal(typeof course.heightAt,'function',st.id+' missing measured terrain sampler');
 RallyStage.prepareBackdrop(data);
 assert.ok(course.roadside&&course.roadside.shapes.length>0,st.id+' rendered collision index missing');
 const g=new Sn(course);assert.ok(g.demo);g.tick(.1,{});assert.ok(g.frame(2.0,false).world.every(Number.isFinite));g.reset(false);assert.ok(!g.demo);
 const checkpoints=[];
 for(const fraction of [0,.25,.5,.75,.99]){
  const station=Math.min(Math.round(course.length*fraction),course.length-30);
  g.reset(false);g.d=station;g.lat=0;g.yaw=0;g.vel=8;g.gear=2;g.running=true;
  const p=ie(course,station);assert.ok(Number.isFinite(course.heightAt(p[0],p[1])),st.id+' terrain height at '+station);
  for(let tick=0;tick<120;tick++){
   const here=ie(course,g.d),ahead=ie(course,g.d+4),hd=here[3]+g.yaw;
   const dx=ahead[0]-here[0]-Math.cos(here[3])*g.lat,dy=ahead[1]-here[1]+Math.sin(here[3])*g.lat;
   const demand=2*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(25,dx*dx+dy*dy),limit=.465/(1+Math.abs(g.vel)**2*.0047);
   const turn=clamp(Math.atan(demand*2.45)/limit,-1,1);
   g.tick(1/120,{turn,gas:clamp((9-g.vel)*.45,0,1),brake:clamp((g.vel-9)*.34,0,1),slide:0,back:0,auto:true,brakeAssist:process.env.RALLY_BRAKE_ASSIST!=="off"});
   assert.ok(Number.isFinite(g.d)&&Number.isFinite(g.lat)&&Number.isFinite(g.vel),st.id+' nonfinite checkpoint at '+station);
   assert.equal(g.hits,0,st.id+' checkpoint collision at '+g.d);
  }
  assert.ok(g.d-station>3,st.id+' checkpoint failed to advance at '+station);assert.equal(g.recoveries,0);assert.ok(!g.done,st.id+' unexpectedly completed checkpoint');
  assert.ok(g.frame(16/9,'chase').world.every(Number.isFinite));
  checkpoints.push({station,advanced:+(g.d-station).toFixed(2),contacts:g.hits});
 }
 // Isolate the normal player finish threshold, rather than fast-forwarding
 // or counting an isolated near-finish step as a complete drive.
 g.reset(false);g.d=course.length-.02;g.running=true;g.vel=12;g.gear=2;g.clock=60;g.t=60;
 for(let i=0;i<12&&!g.done;i++)g.tick(1/120,{auto:true,gas:.3,turn:0});
 assert.ok(g.done&&Math.abs(g.d-course.length)<1e-6,st.id+' finish gate');
 fullResults.push({id:st.id,length:course.length,roadQuads,minArea,vertices:earth.length/12,checkpoints,finish:g.done});
 console.error('Full-WRC geometry/checkpoints verified:',st.id,course.length+' m',roadQuads+' road quads');
}
assert.equal(fullResults.length,80);
console.log(JSON.stringify({authoredFullDrives:results,fullWrcSampledDrives:fullResults},null,2));
console.log('PASS 80 full-WRC production routes ('+fullResults.reduce((n,r)=>n+r.length,0)+' m of loaded route, '+fullResults.reduce((n,r)=>n+r.roadQuads,0)+' road quads checked), '+fullResults.reduce((n,r)=>n+r.checkpoints.length,0)+' local 120-tick driving checkpoints and 80 normal finish gates. Long routes are sampled, not continuous drives.');

})().catch(error=>{console.error(error);process.exitCode=1});
