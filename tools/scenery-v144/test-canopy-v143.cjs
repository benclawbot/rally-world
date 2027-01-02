'use strict';
const fs=require('fs'),path=require('path'),z=require('zlib'),A=require('assert/strict'),crypto=require('crypto');
const base=path.resolve(process.argv[2]),candidate=path.resolve(process.argv[3]),root=base+'/dist',dst=candidate+'/dist';
const id='finland-ss02',stage=JSON.parse(fs.readFileSync(root+'/assets/full-wrc-v132/manifest.json')).stages.find(x=>x.id===id);
const get=p=>JSON.parse(z.gunzipSync(fs.readFileSync(p)));
const old=require(root+'/full-wrc-stage-worker-v142.js'),now=require(dst+'/full-wrc-stage-worker-v143.js');
const load=(canopy=false)=>{const p=get(root+'/'+stage.fullPack);
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes'],['full-wrc-v140','visualTerrainHighRes'],['full-wrc-v142','visualTerrainHighRes']]){const f=root+'/assets/'+dir+'/'+id+'.json.gz';if(fs.existsSync(f))p[name]=get(f);}
 const h=z.gunzipSync(fs.readFileSync(root+'/'+stage.houseFile));p.house=new Float32Array(h.buffer.slice(h.byteOffset,h.byteOffset+h.byteLength));if(canopy)p.canopyV143=get(dst+'/assets/full-wrc-v143-canopy/'+id+'.json.gz');return p;
}
const p=load(),q=load(true),a=old.build(stage,p),b=now.build(stage,q),fallback=now.build(stage,p);
const same=(x,y,label)=>A.equal(JSON.stringify(x),JSON.stringify(y),label);
for(const k of ['course.json','ranges.json','grove.json']){same(a[k],b[k],k);same(a[k],fallback[k],'fallback '+k)}
for(const k of ['grove.raw','earth.raw']){A(Buffer.from(a[k]).equals(Buffer.from(b[k])),k);A(Buffer.from(a[k]).equals(Buffer.from(fallback[k])),'fallback '+k);}
A.equal(fallback.canopyTargetsV143,undefined);A.equal(typeof b.fullWrcStats.canopyStatsV143,'object');A(b.fullWrcStats.canopyStatsV143.matchedExistingRoots>300);
A.equal(crypto.createHash('sha256').update(Buffer.from(q.canopyV143.values,'base64')).digest('hex'),q.canopyV143.dataSHA256);
const full=fs.readFileSync(root+'/rally.js','utf8'),start=full.indexOf('const RallyBarriers=(()=>{'),end=full.indexOf('/* END_WORLD_BARRIER_CONTACTS */',start),barriers=new Function(full.slice(start,end)+'\nreturn RallyBarriers;')();barriers.prepare(a);barriers.prepare(b);
A.equal(a['course.json'].roadside.shapes.length,b['course.json'].roadside.shapes.length);
for(let i=0;i<a['course.json'].roadside.shapes.length;i++)same(a['course.json'].roadside.shapes[i],b['course.json'].roadside.shapes[i],'exact collider '+i);
const transform=new Function(fs.readFileSync(path.join(__dirname,'canopy-visual-v143.js'),'utf8')+'\nreturn canopyVisualGroveV143;')();
const mesh=JSON.parse(fs.readFileSync(root+'/assets/plants.json')),cards=JSON.parse(fs.readFileSync(root+'/assets/forest.json'));
b['course.json'].fullWrcStats=b.fullWrcStats;const original=new Float32Array(b['grove.raw']),out=transform(b,mesh,cards),plain=transform(fallback,mesh,cards);
A(plain.buffer===fallback['grove.raw']);A(out.buffer!==b['grove.raw']);let changed=0,min=Infinity,max=-Infinity,minH=Infinity,maxH=0,off=0;
for(let g=0;g<b['grove.json'].length;g++){for(let n=0;n<b['grove.json'][g];n++,off+=12){for(let k=0;k<12;k++){if(out[off+k]===original[off+k])continue;A.equal(k,6,'only visual vertical scale');A(g<10);changed++;const f=out[off+6]/original[off+6],h=out[off+6]*Math.max(mesh[g][3],cards[g][1]);A(f>=.7299&&f<=1.4801);A(h>=7.2*original[off+6]-.001,'no phantom vertical collider');min=Math.min(min,f);max=Math.max(max,f);minH=Math.min(minH,h);maxH=Math.max(maxH,h);}}}
A(changed>300);A(Buffer.from(original.buffer).equals(Buffer.from(a['grove.raw'])));
const bad=load(true);bad.canopyV143.values='AA==';const invalid=now.build(stage,bad);A.equal(invalid.canopyTargetsV143,undefined);A(Buffer.from(invalid['grove.raw']).equals(Buffer.from(a['grove.raw'])));
const report={id,originalColliders:a['course.json'].roadside.shapes.length,oldEarthGroveCourseRangesExact:true,invalidFallbackExact:true,metaTestChangedVisualHeights:changed,metaTestMinScale:min,metaTestMaxScale:max,metaTestMinHeight:minH,metaTestMaxHeight:maxH,stats:b.fullWrcStats.canopyStatsV143,renderMetaTest:b.fullWrcStats.canopyRenderV143};
console.log(JSON.stringify(report,null,2));
fs.writeFileSync(candidate+'/canopy-proof.json',JSON.stringify(report,null,2));
