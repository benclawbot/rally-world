"use strict";
const fs=require('fs'),path=require('path'),z=require('zlib'),A=require('assert/strict');
const base=path.resolve(process.argv[2]),candidate=path.resolve(process.argv[3]),ids=process.argv.slice(4);
const root=path.join(base,'dist'),dst=path.join(candidate,'dist');
const oldSrc=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v144-event.js'),'utf8'),newSrc=fs.readFileSync(path.join(dst,'full-wrc-stage-worker-v144-service.js'),'utf8'),r=fs.readFileSync(path.join(dst,'rally.js'),'utf8');
const x=newSrc.indexOf('function build(stage,data){'),y=newSrc.indexOf('function attachHeight(',x),x2=r.indexOf('function build(stage,data){'),y2=r.indexOf('function attachHeight(',x2);A.equal(newSrc.slice(x,y),r.slice(x2,y2),'worker/runtime builder exact');
function build(s){const m={exports:{}};new Function('module','globalThis',s)(m,{});return m.exports;}
const idx=r.indexOf('const RallyBarriers=(()=>{'),end=r.indexOf('/* END_WORLD_BARRIER_CONTACTS */',idx),Barriers=new Function(r.slice(idx,end)+'\nreturn RallyBarriers;')();
const B0=build(oldSrc),B1=build(newSrc),stages=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages;
const get=p=>JSON.parse(z.gunzipSync(fs.readFileSync(p)));
function payload(stage){const p=get(path.join(root,stage.fullPack));
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes'],['full-wrc-v140','visualTerrainHighRes'],['full-wrc-v142','visualTerrainHighRes'],['full-wrc-v143-osm','osmVineyardV143']]){
  const f=path.join(root,'assets',dir,stage.id+'.json.gz');if(fs.existsSync(f))p[name]=get(f);
 }
 const h=z.gunzipSync(fs.readFileSync(path.join(root,stage.houseFile)));p.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));return p;
}
const eq=(a,b,label)=>A.equal(JSON.stringify(a),JSON.stringify(b),label);
for(const id of ids){
 const stage=stages.find(s=>s.id===id);A(stage);
 const a=B0.build(JSON.parse(JSON.stringify(stage)),payload(stage)),b=B1.build(JSON.parse(JSON.stringify(stage)),payload(stage));
 eq(a['course.json'],b['course.json'],id+' course');
 A(Buffer.from(b['earth.raw']).subarray(0,a['earth.raw'].byteLength).equals(Buffer.from(a['earth.raw'])),id+' original entire mesh prefix');
 A(Buffer.from(a['grove.raw']).equals(Buffer.from(b['grove.raw'])),id+' groves');
 eq(a['ranges.json'],b['ranges.json'].slice(0,a['ranges.json'].length),id+' old mesh range prefix');
 const {serviceKitV144:e,...kit}=b.fullWrcStats.roadsideKitV143;eq(kit,a.fullWrcStats.roadsideKitV143,id+' all prior kit exact');
 if(!e){A(Buffer.from(b['earth.raw']).equals(Buffer.from(a['earth.raw'])));eq(a['ranges.json'],b['ranges.json'],'unrelated exact ranges');Barriers.prepare(a);Barriers.prepare(b);eq(a['course.json'].roadside.shapes,b['course.json'].roadside.shapes,'unrelated exact physics');console.log(JSON.stringify({id,unrelated:true,identical:true}));global.gc?.();continue;} A(e.quads<=220);A(e.marshals>=0&&e.canopies>=0);
 const v=new Float32Array(b['earth.raw']),old=a['earth.raw'].byteLength/4;
 for(let i=old;i<v.length;i+=48){A([30,32,37,40].includes(v[i+11]),'unapproved tag '+v[i+11]);for(let j=0;j<48;j++)A(Number.isFinite(v[i+j]),'nonfinite');}
 A.equal(v.length-old,e.quads*48);
 Barriers.prepare(a);Barriers.prepare(b);eq(a['course.json'].roadside.shapes,b['course.json'].roadside.shapes,'physical colliders exact');
 const rows=a['course.json'].road,C=16,bins=new Map();let min=Infinity,checks=0;
 for(let i=0;i<rows.length-1;i++){const p=rows[i],q=rows[i+1];for(let x=Math.floor(Math.min(p[0],q[0])/C);x<=Math.floor(Math.max(p[0],q[0])/C);x++)for(let y=Math.floor(Math.min(p[1],q[1])/C);y<=Math.floor(Math.max(p[1],q[1])/C);y++){const k=x+','+y;if(!bins.has(k))bins.set(k,[]);bins.get(k).push(i);}}
 for(const rec of e.accepted){const [type,st,x,y,z,gap,r]=rec,R=type==='serviceTent'?9:type==='serviceTentFoot'?8.4:type==='serviceReflector'?4.65:4.5;let d=Infinity;
  for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)for(const k of bins.get((Math.floor(x/C)+i)+','+(Math.floor(y/C)+j))||[]){const a=rows[k],b=rows[k+1],dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/Math.max(dx*dx+dy*dy,1e-9)));d=Math.min(d,Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-(a[5]+(b[5]-a[5])*t));}
  A(d-r>=R-.001,id+' clearance '+[type,d,r,R]);A(Math.abs(d-r-gap)<.01);min=Math.min(min,d-r);checks++;
 }
 const result={id,exactOldGeometry:true,colliders:a['course.json'].roadside.shapes.length,checks,min,vertexGrowthPercent:(v.length-old)/old*100,...e,accepted:undefined};
 console.log(JSON.stringify(result));fs.writeFileSync(path.join(candidate,id+'-service-proof.json'),JSON.stringify({...result,accepted:e.accepted},null,2));global.gc?.();
}
