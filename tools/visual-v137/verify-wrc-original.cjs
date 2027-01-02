const fs=require('fs'),zlib=require('zlib'),crypto=require('crypto'),{performance}=require('perf_hooks'),assert=require('assert'),path=require('path');
const root='dist';
const A=require('../scenery-v136/builder.js'),B=require('./builder-before-snow.js');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex'),str=x=>hash(JSON.stringify(x)),de=p=>JSON.parse(zlib.gunzipSync(fs.readFileSync(p)));
const all=JSON.parse(fs.readFileSync(root+'/assets/full-wrc-v132/manifest.json')).stages;
const ids=['monte-carlo-ss14','corsica-ss01','portugal-ss10','finland-ss02','wales-ss02','sweden-ss02','germany-ss01','estonia-ss02','spain-ss01'];
let report=[];
for(let id of ids){const s=all.find(q=>q.id===id),d=de(root+'/'+s.fullPack);d.visualTerrain=de(root+'/assets/full-wrc-v135/'+id+'.json.gz');d.landCover=de(root+'/assets/full-wrc-v136/'+id+'.json.gz');const p=zlib.gunzipSync(fs.readFileSync(root+'/'+s.houseFile));d.house=new Float32Array(p.buffer.slice(p.byteOffset,p.byteOffset+p.byteLength));
 let a=A.makeCourse(s,d),b=B.makeCourse(s,d);assert.equal(str(a),str(b));const x=A.terrainModel(a,d),y=B.terrainModel(b,d);
 let check=0;for(let i=0;i<a.road.length;i+=Math.max(1,Math.floor(a.road.length/100))){const p=a.road[i];for(let t of [-200,-50,-10,0,10,50,200]){let px=p[0]+Math.cos(p[3])*t,py=p[1]-Math.sin(p[3])*t;assert.equal(x.height(px,py),y.height(px,py));check++}}
 const build=(v)=>{let start=performance.now();const r=v.build(s,d),ms=performance.now()-start,buf=Buffer.from(r['earth.raw']),road=crypto.createHash('sha256');for(const q of r['ranges.json'])if(q[2]>0)road.update(buf.subarray(q[1]*48,(q[1]+q[3])*48));const c=r['course.json'];let f=new Float32Array(r['earth.raw']),g=new Float32Array(r['grove.raw']);for(let n of f)assert(Number.isFinite(n));for(let n of g)assert(Number.isFinite(n));let heights=[],shadowPositions=crypto.createHash('sha256');for(let i=0;i<g.length;i+=12)shadowPositions.update(Buffer.from(g.buffer,i*4,8));return {course:str(c),road:road.digest('hex'),solid:str(c.solid),shadowPositions:shadowPositions.digest('hex'),landCover:c.stage.landCoverV136,geometry:r.fullWrcStats,grove:r['grove.json'],ms,memMB:Math.round(process.memoryUsage().rss/1048576)}};
 let v=build(A);global.gc();let w=build(B);global.gc();assert.equal(v.course,w.course,'course flag');assert.equal(v.road,w.road,'road geometry');assert.equal(v.solid,w.solid,'colliders');assert.equal(v.shadowPositions,w.shadowPositions,'foliage xy');assert.equal(str(v.grove),str(w.grove),'foliage counts');assert(w.landCover);
 assert(w.geometry.vertices/v.geometry.vertices<1.16,'budget');
 const o={id,check,old:v,new:w};report.push(o);console.log(id,'PASS',v.geometry.vertices,w.geometry.vertices,Math.round(v.ms),Math.round(w.ms),v.geometry.trees,w.geometry.trees);fs.writeFileSync('verify-final.json',JSON.stringify(report,null,2));
}
