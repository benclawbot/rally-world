const fs=require('fs'),zlib=require('zlib'),assert=require('node:assert/strict'),crypto=require('crypto');
const A=require('../../dist/full-wrc-stage-worker-v138.js'),B=require(process.argv[2]||'../../dist/full-wrc-stage-worker-v139.js');
const manifest=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json')).stages;
const j=p=>JSON.parse(zlib.gunzipSync(fs.readFileSync(p))),hash=v=>{let h=crypto.createHash('sha256'),e=Buffer.from(v['earth.raw']);for(const r of v['ranges.json'])if(r[2])h.update(e.subarray(r[1]*48,(r[1]+r[2])*48));return h.digest('hex')};
let report=[];
for(const id of ['sweden-ss08','sweden-ss02','germany-ss13']){
 const st=manifest.find(s=>s.id===id),d=j('dist/'+st.fullPack);d.visualTerrain=j('dist/assets/full-wrc-v135/'+st.id+'.json.gz');d.landCover=j('dist/assets/full-wrc-v136/'+st.id+'.json.gz');const h=zlib.gunzipSync(fs.readFileSync('dist/'+st.houseFile));d.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
 const a=A.build(st,d),b=B.build(st,d);assert.deepEqual(a['course.json'],b['course.json']);assert.equal(hash(a),hash(b));
 assert.equal(Buffer.compare(Buffer.from(a['grove.raw']),Buffer.from(b['grove.raw'])),0);
 const x=A.terrainModel(a['course.json'],d),y=B.terrainModel(b['course.json'],d);let tested=0;for(let i=50;i<a['course.json'].road.length-50;i+=32){const r=a['course.json'].road[i],w=r[5];for(let off of [-w-4,-w-1,0,w+1,w+4]){const X=r[0]+Math.cos(r[3])*off,Y=r[1]-Math.sin(r[3])*off;assert.equal(x.height(X,Y),y.height(X,Y));tested++}}
 const ar=a.fullWrcStats.vertices,br=b.fullWrcStats.vertices;
 if(st.typ==='swe')assert(br<ar);else assert(Buffer.compare(Buffer.from(a['earth.raw']),Buffer.from(b['earth.raw']))===0);
 report.push({id,verticesBefore:ar,verticesAfter:br,saved:ar-br,courseExact:true,roadExact:true,groveExact:true,heightSamples:tested});console.log(id,ar,br);
}
console.log(JSON.stringify(report,null,2));
