const fs=require('fs'),z=require('zlib'),assert=require('node:assert/strict'),crypto=require('crypto'),vm=require('vm'),{performance}=require('perf_hooks');
const A=require('../../dist/full-wrc-stage-worker-v132.js'),B=require('../../dist/full-wrc-stage-worker-v135.js');
const manifest=require('../../dist/assets/full-wrc-v132/manifest.json'),ids=['portugal-ss10','corsica-ss09','finland-ss02','sweden-ss01','wales-ss03','monte-carlo-ss01'];
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const out=[];
for(const id of ids){const s=manifest.stages.find(st=>st.id===id);if(!s)continue;const data=JSON.parse(z.gunzipSync(fs.readFileSync('dist/'+s.fullPack)));
const start=performance.now(),a=A.build(s,data),middle=performance.now(),visual=JSON.parse(z.gunzipSync(fs.readFileSync('dist/assets/full-wrc-v135/'+id+'.json.gz'))),b=B.build(s,{...data,visualTerrain:visual}),end=performance.now();assert.equal(hash(JSON.stringify(a['course.json'].road)),hash(JSON.stringify(b['course.json'].road)));
const P=new Float32Array(a['earth.raw']),Q=new Float32Array(b['earth.raw']);let road=0;
for(let i=0;i<a['ranges.json'].length;i++){const [_,base,n]=a['ranges.json'][i];if(!n)break;const other=b['ranges.json'][i];assert.equal(other[2],n);for(let k=0;k<n*12;k++)assert.equal(P[base*12+k],Q[other[1]*12+k]);road+=n/4;}
assert(Q.every(Number.isFinite));assert.equal(b['ranges.json'].reduce((n,r)=>n+r[3],0),Q.length/12);assert(b['ranges.json'].every(r=>r[3]%4===0));
A.attachHeight(a['course.json'],data);B.attachHeight(b['course.json'],{...data,visualTerrain:visual});
for(let i=50;i<s.length+50;i+=37){const r=b['course.json'].road[i];for(const off of [-12,-3,0,3,12]){const x=r[0]+Math.cos(r[3])*off,y=r[1]-Math.sin(r[3])*off;assert.equal(a['course.json'].heightAt(x,y),b['course.json'].heightAt(x,y));}}
const counts={id,roadQuads:road,oldVertices:P.length/12,newVertices:Q.length/12,oldMs:Math.round(middle-start),newMs:Math.round(end-middle),oldTrees:a.fullWrcStats.trees,newTrees:b.fullWrcStats.trees};console.log(JSON.stringify(counts));out.push(counts);global.gc?.();}
assert(out.length>=4);fs.writeFileSync('docs/audit-v135/geometry-checks.json',JSON.stringify(out,null,2));
const runtime=fs.readFileSync('dist/rally.js','utf8'),hstart=runtime.indexOf('const RallyChaseHUDV135='),hend=runtime.indexOf('function Ce(){',hstart);
const elements={};const get=id=>elements[id]??={hidden:true,textContent:'',attrs:{},setAttribute(k,v){this.attrs[k]=v},classList:{toggle(k,v){this[k]=v}}};
const ctx={document:{getElementById:get},ie:(c,d)=>[Math.sin(d/500)*80,d,0],Di:t=>String(t)};
vm.createContext(ctx);vm.runInContext(runtime.slice(hstart,hend)+';globalThis.H=RallyChaseHUDV135;',ctx);
const car={c:{length:1000},clock:8,d:250};ctx.H.sync(car,'chase');assert(!get('chase-stage-v135').hidden);assert(get('hud').classList['chase-stage-v135']);assert(get('chase-track-base').attrs.d.startsWith('M'));assert.equal(get('chase-stage-clock').textContent,'8');assert.equal(get('chase-stage-distance').textContent,'0.25 / 1.00 km');let a=get('chase-track-fill').attrs['stroke-dasharray'];car.d=750;ctx.H.sync(car,'chase');assert.notEqual(get('chase-track-fill').attrs['stroke-dasharray'],a);ctx.H.sync(car,'roof');assert(get('chase-stage-v135').hidden);car.c.world=true;ctx.H.sync(car,'chase');assert(get('chase-stage-v135').hidden);console.log('PASS chase HUD, route progress, camera/mode visibility');
