'use strict';
const fs=require('fs'),z=require('zlib'),path=require('path'),A=require('assert/strict'),crypto=require('crypto');
const [base,candidate]=process.argv.slice(2,4).map(p=>path.resolve(p)),ids=process.argv.slice(4),root=path.join(base,'dist'),dst=path.join(candidate,'dist'),get=p=>JSON.parse(z.gunzipSync(fs.readFileSync(p)));
const oldSrc=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v145.js'),'utf8'),newSrc=fs.readFileSync(path.join(dst,'full-wrc-stage-worker-v147.js'),'utf8'),r=fs.readFileSync(path.join(dst,'rally.js'),'utf8');
const x=newSrc.indexOf('function build(stage,data){'),y=newSrc.indexOf('function attachHeight(',x),x2=r.indexOf('function build(stage,data){'),y2=r.indexOf('function attachHeight(',x2);A.equal(newSrc.slice(x,y),r.slice(x2,y2),'worker/runtime builder exact');
function build(s){const m={exports:{}};new Function('module','globalThis',s)(m,{});return m.exports;}
const B0=build(oldSrc),B1=build(newSrc),stages=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages,idx=r.indexOf('const RallyBarriers=(()=>{'),end=r.indexOf('/* END_WORLD_BARRIER_CONTACTS */',idx),Barriers=new Function(r.slice(idx,end)+'\nreturn RallyBarriers;')();
function payload(stage,ftw=false){const p=get(path.join(root,stage.fullPack));
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes'],['full-wrc-v140','visualTerrainHighRes'],['full-wrc-v142','visualTerrainHighRes'],['full-wrc-v143-osm','osmVineyardV143'],['full-wrc-v143-canopy','canopyV143'],['full-wrc-v145-osm','osmRegionalV145'],['full-wrc-v146-osm','osmRegionalV145']]){
  const f=path.join(root,'assets',dir,stage.id+'.json.gz');if(fs.existsSync(f))p[name]=get(f);
 }
 const h=z.gunzipSync(fs.readFileSync(path.join(root,stage.houseFile)));p.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));
 const f=path.join(dst,'assets/full-wrc-v147-ftw',stage.id+'.json.gz');if(ftw&&fs.existsSync(f))p.ftwFieldsV147=get(f);return p;
}
const eq=(a,b,l)=>A.equal(JSON.stringify(a),JSON.stringify(b),l);
for(const id0 of ids){
 const missing=id0.endsWith(':missing'),id=id0.split(':')[0],stage=stages.find(s=>s.id===id);A(stage);
 const p=payload(stage,!missing),a=B0.build(JSON.parse(JSON.stringify(stage)),payload(stage)),b=B1.build(JSON.parse(JSON.stringify(stage)),p),stats=b.fullWrcStats.ftwStatsV147;
 eq(a['course.json'],b['course.json'],'course exact');eq(a['ranges.json'],b['ranges.json'],'ranges exact');eq(a['grove.json'],b['grove.json'],'grove meta exact');A(Buffer.from(a['grove.raw']).equals(Buffer.from(b['grove.raw'])));A(Buffer.from(a.canopyTargetsV143?.buffer||new ArrayBuffer(0)).equals(Buffer.from(b.canopyTargetsV143?.buffer||new ArrayBuffer(0))));
 const {ftwStatsV147,...old}=b.fullWrcStats;eq(a.fullWrcStats,old,'all old statistics and source kit exact');
 Barriers.prepare(a);Barriers.prepare(b);eq(a['course.json'].roadside.shapes,b['course.json'].roadside.shapes,'colliders exact');
 const v0=new Float32Array(a['earth.raw']),v1=new Float32Array(b['earth.raw']);A.equal(v0.length,v1.length,'same vertices');
 if(!stats){A(Buffer.from(a['earth.raw']).equals(Buffer.from(b['earth.raw'])));console.log(JSON.stringify({id,missing,unrelated:true,exactGeometry:true,colliders:a['course.json'].roadside.shapes.length}));global.gc?.();continue;}
 const src=p.ftwFieldsV147,mask=Buffer.from(src.mask,'base64'),records=[],C=32,bins=new Map(),rows=a['course.json'].road;
 for(let i=0;i<rows.length-1;i++){const p=rows[i],q=rows[i+1];for(let x=Math.floor(Math.min(p[0],q[0])/C);x<=Math.floor(Math.max(p[0],q[0])/C);x++)for(let y=Math.floor(Math.min(p[1],q[1])/C);y<=Math.floor(Math.max(p[1],q[1])/C);y++){const k=x+','+y;if(!bins.has(k))bins.set(k,[]);bins.get(k).push(i);}}
 function gap(x,y){let d=Infinity;for(let i=-9;i<=9;i++)for(let j=-9;j<=9;j++)for(const k of bins.get((Math.floor(x/C)+i)+','+(Math.floor(y/C)+j))||[]){const a=rows[k],b=rows[k+1],dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/Math.max(dx*dx+dy*dy,1e-9)));d=Math.min(d,Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-(a[5]+(b[5]-a[5])*t));}return d;}
 let min=Infinity,cat=[0,0,0,0],checked=0,roadChecked=0;
 for(const range of a['ranges.json']){
   const start=range[1]*12,end=start+range[3]*12;
   for(let i=start;i<end;i+=12){
    for(let j=0;j<12;j++)if(j!==8)A.equal(v0[i+j],v1[i+j],'only color channel');
    if(range[2]){A.equal(v0[i+8],v1[i+8],'road+shoulder exact');roadChecked++;}
    if(v0[i+8]===v1[i+8])continue;
    A(!range[2]);A.equal(v0[i+11],2);A(v0[i+8]<=.68&&v0[i+8]>=-.12);A(Math.abs(v0[i+6])>=12);
    const x=v0[i],y=v0[i+1],X=Math.floor((x-src.minX)/4),Y=Math.floor((y-src.minY)/4),code=mask[Y*392+X];A(code>0&&code<=32);
    A(Math.abs(v1[i+8]-(2.2+(code-1)*.075))<1e-5);
    const d=gap(x,y);A(d>=10-.01);min=Math.min(min,d);cat[Math.floor((code-1)/8)]++;checked++;
    records.push([x,y,code,d]);
   }
 }
 A.equal(checked,stats.changedVertices);A(checked>200,'too little meaningful source visible');eq(cat,stats.cropCategoryVertices,'category counts');
 const report={id,exactGeometry:true,colliders:a['course.json'].roadside.shapes.length,vertexCount:v0.length/12,changedVertices:checked,independentMasks:checked,roadChecked,minimumIndependentGap:min,cat,stats};
 console.log(JSON.stringify(report));fs.writeFileSync(path.join(candidate,'ftw-proof.json'),JSON.stringify({...report,records},null,2));
 global.gc?.();
}
