const fs=require('fs'),zlib=require('zlib'),assert=require('node:assert/strict'),crypto=require('crypto');
const A=require('../../dist/full-wrc-stage-worker-v137.js'),B=require(process.argv[2]||'../../../rally-v138-work/snow-builder.js');
const list=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json')).stages.filter(s=>s.typ==='swe');
const j=p=>JSON.parse(zlib.gunzipSync(fs.readFileSync(p)));
let checked=0,maxDelta=0,changed=0;
for(const s of list){
 const d=j('dist/'+s.fullPack);d.visualTerrain=j('dist/assets/full-wrc-v135/'+s.id+'.json.gz');d.landCover=j('dist/assets/full-wrc-v136/'+s.id+'.json.gz');const h=zlib.gunzipSync(fs.readFileSync('dist/'+s.houseFile));d.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
 const a=A.makeCourse(s,d),b=B.makeCourse(s,d);assert.deepEqual(a,b);
 const x=A.terrainModel(a,d),y=B.terrainModel(b,d),rows=a.road;
 for(let i=50;i<rows.length-50;i+=Math.max(1,Math.floor(rows.length/180))){
  const p=rows[i],width=p[5];for(let off of [-width,-width*.5,0,width*.5,width]){
   const X=p[0]+Math.cos(p[3])*off,Y=p[1]-Math.sin(p[3])*off;
   assert.equal(x.height(X,Y),y.height(X,Y),'road height changed');checked++;
  }
  for(let sign of [-1,1])for(let off of [.2,1.3,2.4,4,5.8,10]){
   const X=p[0]+Math.cos(p[3])*sign*(width+off),Y=p[1]-Math.sin(p[3])*sign*(width+off),delta=y.height(X,Y)-x.height(X,Y);
   assert(delta>=-1e-7&&delta<.53,'out-of-bounds berm');if(delta>0)changed++;maxDelta=Math.max(maxDelta,delta);
  }
 }
 if(s.id==='sweden-ss08'){
  const g=A.build(s,d),h=B.build(s,d),e=Buffer.from(g['earth.raw']),f=Buffer.from(h['earth.raw']);
  assert.deepEqual(g['course.json'],h['course.json']);assert.deepEqual(g['grove.json'],h['grove.json']);
  const hh=v=>{let h=crypto.createHash('sha256');for(const r of v['ranges.json'])if(r[2]>0){const e=Buffer.from(v['earth.raw']);h.update(e.subarray(r[1]*48,(r[1]+r[2])*48))}return h.digest('hex')};
  assert.equal(hh(g),hh(h),'road vertex buffer changed');console.log('Road vertices exact',s.id,'total vertices',g.fullWrcStats.vertices,h.fullWrcStats.vertices);
 }
}
assert(changed>0&&maxDelta>.2);console.log(JSON.stringify({stages:list.length,roadSamples:checked,offroadChangedSamples:changed,maxBermHeightMetres:maxDelta,courseMetadataEqual:true,roadRibbonEqual:true},null,2))
