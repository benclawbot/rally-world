const fs=require('fs'),zlib=require('zlib'),crypto=require('crypto'),{performance}=require('perf_hooks'),path=require('path'),assert=require('assert');
const A=require('./builder-baseline.js'),B=require('./builder.js');
const decode=p=>JSON.parse(zlib.gunzipSync(fs.readFileSync(p))),hash=v=>crypto.createHash('sha256').update(v).digest('hex'),hashObj=v=>hash(JSON.stringify(v));
const P=['monte-carlo-ss14','portugal-ss10','finland-ss02','corsica-ss01','spain-ss01','wales-ss02','sweden-ss02','germany-ss01','estonia-ss02'];
const stages=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json')).stages.sort((a,b)=>(P.includes(a.id)?P.indexOf(a.id):99)-(P.includes(b.id)?P.indexOf(b.id):99));
const visual=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v135/manifest.json')),mask=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v136/manifest.json'));
function asset(p,sha){const b=fs.readFileSync(p);assert.equal(hash(b),sha);return zlib.gunzipSync(b)}
function load(s){
 const id=s.id,route=asset(s.fullPack.replace(/^assets\//,'dist/assets/'),s.fullSha),d=JSON.parse(route);
 d.visualTerrain=JSON.parse(asset('dist/assets/full-wrc-v135/'+id+'.json.gz',visual[id].sha256));
 d.landCover=JSON.parse(asset('dist/assets/full-wrc-v136/'+id+'.json.gz',mask[id].sha256));
 let b=asset('dist/'+s.houseFile,s.houseSha);
 d.house=new Float32Array(b.length/4);for(let i=0;i<d.house.length;i++)d.house[i]=b.readFloatLE(i*4);
 return d;
}
function checkCourse(s,d){
 const a=A.makeCourse(s,d),b=B.makeCourse(s,d);assert.equal(hashObj(a),hashObj(b));assert.equal(a.length,s.length);
 const at=A.terrainModel(a,d),bt=B.terrainModel(b,d),rows=a.road;
 for(let i=0;i<rows.length;i+=Math.max(1,Math.floor(rows.length/100))){
  const p=rows[i];for(const n of [-250,-50,-10,0,10,50,250]){
   const x=p[0]+Math.cos(p[3])*n,y=p[1]-Math.sin(p[3])*n;
   const h=at.height(x,y),h2=bt.height(x,y);assert(Number.isFinite(h)&&Object.is(h,h2),'physical terrain height changed');
  }
 }
 return hashObj(a.road);
}
function build(builder,s,d){
 const t=performance.now(),v=builder.build(s,d),time=performance.now()-t,c=v['course.json'],e=new Float32Array(v['earth.raw']),g=new Float32Array(v['grove.raw']);
 let roadHash=crypto.createHash('sha256'),nroad=0,nterrain=0,terrainMin=Infinity,terrainMax=-Infinity;
 const buf=Buffer.from(e.buffer),tags={};
 for(const r of v["ranges.json"])if(r[2]>0){roadHash.update(buf.subarray(r[1]*48,(r[1]+r[3])*48));nroad+=r[3]}
 for(let i=0;i<e.length;i+=12){
  for(let j=0;j<12;j++)assert(Number.isFinite(e[i+j]),'nonfinite geometry');
  const tag=e[i+11];tags[tag]=(tags[tag]||0)+1;
  
  if(tag===2||tag===3){nterrain++;terrainMin=Math.min(terrainMin,e[i+8]);terrainMax=Math.max(terrainMax,e[i+8]);}
 }
 for(let i=0;i<g.length;i++)assert(Number.isFinite(g[i]),'nonfinite grove');
 const {landCoverV136,...flags}=c.stage;
 return {time:Math.round(time),road:hashObj(c.road),roadGeometry:roadHash.digest('hex'),nroad,colliders:hashObj(c.solid),colliderCount:c.solid.length,flags:hashObj(flags),landCoverV136:!!landCoverV136,stats:v.fullWrcStats,earthCount:e.length/12,groveCount:g.length/12,tags,terrainMin,terrainMax,nterrain,rssMB:Math.round(process.memoryUsage().rss/1048576)};
}
async function main(){
 const report={method:"Node builder parity, CPU geometry construction timings only, not FPS. Exact SHA256 on full rows/road tagged float data, colliders and stage flags. Full finite scan.",completed:[],errors:[]};
 for(const s of stages){if(!P.includes(s.id))continue;
  if(process.argv[2]&&s.id!==process.argv[2])continue;
  const id=s.id;
  try{
   let start=Date.now();if(![s.fullPack.replace(/^assets\//,'dist/assets/'),'dist/assets/full-wrc-v135/'+id+'.json.gz','dist/'+s.houseFile].every(p=>fs.existsSync(p)))throw Error('missing stage inputs');
   const d=load(s),courseHash=checkCourse(s,d);
   let a=build(A,s,d);global.gc?.();let b=build(B,s,d);global.gc?.();
   assert.equal(a.road,courseHash,"course to build road");assert.equal(a.road,b.road,"road rows");assert.equal(a.roadGeometry,b.roadGeometry,"road and shoulder ribbon");assert.equal(a.colliders,b.colliders,"colliders");assert.equal(a.flags,b.flags,"flags");assert(b.landCoverV136);assert(b.earthCount>0&&b.groveCount>0&&b.earthCount<10e6&&b.groveCount<500000);
   const delta={vertices:b.earthCount-a.earthCount,trees:b.stats.trees-a.stats.trees};
   const v={id,length:s.length,old:a,new:b,delta,coverage:d.landCover.coverage,classCounts:d.landCover.classCounts,elapsedSeconds:(Date.now()-start)/1000};
   report.completed.push(v);console.log(id,'PASS',a.time,b.time,'ms',delta, 'rss',a.rssMB,b.rssMB);
  }catch(e){report.errors.push({id,error:e.stack});console.log(id,'FAIL',e.message);}
  fs.writeFileSync('audit-final'+(process.argv[2]?'-'+process.argv[2]:'')+'.json',JSON.stringify(report,null,2));
 }
}
main();
