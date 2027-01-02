'use strict';
// Execute exact old/new full selected-stage workers and substitute ONLY
// the actual complete candidate terrain VBO bytes into the previously
// captured unchanged renderer stream. This is valid only if the newly
// built old VBO equals actual baseline GPU-uploaded bytes EXACTLY and
// every nonshoulder/geometry invariant and course/grove/ranges match.
const fs=require('fs'),path=require('path'),zlib=require('zlib'),A=require('assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist'),id=process.argv[2],proof=path.join(base,'rally-v142-shoulder/proof');
const read=p=>fs.readFileSync(p,'utf8'),v141=read(path.join(root,'full-wrc-stage-worker-v141.js')),candidate=read(path.join(base,'rally-v142-shoulder/worker.js')),runtime=read(path.join(base,'rally-v142-shoulder/candidate.js'));
function region(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i);A(i>=0&&j>i);return s.slice(i,j);}
A.equal(region(v141,'function foldRepairV141(','function build(stage,data){'),region(candidate,'function foldRepairV141(','function build(stage,data){'),'V141 helper changed');
A.equal(region(candidate,'function foldRepairV141(','function attachHeight('),region(runtime,'function foldRepairV141(','function attachHeight('),'worker/runtime builder parity');
function load(s){const m={exports:{}};new Function('module','globalThis',s)(m,{});return m.exports;}
const stage=JSON.parse(read(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages.find(x=>x.id===id);
function payload(){const p=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack))));
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes'],['full-wrc-v140','visualTerrainHighRes']]){
  const f=path.join(root,'assets',dir,id+'.json.gz');if(fs.existsSync(f))p[name]=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));
 }
 const raw=zlib.gunzipSync(fs.readFileSync(path.join(root,stage.houseFile)));p.house=new Float32Array(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));return p;
}
function make(s){return load(s).build(JSON.parse(JSON.stringify(stage)),payload());}
const old=make(v141),now=make(candidate);
for(const k of ['course.json','ranges.json','grove.json','fullWrcStats'])A.equal(JSON.stringify(old[k]),JSON.stringify(now[k]),id+' '+k+' changed');
A(Buffer.from(old['grove.raw']).equals(Buffer.from(now['grove.raw'])),id+' grove changed');
const t=JSON.parse(read(path.join(proof,id+'-before.json'))),bin=fs.readFileSync(path.join(proof,id+'-before.bin'));
const d=t.commands.find(q=>q[0]=='bufferData'&&q[1]===34962&&q[2]?.n>1000000)[2];
A.equal(d.n,old['earth.raw'].byteLength);A.equal(d.n,now['earth.raw'].byteLength);
const gpu=bin.subarray(d.b,d.b+d.n),original=Buffer.from(old['earth.raw']),corrected=Buffer.from(now['earth.raw']);
if(!gpu.equals(original)){
 const A1=new Float32Array(original.buffer,original.byteOffset,original.byteLength/4),B1=new Float32Array(gpu.buffer,gpu.byteOffset,gpu.byteLength/4);
 let changed=0,examples=[];for(let i=0;i<A1.length;i++)if(A1[i]!==B1[i]){changed++;if(examples.length<8)examples.push([i,i%12,A1[i],B1[i]]);}
 console.error('Actual V141 GPU upload has renderer-side processing; will NOT substitute unverified buffer',changed,examples);process.exit(2);
}
if(process.argv.includes('--verify-existing')){
 const actual=fs.readFileSync(path.join(proof,id+'-after.bin'));A(actual.subarray(d.b,d.b+d.n).equals(corrected),'actual integrated runtime VBO differs from exact worker output');console.log('Existing integrated runtime candidate VBO byte-identical to full worker.');
}else{
 corrected.copy(bin,d.b);
 fs.writeFileSync(path.join(proof,id+'-after.bin'),bin);fs.writeFileSync(path.join(proof,id+'-after.json'),JSON.stringify(t));
}
const report={stage:id,exactOldWorkerGPUBytes:true,verifiedExistingRuntimeCandidate:process.argv.includes('--verify-existing'),oldWorkerBytes:original.length,newWorkerBytes:corrected.length,courseAndColliderExact:true,rangesExact:true,groveBytesExact:true,builderStatsExact:true,originalV141HelperExact:true,workerEmbeddedBuilderExact:true,workerSHA:crypto.createHash('sha256').update(candidate).digest('hex')};fs.writeFileSync(path.join(proof,id+'-full-worker.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
