const fs=require('fs'),zlib=require('zlib'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('crypto');
const p=process.argv[2],s=fs.readFileSync(p,'utf8'),i=s.indexOf('const RallyMeasuredHorizonV144=(()=>{'),j=s.indexOf('globalThis.RallyMeasuredHorizonV144=',i);
const box={};vm.createContext(box);vm.runInContext(s.slice(i,j)+'globalThis.decode=RallyMeasuredHorizonV144.decode;',box);
const boundary=JSON.parse(fs.readFileSync(__dirname+'/monte-ss09-boundary.json')),manifest=JSON.parse(fs.readFileSync(__dirname+'/mesh-proof.json'));
const gz=fs.readFileSync(__dirname+'/monte-ss09-horizon-mesh.bin.gz');assert.equal(crypto.createHash('sha256').update(gz).digest('hex'),manifest.sha256);
const data=zlib.gunzipSync(gz),raw=data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength);
const course={stage:{id:boundary.stage},baseElevation:boundary.baseElevation};
const near=new Float32Array(boundary.values.length*12);
for(let i=0;i<boundary.values.length;i++){const k=i*12;near.set(boundary.values[i],k);near[k+11]=2;}
const got=box.decode(raw,course,near.buffer);assert(got);assert.equal(got.seam,596);assert.equal(got.idx.length,43116);
near[2]+=.0002;assert.equal(box.decode(raw,course,near.buffer),null);near[2]=boundary.values[0][2];
assert.equal(box.decode(null,course,near.buffer),null);assert.equal(box.decode(raw,{...course,baseElevation:course.baseElevation+1},near.buffer),null);
const bad=raw.slice(0);new Uint8Array(bad)[0]=0;assert.equal(box.decode(bad,course,near.buffer),null);
assert.equal(box.decode(raw,{stage:{id:'other'},baseElevation:course.baseElevation},near.buffer),null);
console.log(JSON.stringify({validActualSeam:true,exactSeamPoints:got.seam,triangles:got.idx.length/3,sha256:manifest.sha256,mutatedHeightFallback:true,missingFallback:true,baseElevationFallback:true,badFormatFallback:true,wrongStageFallback:true}));
