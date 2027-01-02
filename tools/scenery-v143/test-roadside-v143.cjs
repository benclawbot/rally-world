"use strict";
const fs=require('fs'),path=require('path'),z=require('zlib'),A=require('assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks');
const base=path.resolve(process.argv[2]),candidate=path.resolve(process.argv[3]),ids=process.argv.slice(4);
const root=path.join(base,'dist'),dst=path.join(candidate,'dist');
const oldSrc=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v142.js'),'utf8'),newSrc=fs.readFileSync(path.join(dst,'full-wrc-stage-worker-v143.js'),'utf8'),r=fs.readFileSync(path.join(dst,'rally.js'),'utf8');
const a=newSrc.indexOf('function build(stage,data){'),b=newSrc.indexOf('function attachHeight(',a),a2=r.indexOf('function build(stage,data){'),b2=r.indexOf('function attachHeight(',a2);A.equal(newSrc.slice(a,b),r.slice(a2,b2),'worker/runtime builder exact');
function build(s){const m={exports:{}};new Function('module','globalThis',s)(m,{});return m.exports;}
const full=fs.readFileSync(path.join(root,'rally.js'),'utf8'),barrierStart=full.indexOf('const RallyBarriers=(()=>{'),barrierEnd=full.indexOf('/* END_WORLD_BARRIER_CONTACTS */',barrierStart),Barriers=new Function(full.slice(barrierStart,barrierEnd)+'\nreturn RallyBarriers;')();
const B0=build(oldSrc),B1=build(newSrc),stages=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages;
const get=p=>JSON.parse(z.gunzipSync(fs.readFileSync(p)));
function payload(stage,osm=false){const p=get(path.join(root,stage.fullPack));
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes'],['full-wrc-v140','visualTerrainHighRes'],['full-wrc-v142','visualTerrainHighRes']]){
  const f=path.join(root,'assets',dir,stage.id+'.json.gz');if(fs.existsSync(f))p[name]=get(f);
 }
 const h=z.gunzipSync(fs.readFileSync(path.join(root,stage.houseFile)));p.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
 if(osm&&stage.id==='germany-ss17')p.osmVineyardV143=get(path.join(dst,'assets/full-wrc-v143-osm/germany-ss17.json.gz'));
 return p;
}
const eq=(a,b,label)=>A.equal(JSON.stringify(a),JSON.stringify(b),label);
function groups(a){const p=Buffer.from(a['grove.raw']),out=[];let off=0;for(const c of a['grove.json']){out.push(p.subarray(off,off+c*12*4));off+=c*12*4;}return out;}
function collisionHashes(a){
 const v=new Float32Array(a['earth.raw']),out=[],counts={},tags=new Set([21,22,23,27,31,33,36,41,44,47]);let n=0;
 for(let i=0;i<v.length;i+=48){const tag=v[i+11];if(tags.has(tag)){out.push(Buffer.from(v.buffer,i*4,48*4));counts[tag]=(counts[tag]||0)+1;n++;}}
 return {n,counts,sha:crypto.createHash('sha256').update(Buffer.concat(out)).digest('hex')};
}
for(const id0 of ids){const osm=id0.endsWith(':osm'),id=id0.split(':')[0],stage=stages.find(s=>s.id===id);A(stage);const p=payload(stage),start=performance.now(),a=B0.build(JSON.parse(JSON.stringify(stage)),p),beforeMS=performance.now()-start;const q=payload(stage,osm),t=performance.now(),b=B1.build(JSON.parse(JSON.stringify(stage)),q),afterMS=performance.now()-t;
 eq(a['course.json'],b['course.json'],id+' course & existing physics metadata');eq(a.fullWrcStats.mappedSettlementsV138,b.fullWrcStats.mappedSettlementsV138,id+' old mapped houses');
 const va=Buffer.from(a['earth.raw']),vb=Buffer.from(b['earth.raw']),g0=groups(a),g1=groups(b),kit=b.fullWrcStats.roadsideKitV143;
 if(!osm){A(vb.subarray(0,va.length).equals(va),'existing terrain bytes');eq(a['ranges.json'],b['ranges.json'].slice(0,a['ranges.json'].length),'existing ranges');A(Buffer.from(a['grove.raw']).equals(Buffer.from(b['grove.raw'])),'existing all groves');}
 else{
  for(let i=0;i<g0.length;i++)if(i!==10&&i!==12)A(g0[i].equals(g1[i]),id+' protected grove group '+i);
  // All original road/shoulder/terrain geometry before agricultural and
  // mapped-settlement additions, with exact original ranges for prefix.
  const roadEnd=a['ranges.json'].findLastIndex(x=>x[2]>0)+1;A(roadEnd>0);
  const r=a['ranges.json'][roadEnd-1],end=(r[1]+r[3])*12*4;
  A(vb.subarray(0,end).equals(va.subarray(0,end)),'all road and shoulder bytes');
  A(b.fullWrcStats.agricultureV138.mappedPlantCount>0,'mapped vines were not placed');
  eq(b.fullWrcStats.agricultureV138.mappedVineyardV143,true,'mapped source recognized');
 }
 eq(collisionHashes(a),collisionHashes(b),id+' collider material bytes/order');
 Barriers.prepare(a);Barriers.prepare(b);
 const Aidx=a['course.json'].roadside,Bidx=b['course.json'].roadside;
 function canonical(s){return {kind:s.kind,b:s.b,p:s.p,x:s.x,y:s.y,r:s.r,prop:s.prop&&{kind:s.prop.kind,mass:s.prop.mass,fold:s.prop.fold,b:s.prop.b,surfaces:s.prop.surfaces},...(!osm?{damageId:s.damageId}: {})};}
 A.equal(Aidx.shapes.length,Bidx.shapes.length,id+' actual physical collider count');
 for(let i=0;i<Aidx.shapes.length;i++)eq(canonical(Aidx.shapes[i]),canonical(Bidx.shapes[i]),id+' actual collider '+i);
 A.equal(Aidx.props.length,Bidx.props.length,id+' actual props count');

 A(kit.quads<=10000&&kit.pages<=Math.ceil(stage.length/384)+2);A(kit.minimumRoadGap>=1.949,'roadside road gap');
 A(kit.posts>8,'too few roadside posts');const tags={},v=new Float32Array(b['earth.raw']),first=v.length-kit.quads*48;
 for(let i=first;i<v.length;i+=48){const tag=v[i+11];A([34,37,40,32].includes(tag),'unsafe tag '+tag);tags[tag]=(tags[tag]||0)+1;for(let j=0;j<48;j++)A(Number.isFinite(v[i+j]),'nonfinite');}
 A.equal(v.length-first,kit.quads*48);
 // Direct all-road exact continuous segment validation for every accepted prop.
 // Independent coarse road grid for fast lookup; all actual one-meter segments.
 const records=kit.accepted,rows=a['course.json'].road,C=16,bins=new Map();
 for(let i=0;i<rows.length-1;i++){const p=rows[i],q=rows[i+1];for(let x=Math.floor(Math.min(p[0],q[0])/C);x<=Math.floor(Math.max(p[0],q[0])/C);x++)for(let y=Math.floor(Math.min(p[1],q[1])/C);y<=Math.floor(Math.max(p[1],q[1])/C);y++){const k=x+','+y;if(!bins.has(k))bins.set(k,[]);bins.get(k).push(i);}}
 let independentMin=Infinity,checked=0;
 for(const rec of records){const [type,st,x,y,z,gap,r]=rec,R=type==='post'?1.95:type==='chevron'?2.2:type==='fence'?11.2:18.2;let min=Infinity;
  for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)for(const k of bins.get((Math.floor(x/C)+i)+','+(Math.floor(y/C)+j))||[]){const a=rows[k],b=rows[k+1],dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/Math.max(dx*dx+dy*dy,1e-9)));min=Math.min(min,Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-(a[5]+(b[5]-a[5])*t));}
  A(min-r>=R-.001,id+' independent road clearance '+[type,min,r,R]);A(Math.abs(min-r-gap)<.01||(!Number.isFinite(min)&&gap===null),'reported gap mismatch');independentMin=Math.min(independentMin,min-r);checked++;
 }
 const report={id,osm,actualColliderCount:Aidx.shapes.length,actualPropCount:Aidx.props.length,beforeMS:Math.round(beforeMS),afterMS:Math.round(afterMS),originalVertices:a.fullWrcStats.vertices,finalVertices:b.fullWrcStats.vertices,deltaBytes:vb.length-va.length,oldRoadAndColliderGeometryExact:true,protectedGrovesExact:true,oldMappedHouseGeometryExact:true,independentRoadChecks:checked,independentMinimumGap:independentMin,kit:{...kit,accepted:undefined},tags,agri0:a.fullWrcStats.agricultureV138,agri1:b.fullWrcStats.agricultureV138};
 console.log(JSON.stringify(report));fs.writeFileSync(path.join(candidate,id+(osm?'-osm':'')+'-proof.json'),JSON.stringify({...report,accepted:records},null,2));if(global.gc)global.gc();
}
