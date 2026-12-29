/* Exercise actual immutable runtime URL expressions and both normal and
 * legacy-BUNDLE texture-loader paths. No GPU/audio payload changes. */
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('crypto');
const dist=path.resolve(process.argv[2]||'dist');
const prior='rally-19538af1b1d5d1c0.js';
const entry=fs.readFileSync(path.join(dist,'index.html'),'utf8').match(/<script src="(rally-[a-f0-9]{16}\.js)">/)[1];
const results={},required=new Map(),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function need(p,category,hash){
 p=String(p).split('?')[0]; assert(!p.startsWith('/')&&!p.includes('..')&&!p.includes('\\'),p);
 const f=path.join(dist,p); assert(fs.existsSync(f)&&fs.statSync(f).isFile(),category+': missing '+p);
 if(hash)assert.equal(sha(fs.readFileSync(f)),hash,p);
 if(!required.has(p))required.set(p,new Set());required.get(p).add(category);
}
function cut(s,a,b){let i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i,a);return s.slice(i,j)}
function decl(s,n){let i=s.indexOf(n),j=s.indexOf(';',i+n.length);assert(i>=0&&j>i,n);return s.slice(i,j+1)}
function evaluate(s,n){let name=n.match(/const (\w+)/)[1];return vm.runInNewContext(decl(s,n)+';'+name)}
const cars=['works','a3','gr','i20','bmw','ferrari'];
(async()=>{
for(const filename of [entry,prior]){
 const s=fs.readFileSync(path.join(dist,filename),'utf8'); assert.equal(filename,'rally-'+sha(s).slice(0,16)+'.js');need(filename,'entry');
 const catalogue=evaluate(s,'const catalogue=');assert.equal(catalogue.length,7);
 const stages=[{id:'fir-pass',typ:'fir'},...catalogue];
 for(const st of catalogue)need('assets/stage-tour/'+st.pack,'stage-pack',st.sha);
 const photo=vm.runInNewContext(decl(s,'const artwork=')+decl(s,'const photo=')+';photo');
 for(const st of stages)for(const size of ['scene','index'])need(photo(st,size),'roadbook-dynamic');
 const lakes=evaluate(s,'const bakedLakeIndex=');assert.equal(Object.keys(lakes).length,12);
 for(const [n,size,hash] of Object.values(lakes)){
  const p=vm.runInNewContext(decl(s,"const file='assets/openworld/lake-v1-'")+';file',{hash});
  need(p,'lake-hash-dynamic');assert.equal(sha(require('zlib').gunzipSync(fs.readFileSync(path.join(dist,p)))),hash);assert.equal(fs.statSync(path.join(dist,p)).size,size);assert(n>8);
 }
 const fleet=vm.runInNewContext(decl(s,'const works=')+decl(s,'const fleet=')+decl(s,'const streetFleet=')+';({...fleet,...streetFleet})');
 assert.deepEqual(Object.keys(fleet).sort(),cars.slice().sort());
 for(const row of Object.values(fleet)){need('assets/'+row.file,'car-model',row.sha256);if(row.paint)need('assets/'+row.paint,'livery')}
 for(const row of Object.values(evaluate(s,'const garageIdentity=')))need('assets/'+row.thumb,'garage-thumbnail',row.thumbSha);
 for(const row of Object.values(evaluate(s,'const cockpitVariants=')))need('assets/'+row.file,'cockpit-variant',row.sha256);
 for(const row of Object.values(evaluate(s,'const wreckPacksV3=')))if(row.file)need('assets/'+row.file,'damage-sidecar',row.compressedSHA256);
 // Exercise the production showroom variant selection separately from ks():
 // the new loader locks one exact livery path and its full digest for this request.
 if(filename!==prior){
  const code=cut(s,'const garagePaintV101=','async function garageVerified(');
  for(const level of [0,1,2,3])for(const [id,g] of Object.entries(fleet)){
   const c=vm.createContext({GraphicsSettings:{level:()=>level}});
   const variant=vm.runInContext(decl(s,'const garageIdentity=')+cut(s,'const lowTextureTierV69=','async function ks(')+code+';garagePaintSelectionV101('+JSON.stringify(id)+','+JSON.stringify(g)+');',c);
   if(variant){need('assets/'+variant.file,'garage-verified-livery',variant.sha);assert.equal(fs.statSync(path.join(dist,'assets',variant.file)).size,variant.bytes)}
   else assert.equal(id,'ferrari');
  }
 }
 const traffic=Object.keys(evaluate(s,'const byType='));assert.deepEqual(traffic.sort(),['bmw','ferrari']);
 for(const id of traffic){
  const p='assets/world-traffic/'+id+'.json';need(p,'traffic-dynamic-manifest');
  const m=JSON.parse(fs.readFileSync(path.join(dist,p)));for(const row of [m,m.npc,m.npcFar,m.npcClose].filter(Boolean))need('assets/'+row.file,'traffic-model',row.sha256);
  if(m.paint)need('assets/'+m.paint,'traffic-livery');
 }
 const wp='assets/openworld/world-assets.json';need(wp,'world-manifest');const w=JSON.parse(fs.readFileSync(path.join(dist,wp)));need('assets/openworld/'+w.pack,'world-manifest-dynamic-pack');
 need(evaluate(s,'const RallyPaceDataV92=').asset,'pace-voice');
 for(const bank of Object.values(evaluate(s,'const rallyRecordedProfiles=')))for(const t of bank.tracks)if(t.asset)need('assets/recorded-engine/'+t.asset,'recorded-engine',t.sha256);
 for(const car of cars)for(const name of vm.runInNewContext(decl(s,"const names=[car,'jump'")+';names',{car}))need('assets/scene-sound-v1/'+name+'.wav','scene-audio-dynamic');
 for(const m of s.matchAll(/['"](assets\/[A-Za-z0-9_./-]+\.(?:bin\.gz|raw\.gz|json|webp|png|jpg|jpeg|mp3|wav|ogg|js))['"]/g))need(m[1],'literal-network');
 need(evaluate(s,'const rallyGeometryWorkerFileV85='),'geometry-worker');
 // Actual ks path expression and authentic stage/map/alias tables. The former
 // legacy split cockpit trio is retained even for BUNDLE's network fallback.
 const code=cut(s,'const lowTextureTierV69=','async function kl(')+';globalThis.ks=ks;globalThis.low=lowTextureTierV69;';
 const stageMaps=cut(s,'function maps(stage){','\n// Sun vector');
 const worldMap=cut(s,'/* QWANTANI_SKIES_V63 */ const atlas=','\n const clamp=')+'\nconst RallyWorldLightingV63={maps:'+cut(s,'function maps(m){','\n function calibrate')+'};';
 const table=cut(s,'var bl=["cabin","indices"',';var Rs=')+';';
 let calls=0,scenarios=0,aliasCases=0;
 const pick=['forest.webp','boughs.webp','bark.jpg'];
 for(const world of [false,true])for(const st of world?[stages[1]]:stages)for(const proc of [0,1])for(let level=0;level<6;level++){
   const urls=new Set(),location=new URL('http://localhost/?'+(world?'mode=world':'stage='+st.id)+'&procTrees='+proc);
   const c=vm.createContext({location,URLSearchParams,Response,Uint8Array,atob,GraphicsSettings:{level:()=>level},fetch:async p=>{need(p,'actual-ks');urls.add(String(p).split('?')[0]);calls++;return new Response(new Uint8Array([7]))}});
   vm.runInContext(code+decl(s,'const textureSets=')+worldMap+stageMaps+table+';globalThis.requests=Ri.concat(Object.values(maps('+JSON.stringify({...st,world})+')));',c);
   for(const row of Object.values(c.low))need('assets/'+row.file,'low-texture');
   for(const name of c.requests){
    await c.ks(name.endsWith('.raw')?name+'.gz':name);
   }
   assert.ok(!pick.some(a=>urls.has('assets/'+a)),'logical alias leaked');
   for(const alias of pick){
    urls.clear();await c.ks(alias);assert.equal(urls.size,1);assert(!urls.has('assets/'+alias));
    c.BUNDLE={}; // Missing inlined entry: exact fallback also remaps.
    urls.clear();await c.ks(alias);assert.equal(urls.size,1);assert(!urls.has('assets/'+alias));
    c.BUNDLE={[alias]:btoa('legacy supplied bytes')};urls.clear();await c.ks(alias);assert.equal(urls.size,0);
    delete c.BUNDLE;aliasCases++;
   }
   scenarios++;
 }
 results[filename]={stages:8,cars:6,roadbookFiles:16,lakePacks:12,textureScenarios:scenarios,actualLoaderRequests:calls,aliasCases};
}
const files=[...required].sort(([a],[b])=>a.localeCompare(b)).map(([file,c])=>({file,categories:[...c].sort()}));
console.log(JSON.stringify({entries:results,files},null,2));
})().catch(err=>{console.error(err);process.exit(1)});
