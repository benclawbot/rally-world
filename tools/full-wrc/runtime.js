/* Full-length country rallies: independent selected-stage data, verified and
 * prepared off the UI thread; legacy packs keep their exact original path. */
const RallyFullWRCV132=(()=>{
 const builder=globalThis.RallyFullWRCBuilder;
 async function bytes(path,hash){
  rallyBootV85.seen(path);const r=await fetch(path);if(!r.ok)throw Error('Stage data could not load: '+r.status);
  const b=await r.arrayBuffer();
  if(hash&&globalThis.crypto?.subtle){const d=new Uint8Array(await crypto.subtle.digest('SHA-256',b));const actual=Array.from(d,v=>v.toString(16).padStart(2,'0')).join('');if(actual!==hash)throw Error('Stage asset integrity check failed');}
  return b;
 }
 async function unpack(b){return await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}
 async function fetchStage(stage){
  const payload=JSON.parse(new TextDecoder().decode(await unpack(await bytes(stage.fullPack,stage.fullSha))));
  if(payload.id!==stage.id||Math.abs(payload.lengthKm*1000-stage.length)>1.1)throw Error('Full stage route does not match selection');
  if(stage.houseFile){try{const a=await unpack(await bytes(stage.houseFile,stage.houseSha));payload.house=new Float32Array(a);}catch(error){console.warn('Regional architecture unavailable:',error.message);}}
  let assets;
  if(typeof Worker==='function'&&typeof location!=='undefined'){
   assets=await new Promise((resolve,reject)=>{
    const w=new Worker(new URL('full-wrc-stage-worker-v132.js',location.href)),timer=setTimeout(()=>{w.terminate();reject(Error('Full stage geometry preparation timed out'));},90000);
    function done(){clearTimeout(timer);w.terminate();}
    w.onmessage=e=>{done();if(e.data?.ok)resolve(e.data.a);else reject(Error(e.data?.error||'Full stage geometry failed'));};
    w.onerror=e=>{done();reject(Error(e.message||'Full stage worker failed'));};w.postMessage({stage,data:payload});
   });
  }else assets=builder.build(stage,payload);
  builder.attachHeight(assets['course.json'],payload);
  assets['course.json'].fullWrcStats=assets.fullWrcStats;
  return assets;
 }
 function notes(c){
  if(!c?.fullWrc)return null;if(c.fullWrcNotes)return c.fullWrcNotes;
  const clips={'left one':34,'left two':41,'left three':39,'left four':32,'left five':28,'left six':38,'right one':47,'right two':52,'right three':51,'right four':45,'right five':42,'right six':49,gravel:20,'wet gravel':58,snow:55,tarmac:56,'wet tarmac':59,finish:19};
  const words=['','one','two','three','four','five','six'];
  const out=[];function event(at,text,priority=1){const e={at,lastAt:at,end:at,text,priority,clip:clips[text]};out.push({...e,id:c.stage.id+'-'+out.length,events:[e]});}
  event(0,c.stage.typ==='swe'?'snow':c.stage.grip>.80?(c.stage.rain?'wet tarmac':'tarmac'):(c.stage.rain?'wet gravel':'gravel'));
  for(const b of c.bends)event(b.at,b.dir+' '+words[b.grade],b.grade<3?2:1);
  event(c.length,'finish',3);c.fullWrcNotes=out;return out;
 }
 function sky(src,stage){
  if(!stage?.fullWrc)return src;
  function replaceFn(body,signature,repl){const i=body.indexOf(signature);if(i<0)return body;let a=body.indexOf('{',i),depth=1,j=a+1;for(;depth&&j<body.length;j++){if(body[j]==='{')depth++;if(body[j]==='}')depth--;}return body.slice(0,i)+repl+body.slice(j);}
  const night=stage.typ==='alp',page=night?4:stage.typ==='wal'||stage.rallyId==='germany'?2:stage.rallyId==='corsica'||stage.rallyId==='spain'||stage.typ==='por'?0:1;
  const pure=`vec3 tourLandscape(vec3 r){
   float h=clamp(r.z,0.,1.),az=atan(r.y,r.x)*.159154943;
   float v=clamp(1.-asin(h)*.636619772,.002,.998);
   vec3 raw=textureLod(skyMap,vec2(az+.30,(v+${page.toFixed(1)})/5.),.05).rgb;
   ${night?`vec3 L=(exp2(raw*8.)-1.)*.25*vec3(.00314,.00365,.00468);vec3 C=pow(max(L,vec3(0.)),vec3(1./2.2));`:`vec3 L=raw*raw*6.*${page===2?'1.25':'.62'};float sun=max(0.,dot(r,sunlight));L+=keyLight*(.7*pow(sun,2200.)+.05*pow(sun,96.));vec3 C=pow(max(L,vec3(0.)),vec3(1./2.2));float peak=max(C.r,max(C.g,C.b));C/=max(1.,peak*.86);`}
   // Sky-only source; terrain panorama is never composited over surveyed mesh.
   return mix(air,C,smoothstep(-.035,.09,r.z));
  }`;
  return replaceFn(replaceFn(src,'vec3 tourLandscape(vec3 r)',pure),'vec3 capturedOvercast(vec3 r)','vec3 capturedOvercast(vec3 r){return tourLandscape(r);}');
 }
 return {fetchStage,notes,sky};
})();
