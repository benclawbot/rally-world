/* Production stage preparation regression (no WebGL stub draw or invented roads).
 * Run from recovered Rally World checkout: node <this path> <candidate rally.js>. */
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks');
const path=require('path'),root=path.join(process.cwd(),'dist/assets/')+'/',src=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8');
let baseline=process.argv[3]?fs.readFileSync(process.argv[3],'utf8'):src;
if(baseline.includes('/* Stage story V113.')){const start=baseline.indexOf('/* Stage story V113.'),end=baseline.indexOf('function prepareBackdrop(a){',start);assert(start>=0&&end>start);baseline=baseline.slice(0,start)+baseline.slice(end);baseline=baseline.replace('\n stageStoryV113(a);','');}
const cut=s=>s.slice(0,s.indexOf('var Cn='));
const parse=s=>{const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1&damage=off&car=works'},matchMedia:()=>({matches:false}),innerWidth:1200,innerHeight:675,devicePixelRatio:1,addEventListener(){},document:{createElement:()=>({getContext:()=>({})})}};vm.createContext(ctx);vm.runInContext(cut(s)+';globalThis.qa={RallyStage};})();',ctx);return ctx.qa.RallyStage};
const A=parse(baseline),B=parse(src);
const hash=b=>crypto.createHash('sha256').update(b).digest('hex'),buf=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),rows=[];
function stage(api,id){if(id==='fir-pass')return Object.fromEntries(['course.json','ranges.json','grove.json','earth.raw','grove.raw'].map(f=>[f,f.endsWith('.json')?JSON.parse(fs.readFileSync(root+f)):buf(zlib.gunzipSync(fs.readFileSync(root+f+'.gz')))]));const d=api.find(id),b=buf(zlib.gunzipSync(fs.readFileSync(root+'stage-tour/'+d.pack)));return api.parse(b,d);}
function collisionHash(c){const r=c.roadside;return hash(JSON.stringify({shapes:r.shapes.map(x=>[x.damageId,x.kind,x.b,x.p]),props:r.props.map(x=>[x.first,x.length,x.kind,x.b])}));}
for(const id of ['fir-pass','ouninpohja','fafe','monte-lerno','turini-entrevaux','vargasen','panzerplatte','sweet-lamb']){
 const aa=stage(A,id),bb=stage(B,id);const start=performance.now();A.prepareBackdrop(aa);const baseMs=performance.now()-start;const t=performance.now();B.prepareBackdrop(bb);const candidateMs=performance.now()-t;
 const x=aa['earth.raw'],y=bb['earth.raw'],a=aa['course.json'],b=bb['course.json'],orig=aa['ranges.json'];
 assert.equal(hash(Buffer.from(x)),hash(Buffer.from(y,0,x.byteLength)),id+' original terrain/props changed');
 assert.equal(hash(Buffer.from(aa['grove.raw'])),hash(Buffer.from(bb['grove.raw'])),id+' vegetation roots changed');
 assert.equal(collisionHash(a),collisionHash(b),id+' collision face/prop IDs changed');
 assert.equal(JSON.stringify(a.road),JSON.stringify(b.road),id+' centerline changed');
 assert.equal(JSON.stringify(a.solid),JSON.stringify(b.solid),id+' solid list changed');
 assert.equal(JSON.stringify(orig),JSON.stringify(bb['ranges.json'].slice(0,orig.length)),id+' original ranges changed');
 assert.equal(bb['ranges.json'].length,orig.length+4,id+' wrong number of new checked event pockets');
 assert.equal(b.storyV113.length,4,id+' wrong number of story sites');
 const p=new Float32Array(y,x.byteLength),road=b.road;let gap=Infinity;
 for(let j=0;j<p.length;j+=12){assert(p.slice(j,j+12).every(Number.isFinite));let near=Infinity;for(let i=0;i<road.length;i+=2){const r=road[i];near=Math.min(near,Math.hypot(r[0]-p[j],r[1]-p[j+1])-r[5]);}gap=Math.min(gap,near);}
 assert(gap>1.0,id+' scenery near road corridor '+gap);
 B.prepareBackdrop(bb);assert.equal(bb['earth.raw'],y,id+' duplicated story geometry on renderer reinitialization');assert.equal(bb['ranges.json'].length,orig.length+4);
 rows.push({id,stories:b.storyV113.length,extraBytes:y.byteLength-x.byteLength,extraTriangles:p.length/12*1.5,minRoadGap:+gap.toFixed(2),baselinePrepareMs:+baseMs.toFixed(1),candidatePrepareMs:+candidateMs.toFixed(1)});
}
console.log(JSON.stringify({status:'PASS',stages:rows,contract:'original conditioned terrain and props, grove roots, road, solid list, collision shape IDs and ranges byte-identical; four appended culling ranges; no repeated append'},null,2));
