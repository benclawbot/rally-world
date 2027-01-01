'use strict';
const assert=require('node:assert/strict'),fs=require('fs'),z=require('zlib'),vm=require('vm'),crypto=require('crypto'),{performance}=require('perf_hooks');
const src=fs.readFileSync('dist/rally.js','utf8'),cut=src.indexOf(';function Es(r,e,t)');assert(cut>0);
const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1'},matchMedia:()=>({matches:false}),innerWidth:1280,innerHeight:720,devicePixelRatio:1,addEventListener(){},document:{createElement:()=>({getContext:()=>({})})}};
vm.createContext(ctx);vm.runInContext(src.slice(0,cut)+';globalThis.qa={Sn,ie,RallyStage,RallyFullWRCV132,RallyRunTape};})();',ctx);
const B=ctx.RallyFullWRCBuilder,{Sn,ie,RallyStage}=ctx.qa,m=require('../../dist/assets/full-wrc-v132/manifest.json');
assert.equal(m.stages.length,80);assert.equal(RallyStage.all.length,88);
const split=Number(process.argv[2]||0),parts=Number(process.argv[3]||1);
const report=[];
for(const [i,s]of m.stages.entries()){if(i%parts!==split)continue;
 const start=performance.now(),b=fs.readFileSync('dist/'+s.fullPack);assert.equal(crypto.createHash('sha256').update(b).digest('hex'),s.fullSha);
 const data=JSON.parse(z.gunzipSync(b));assert.equal(data.terrain.coverage,1);
 const house=z.gunzipSync(fs.readFileSync('dist/'+s.houseFile));data.house=new Float32Array(house.buffer.slice(house.byteOffset,house.byteOffset+house.length));
 const a=B.build(s,data),c=a['course.json'];B.attachHeight(c,data);assert.equal(c.length,s.length);assert(c.road.length>=c.length+100);
 assert(c.road.every(r=>r.length===6&&r.every(Number.isFinite)&&r[5]>=1.4));
 const earth=new Float32Array(a['earth.raw']);assert(earth.every(Number.isFinite));assert.equal(a['ranges.json'].reduce((n,r)=>n+r[3],0),earth.length/12);assert(a['ranges.json'].every(r=>r[2]<=r[3]&&r[3]%4===0));
 let roadQuads=0,minArea=Infinity;for(const [_,base,n]of a['ranges.json'])for(let i=base*12;i<(base+n)*12;i+=48){let U=(earth[i+12]-earth[i])*(earth[i+25]-earth[i+1])-(earth[i+13]-earth[i+1])*(earth[i+24]-earth[i]);let V=(earth[i+24]-earth[i])*(earth[i+37]-earth[i+1])-(earth[i+25]-earth[i+1])*(earth[i+36]-earth[i]);assert(U>-.002&&V>-.002,s.id+' inverted road '+[U,V]);minArea=Math.min(minArea,U,V);roadQuads++;}
 const g=new Sn(c);g.reset(false);const original=c.road[50],end=c.road[c.length+50];assert(Math.hypot(original[0]-data.points[0][0],original[1]-data.points[0][1])<.02);assert(Math.hypot(end[0]-data.points.at(-1)[0],end[1]-data.points.at(-1)[1])<.02);
 for(const f of [0,.25,.5,.75,.99]){g.d=s.length*f;g.lat=0;g.yaw=0;g.vel=15;g.gear=2;g.tick(1/120,{auto:true,gas:.25,turn:0});const frame=g.frame(16/9,'chase');assert(frame.world.every(Number.isFinite));}
 const notes=ctx.qa.RallyFullWRCV132.notes(c);assert(notes.length>=2&&notes.at(-1).at===s.length);assert(notes.every((n,i)=>i===0||n.at>=notes[i-1].at));
 // Verify normal completion threshold without pretending to drive the full stage.
 g.reset(false);g.d=s.length-.02;g.running=true;g.vel=12;g.gear=2;g.clock=60;g.t=60;
 for(let i=0;i<12&&!g.done;i++)g.tick(1/120,{auto:true,gas:.3,turn:0});
 assert(g.done&&Math.abs(g.d-s.length)<1e-6,s.id+' finish gate');
 const item={id:s.id,km:s.length/1e3,roadQuads,triangles:a.fullWrcStats.vertices/2,tiles:a.fullWrcStats.tiles,trees:a.fullWrcStats.trees,bytes:earth.byteLength,notes:notes.length,ms:Math.round(performance.now()-start),finish:g.done,removedSpurs:c.removedLoops};
 report.push(item);console.log(JSON.stringify(item));if(global.gc)global.gc();
}
fs.writeFileSync('docs/audit-v132/verify-'+split+'.json',JSON.stringify(report,null,2));console.log('PASS',report.length);
