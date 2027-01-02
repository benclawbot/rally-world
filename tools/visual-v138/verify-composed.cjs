const fs=require('fs'),zlib=require('zlib'),assert=require('node:assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks');
const A=require('../../dist/full-wrc-stage-worker-v137.js'),B=require(process.argv[2]||'../../dist/full-wrc-stage-worker-v138.js');
const m=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json')).stages;
const ids=['monte-carlo-ss14','portugal-ss10','finland-ss02','corsica-ss01','sweden-ss08','spain-ss03','germany-ss02','wales-ss02','estonia-ss02','germany-ss13'];
const j=p=>JSON.parse(zlib.gunzipSync(fs.readFileSync(p)));
const hash=s=>{let h=crypto.createHash('sha256'),e=Buffer.from(s['earth.raw']);for(const r of s['ranges.json'])if(r[2])h.update(e.subarray(r[1]*48,(r[1]+r[2])*48));return h.digest('hex')};
let report=[];
for(const id of ids){
 const s=m.find(s=>s.id===id),d=j('dist/'+s.fullPack);d.visualTerrain=j('dist/assets/full-wrc-v135/'+id+'.json.gz');d.landCover=j('dist/assets/full-wrc-v136/'+id+'.json.gz');const h=zlib.gunzipSync(fs.readFileSync('dist/'+s.houseFile));d.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
 let t=performance.now(),a=A.build(s,d),aMs=performance.now()-t;global.gc?.();t=performance.now();let b=B.build(s,d),bMs=performance.now()-t;global.gc?.();
 assert.deepEqual(a['course.json'],b['course.json']);assert.equal(hash(a),hash(b));
 const x=A.terrainModel(a['course.json'],d),y=B.terrainModel(b['course.json'],d),rows=a['course.json'].road;
 let checked=0;for(let i=50;i<rows.length-50;i+=Math.max(1,Math.floor(rows.length/80))){const p=rows[i],w=p[5];for(let off of [-w,-w*.5,0,w*.5,w]){const X=p[0]+Math.cos(p[3])*off,Y=p[1]-Math.sin(p[3])*off;assert.equal(x.height(X,Y),y.height(X,Y));checked++}}
 for(const k of ['earth.raw','grove.raw']){let a=new Float32Array(b[k]);for(let i=0;i<a.length;i++)assert(Number.isFinite(a[i]),id+' nonfinite');}
 const houses=b.fullWrcStats.mappedSettlementsV138||[],agri=b.fullWrcStats.agricultureV138||{};
 assert(houses.every(h=>h.landCover>=.60&&h.roadClearance>=16),id+' house clearance');
 const r={id,aMs,bMs,roadSamples:checked,verticesBefore:a.fullWrcStats.vertices,verticesAfter:b.fullWrcStats.vertices,treesBefore:a.fullWrcStats.trees,treesAfter:b.fullWrcStats.trees,mappedHouses:houses.length,agriculture:agri,courseExact:true,roadBytesExact:true};report.push(r);console.log(id,JSON.stringify(r));fs.writeFileSync(process.argv[3]||'v138-geometry.json',JSON.stringify(report,null,2));
}
