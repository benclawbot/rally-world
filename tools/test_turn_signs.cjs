/* Test the paint that a driver actually sees, not an authored "right" flag.
   Defaults to the released, content-addressed entry. RALLY_TEST_SOURCE can point
   at dist/rally.js for a candidate or a historical bundle to reproduce a bug. */
'use strict';
const fs=require('node:fs'),zlib=require('node:zlib'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {boot,loadStage}=require('./audit-v124/test-competition.cjs');
const entry=fs.readFileSync('dist/index.html','utf8').match(/<script src="(rally-[a-f0-9]{16}\.js)"/)[1];
const file=process.env.RALLY_TEST_SOURCE||'dist/'+entry,src=fs.readFileSync(file,'utf8'),qa=boot(file,'dist/assets',{search:'?qa=1'}),{RallyStage,Sn}=qa;
if(file==='dist/'+entry)assert.equal(entry,'rally-'+crypto.createHash('sha256').update(src).digest('hex').slice(0,16)+'.js');
const fragment=src.match(/\}else if\(tag==34\)\{([\s\S]*?)\}else if\(tag==35\)/)[1];
// Read the wave from the actual packed GLSL and sample its centre and wings;
// do not assume that an increasing U corresponds to a painted right arrow.
const wave=fragment.match(/float arrow=fract\(uv\.x\*([\d.]+)([+-][\d.]+)\*abs\(uv\.y-([\d.]+)\)\);/);
const threshold=Number(fragment.match(/step\(([\d.]+),arrow\)/)[1]);assert(wave);
function stripe(v){
 const edges=[];let was=false;
 for(let x=0;x<=4096;x++){
  const u=x/4096,q=u*Number(wave[1])+Number(wave[2])*Math.abs(v-Number(wave[3]));
  const white=q-Math.floor(q)>=threshold;
  if(x&&white&&!was)edges.push(u);was=white;
 }
 assert(edges.length>=2);
 return edges.sort((a,b)=>Math.abs(a-.5)-Math.abs(b-.5))[0];
}
const arm0=stripe(.12),apex=stripe(.5),arm1=stripe(.88);
function screenX(mat,point){
 const [x,y,z]=point,w=x*mat[3]+y*mat[7]+z*mat[11]+mat[15];assert(w>0,'board is behind approach camera');
 return (x*mat[0]+y*mat[4]+z*mat[8]+mat[12])/w;
}
// The original 12 boards test the authored legacy paint-only change. New
// country routes generate their own boards from measured centreline bends.
const rows=[],fullRows=[],mismatches=[];
function fullBend(road,station){
 // Recompute signed curvature from actual positions (not stored direction,
 // generated bend.dir or UV). The full-WRC kit places each board 13m before
 // the selected 20m curvature peak. Use local ±4m headings, unwrapped along
 // the original metre-sampled centreline, including tight hairpins.
 const center=station+13+50,angle=i=>Math.atan2(road[i+4][0]-road[i-4][0],road[i+4][1]-road[i-4][1]);
 let total=0,last=angle(center-10);
 for(let i=center-9;i<=center+10;i++){const next=angle(i),delta=next-last;total+=Math.atan2(Math.sin(delta),Math.cos(delta));last=next;}
 return total;
}
(async()=>{
for(const st of RallyStage.all){
 const a=await loadStage(qa,st,'dist/assets'),c=a['course.json'],p=new Float32Array(a['earth.raw']),road=c.road;
 if(st.id!=='fir-pass'&&!st.fullWrc){
  const raw=zlib.gunzipSync(fs.readFileSync('dist/assets/stage-tour/'+st.pack));
  const byte=20+raw.readUInt32LE(8),length=raw.readUInt32LE(12),original=new Float32Array(raw.buffer.slice(raw.byteOffset+byte,raw.byteOffset+byte+length));
  // No geometry, road paint, tape, number, or other prop may change in the
  // original authored stage's production parser.
  assert.equal(p.length,original.length,st.id+' legacy geometry length');
  for(let i=0;i<p.length;i++)if(p[i]!==original[i])assert(i%12===6&&p[i-i%12+11]===34);
 }
 const kit=st.fullWrc?a.fullWrcStats.roadsideKitV143:null;
 if(st.fullWrc)assert(kit&&Array.isArray(kit.accepted),st.id+' real roadside kit metadata');
 const actualBoards=kit?.accepted.filter(v=>v[0]==='chevron')||[],seenBoards=new Set();
 const fullCar=st.fullWrc?new Sn(c):null;
 let count=0;
 for(let i=0;i<p.length;i+=48){
  if(p[i+11]!==34)continue;
  count++;
  const x=(p[i]+p[i+12])*.5,y=(p[i+1]+p[i+13])*.5;
  let nearest=0,best=Infinity,stn,bend;
  if(st.fullWrc){
   // The generated kit metadata supplies placement station (a nearby
   // switchback branch may be closer in XY). Match the actual board quad to
   // its placement; recompute the indicated road change independently.
   let match=-1;
   for(let j=0;j<actualBoards.length;j++){if(seenBoards.has(j))continue;const r=actualBoards[j],d=(r[2]-x)**2+(r[3]-y)**2;if(d<best){match=j;best=d;}}
   assert(match>=0&&best<.02**2,st.id+' generated board placement match');seenBoards.add(match);stn=actualBoards[match][1];bend=fullBend(road,stn);
  }else{
   for(let j=0;j<road.length;j++){const d=(road[j][0]-x)**2+(road[j][1]-y)**2;if(d<best){nearest=j;best=d;}}
   stn=nearest-50;
   const tangent=(a,b)=>Math.atan2(road[nearest+b][0]-road[nearest+a][0],road[nearest+b][1]-road[nearest+a][1]);
   // Two road tangents well outside the sign, from positions, not stored flags or UVs.
   const change=tangent(16,28)-tangent(-28,-16);bend=Math.atan2(Math.sin(change),Math.cos(change));
  }
  assert(Math.abs(bend)>.15,st.id+' '+stn+'m direction is not a measurable bend');
  const car=fullCar||new Sn(c);car.reset(false);car.d=stn-(st.fullWrc?12:24);
  const frame=car.frame(16/9,false),mat=frame.world;
  const nx=p[i+3],ny=p[i+4],nz=p[i+5];assert(nx*(frame.eye[0]-x)+ny*(frame.eye[1]-y)+nz*(frame.eye[2]-p[i+2])>0,'approaching the unpainted back');
  const at=(u,v)=>{
   if(p[i+6]>p[i+18])u=1-u;
   const xyz=[];
   for(let k=0;k<3;k++)xyz.push((p[i+k]*(1-u)+p[i+12+k]*u)*(1-v)+(p[i+36+k]*(1-u)+p[i+24+k]*u)*v);
   return screenX(mat,xyz);
  };
  const tip=at(apex,.5)-(at(arm0,.12)+at(arm1,.88))*.5;
  assert(Math.abs(tip)>.0002,'painted tip has no resolvable screen displacement');
  const expected=bend<0?'left':'right',painted=tip<0?'left':'right';
  (st.fullWrc?fullRows:rows).push({stage:st.id,board_m:stn,road:expected,paint:painted});
  if(expected!==painted)mismatches.push(st.id+' '+stn+'m: '+painted+' arrow, '+expected+' road');
 }
 if(st.fullWrc){assert.equal(count,kit.chevrons,st.id+' generated board count');assert.equal(seenBoards.size,actualBoards.length,st.id+' matched all accepted boards');}
 else assert.equal(count,st.props?.chevrons||0,st.id+' board count');
 console.error('Turn boards verified:',st.id,count,st.fullWrc?'full-wrc':'legacy');
}
console.table(rows);assert.equal(RallyStage.all.filter(st=>!st.fullWrc).length,8);assert.equal(rows.length,12);
assert(rows.some(r=>r.stage==='panzerplatte'&&r.board_m===998&&r.road==='left'));
assert(rows.some(r=>r.stage==='panzerplatte'&&r.board_m===624&&r.road==='right'));
if(RallyStage.all.some(st=>st.fullWrc))assert(fullRows.length>0,'No generated full-WRC direction boards exercised');
assert.deepEqual(mismatches,[]);console.log('PASS: 12/12 original turn boards across eight practice assets; no other original paint or geometry changed. '+fullRows.length+' generated full-WRC turn boards match measured centreline.');
})().catch(error=>{console.error(error);process.exitCode=1;});
