"use strict";
const fs=require('fs'),path=require('path'),z=require('zlib'),A=require('assert/strict');
const base=path.resolve(process.argv[2]),candidate=path.resolve(process.argv[3]),ids=process.argv.slice(4),root=path.join(base,'dist'),dst=path.join(candidate,'dist');
const oldSrc=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v145.js'),'utf8'),newSrc=fs.readFileSync(path.join(dst,'full-wrc-stage-worker-v145.js'),'utf8'),r=fs.readFileSync(path.join(dst,'rally.js'),'utf8');
const x=newSrc.indexOf('function build(stage,data){'),y=newSrc.indexOf('function attachHeight(',x),x2=r.indexOf('function build(stage,data){'),y2=r.indexOf('function attachHeight(',x2);A.equal(newSrc.slice(x,y),r.slice(x2,y2),'worker/runtime builder exact');
function build(s){const m={exports:{}};new Function('module','globalThis',s)(m,{});return m.exports;}
const idx=r.indexOf('const RallyBarriers=(()=>{'),end=r.indexOf('/* END_WORLD_BARRIER_CONTACTS */',idx),Barriers=new Function(r.slice(idx,end)+'\nreturn RallyBarriers;')();
const B0=build(oldSrc),B1=build(newSrc),stages=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages,get=p=>JSON.parse(z.gunzipSync(fs.readFileSync(p)));
function payload(stage,regional=false){const p=get(path.join(root,stage.fullPack));
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes'],['full-wrc-v140','visualTerrainHighRes'],['full-wrc-v142','visualTerrainHighRes'],['full-wrc-v143-osm','osmVineyardV143'],['full-wrc-v143-canopy','canopyV143']]){
  const f=path.join(root,'assets',dir,stage.id+'.json.gz');if(fs.existsSync(f))p[name]=get(f);
 }
 const h=z.gunzipSync(fs.readFileSync(path.join(root,stage.houseFile)));p.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
 const old=path.join(root,'assets/full-wrc-v145-osm',stage.id+'.json.gz');if(fs.existsSync(old))p.osmRegionalV145=get(old);const f=path.join(dst,'assets/full-wrc-v146-osm',stage.id+'.json.gz');if(regional&&fs.existsSync(f))p.osmRegionalV145=get(f);return p;
}
const eq=(a,b,label)=>A.equal(JSON.stringify(a),JSON.stringify(b),label);
function inside(x,y,poly){let inside=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){let a=poly[i],b=poly[j];if((a[1]>y)!=(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inside=!inside;}return inside;}
for(const id0 of ids){
 const fail=id0.endsWith(':missing'),id=id0.split(':')[0],stage=stages.find(s=>s.id===id);A(stage);
 const p=payload(stage,!fail),src=p.osmRegionalV145;
 const a=B0.build(JSON.parse(JSON.stringify(stage)),payload(stage)),b=B1.build(JSON.parse(JSON.stringify(stage)),p);
 eq(a['course.json'],b['course.json'],id+' course');
 A(Buffer.from(b['earth.raw']).subarray(0,a['earth.raw'].byteLength).equals(Buffer.from(a['earth.raw'])),id+' prior mesh prefix');
 A(Buffer.from(a['grove.raw']).equals(Buffer.from(b['grove.raw'])),id+' groves');
 eq(a['ranges.json'],b['ranges.json'].slice(0,a['ranges.json'].length),id+' old mesh range prefix');
 if(a.fullWrcStats.roadsideKitV143.osmRegionalV145){A(Buffer.from(a['earth.raw']).equals(Buffer.from(b['earth.raw'])));eq(a.fullWrcStats,b.fullWrcStats,id+' V145 prior source exact');Barriers.prepare(a);Barriers.prepare(b);eq(a['course.json'].roadside.shapes,b['course.json'].roadside.shapes,'physical colliders exact');console.log(JSON.stringify({id,previousV145:true,exactGeometry:true,collidersExact:a['course.json'].roadside.shapes.length}));global.gc?.();continue;}
 const {osmRegionalV145:e,...kit}=b.fullWrcStats.roadsideKitV143;eq(kit,a.fullWrcStats.roadsideKitV143,id+' prior kit exact');
 Barriers.prepare(a);Barriers.prepare(b);eq(a['course.json'].roadside.shapes,b['course.json'].roadside.shapes,'physical colliders exact');
 if(!e){A(Buffer.from(a['earth.raw']).equals(Buffer.from(b['earth.raw'])));console.log(JSON.stringify({id,fail,unrelated:true,exactGeometry:true,collidersExact:a['course.json'].roadside.shapes.length}));global.gc?.();continue;}
 const v=new Float32Array(b['earth.raw']),start=a['earth.raw'].byteLength/4;
 A(e.quads<=10500);A.equal(v.length-start,e.quads*48);A((v.length-start)/start<.039);
 for(let i=start;i<v.length;i+=48){A([24,25,26,28,40,46,49].includes(v[i+11]),'unapproved tag '+v[i+11]);for(let j=0;j<48;j++)A(Number.isFinite(v[i+j]),'nonfinite');}
 const rows=a['course.json'].road,C=32,bins=new Map();let min=Infinity,checks=0,fitChecks=0;
 for(let i=0;i<rows.length-1;i++){const p=rows[i],q=rows[i+1];for(let x=Math.floor(Math.min(p[0],q[0])/C);x<=Math.floor(Math.max(p[0],q[0])/C);x++)for(let y=Math.floor(Math.min(p[1],q[1])/C);y<=Math.floor(Math.max(p[1],q[1])/C);y++){const k=x+','+y;if(!bins.has(k))bins.set(k,[]);bins.get(k).push(i);}}
 function gap(x,y){let d=Infinity;for(let i=-9;i<=9;i++)for(let j=-9;j<=9;j++)for(const k of bins.get((Math.floor(x/C)+i)+','+(Math.floor(y/C)+j))||[]){const a=rows[k],b=rows[k+1],dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/Math.max(dx*dx+dy*dy,1e-9)));d=Math.min(d,Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-(a[5]+(b[5]-a[5])*t));}return d;}
 for(const o of e.accepted){
  const {type,x,y,r,way}=o,req=type.startsWith('mappedHouse')?13:type==='mappedPowerPole'?18:o.required;const d=gap(x,y)-r;
  A(d>=req-.01,id+' independent clearance '+[type,d,req]);
  if(o.clearance!==null)A(Math.abs(d-o.clearance)<.01,'gap mismatch '+[d,o.clearance]);min=Math.min(min,d);checks++;
  if(type.startsWith('mappedHouse')){const source=src.buildings.find(p=>p.way===way);A(source);A.equal(x,source.center[0]);A.equal(y,source.center[1]);A.equal(o.axis,source.axis);const [W,L]=o.extent,co=Math.cos(o.axis),si=Math.sin(o.axis);
   for(let i=0;i<=10;i++)for(let j=0;j<=10;j++){const u=W*(i/10-.5),v=L*(j/10-.5);A(inside(x+co*u-si*v,y+si*u+co*v,source.ring),'source fit');fitChecks++;}
  }else if(type==='mappedLine'){const source=src.lines.find(p=>p.way===way);A(source);for(const p of o.segment){let d=Infinity;for(let i=1;i<source.points.length;i++){const a=source.points[i-1],b=source.points[i],ux=b[0]-a[0],uy=b[1]-a[1],t=Math.max(0,Math.min(1,((p[0]-a[0])*ux+(p[1]-a[1])*uy)/(ux*ux+uy*uy||1)));d=Math.min(d,Math.hypot(p[0]-a[0]-ux*t,p[1]-a[1]-uy*t));}A(d<.001,'line source position');fitChecks++;}}
 }
 let spanChecks=0;
 for(const span of e.acceptedSpans||[]){const source=src.lines.find(p=>p.way===span.way);A(source);A(source.points.some(p=>JSON.stringify(p)===JSON.stringify(span.pointA)));A(source.points.some(p=>JSON.stringify(p)===JSON.stringify(span.pointB)));for(let i=0;i<span.samples;i++){const t=i/(span.samples-1),x=span.pointA[0]+(span.pointB[0]-span.pointA[0])*t,y=span.pointA[1]+(span.pointB[1]-span.pointA[1])*t;A(gap(x,y)>=span.required-.01,'actual source wire span clearance');spanChecks++;}}
 const result={id,spanChecks,exactGeometry:true,colliders:a['course.json'].roadside.shapes.length,checks,fitChecks,min,vertexGrowthPercent:(v.length-start)/start*100,...e,accepted:undefined,acceptedSpans:undefined};
 console.log(JSON.stringify(result));fs.writeFileSync(path.join(candidate,id+'-regional-proof.json'),JSON.stringify({...result,accepted:e.accepted,acceptedSpans:e.acceptedSpans},null,2));global.gc?.();
}
