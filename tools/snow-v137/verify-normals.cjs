const fs=require('fs'),zlib=require('zlib'),assert=require('node:assert/strict');
const A=require('../scenery-v136/builder.js'),B=require(process.argv[2]||'../../../rally-v137-work/snow/builder-test.js');
const manifest=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json')),st=manifest.stages.find(s=>s.id==='sweden-ss08');
const j=p=>JSON.parse(zlib.gunzipSync(fs.readFileSync(p)));
const d=j('dist/'+st.fullPack);d.visualTerrain=j('dist/assets/full-wrc-v135/'+st.id+'.json.gz');d.landCover=j('dist/assets/full-wrc-v136/'+st.id+'.json.gz');const h=zlib.gunzipSync(fs.readFileSync('dist/'+st.houseFile));d.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
const a=A.build(st,d),b=B.build(st,d);assert.deepEqual(a['course.json'],b['course.json']);assert.deepEqual(a['ranges.json'],b['ranges.json']);
assert.equal(Buffer.compare(Buffer.from(a['grove.raw']),Buffer.from(b['grove.raw'])),0);
const x=new Float32Array(a['earth.raw']),y=new Float32Array(b['earth.raw']);assert.equal(x.length,y.length);
let changed=0,normalError=0;
for(let i=0;i<x.length;i+=12){for(let k of [0,1,2,6,7,8,9,10,11])assert.equal(x[i+k],y[i+k]);if(x[i+3]!==y[i+3]||x[i+4]!==y[i+4]||x[i+5]!==y[i+5]){assert.equal(x[i+11],2);assert(x[i+6]>=0&&x[i+6]<=11);changed++;normalError=Math.max(normalError,Math.abs(Math.hypot(y[i+3],y[i+4],y[i+5])-1))}}
assert(changed>0);assert(normalError<1e-5);
console.log(JSON.stringify({stage:st.id,vertices:x.length/12,unchangedVertexPositions:x.length/12,changedShoulderNormals:changed,maxNormalError:normalError,courseAndRangesEqual:true,vegetationEqual:true},null,2));
