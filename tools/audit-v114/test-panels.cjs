/* Native stage preparation contract. From Rally World checkout:
 * node /path/test.cjs <V113 baseline rally.js> <candidate rally.js> */
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks');
const root='dist/assets/',[oldFile,newFile]=process.argv.slice(2);
assert(oldFile&&newFile);
const parse=file=>{const s=fs.readFileSync(file,'utf8'),cut=s.indexOf('var Cn=');
 const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1&damage=off&car=works'},matchMedia:()=>({matches:false}),innerWidth:1200,innerHeight:675,devicePixelRatio:1,addEventListener(){},document:{createElement:()=>({getContext:()=>({})})}};
 vm.createContext(ctx);vm.runInContext(s.slice(0,cut)+';globalThis.qa={RallyStage};})();',ctx);return ctx.qa.RallyStage;
};
const A=parse(oldFile),B=parse(newFile),hash=b=>crypto.createHash('sha256').update(b).digest('hex'),buf=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);
function stage(api,id){if(id==='fir-pass')return Object.fromEntries(['course.json','ranges.json','grove.json','earth.raw','grove.raw'].map(f=>[f,f.endsWith('.json')?JSON.parse(fs.readFileSync(root+f)):buf(zlib.gunzipSync(fs.readFileSync(root+f+'.gz')))]));const d=api.find(id),b=buf(zlib.gunzipSync(fs.readFileSync(root+'stage-tour/'+d.pack)));return api.parse(b,d);}
function collisionHash(c){const r=c.roadside;return hash(JSON.stringify({shapes:r.shapes.map(x=>[x.damageId,x.kind,x.b,x.p]),props:r.props.map(x=>[x.first,x.length,x.kind,x.b])}));}
const counts=(v,tag)=>{let n=0;for(let i=11;i<v.length;i+=48)if(v[i]===tag)n++;return n;};
const ids=['fir-pass','ouninpohja','fafe','monte-lerno','turini-entrevaux','vargasen','panzerplatte','sweet-lamb'],rows=[];
for(const id of ids){
 const a=stage(A,id),b=stage(B,id),origRangeNum=a['ranges.json'].length,origBytes=a['earth.raw'].byteLength;
 A.prepareBackdrop(a);B.prepareBackdrop(b);
 const x=a['earth.raw'],y=b['earth.raw'],ca=a['course.json'],cb=b['course.json'],ra=a['ranges.json'],rb=b['ranges.json'];
 assert.equal(hash(Buffer.from(x,0,origBytes)),hash(Buffer.from(y,0,origBytes)),id+' original terrain/art changed');
 assert.equal(hash(Buffer.from(a['grove.raw'])),hash(Buffer.from(b['grove.raw'])),id+' grove changed');
 assert.equal(collisionHash(ca),collisionHash(cb),id+' collision IDs changed');
 assert.equal(JSON.stringify(ca.road),JSON.stringify(cb.road),id+' route changed');
 assert.equal(JSON.stringify(ra.slice(0,origRangeNum)),JSON.stringify(rb.slice(0,origRangeNum)),id+' original culling ranges changed');
 assert.equal(ra.length,origRangeNum+4);assert.equal(rb.length,origRangeNum+4);
 assert.equal(ca.storyV113.length,4);assert.equal(cb.storyV113.length,4);
 let removed=0,removedFaces=0,staggered=0;
 for(let i=0;i<4;i++){
  const prior=ca.storyV113[i],next=cb.storyV113[i],r1=ra[origRangeNum+i],r2=rb[origRangeNum+i];
  assert.equal(JSON.stringify({...prior,vertices:0}),JSON.stringify({...next,vertices:0}),id+' story position changed');
  const v1=Buffer.from(x,r1[1]*48,r1[3]*48),v2=Buffer.from(y,r2[1]*48,r2[3]*48),diff=v1.length-v2.length;
  assert(diff>0&&diff%192===0,id+' no board deletion');
  const priorRetained=new Float32Array(x,r1[1]*48+diff,r2[3]*12),nextRetained=new Float32Array(y,r2[1]*48,r2[3]*12);
  let moved=0;
  for(let j=0;j<priorRetained.length;j+=12){
   const d=Math.hypot(priorRetained[j]-nextRetained[j],priorRetained[j+1]-nextRetained[j+1],priorRetained[j+2]-nextRetained[j+2]);
   if(d>1e-6){assert(Math.abs(d-.02)<.00015,id+' unexpected fixture displacement '+d);moved++;}
   for(let t=3;t<12;t++)assert.equal(priorRetained[j+t],nextRetained[j+t],id+' fixture material or normals changed');
  }
  assert.equal(moved,prior.shelter?32:0,id+' wrong brace vertex count');staggered+=moved;
  const oldMesh=new Float32Array(x,r1[1]*48,r1[3]*12),newMesh=new Float32Array(y,r2[1]*48,r2[3]*12);
  assert.equal(counts(oldMesh,40),1,id+' old numbered panel header absent');
  assert.equal(counts(newMesh,40),0,id+' numbered panel header still exists');
  removed+=diff;removedFaces+=diff/192;
 }
 B.prepareBackdrop(b);assert.equal(b['earth.raw'],y,id+' duplicate append on renderer re-init');
 rows.push({stage:id,pockets:4,panelsRemoved:4,verticesRemoved:removed/48,facesRemoved:removedFaces,bytesRemoved:removed,remainingFixturesIdenticalExceptStaggeredBraceVertices:staggered,originalGeometryByteIdentical:true,collisionIDsIdentical:true});
}
console.log(JSON.stringify({status:'PASS',count:rows.reduce((n,r)=>n+r.panelsRemoved,0),stages:rows},null,2));
