// Exact production geography, weather, course construction and gate functions.
// No renderer or fake native screenshot; actual end-to-end native QA separate.
const fs=require('fs'),vm=require('vm'),A=require('assert').strict;
const base=fs.readFileSync(process.argv[2]||'render/candidate-polish.js','utf8'),final=fs.readFileSync(process.argv[3]||'rally.js','utf8');
const cut=(s,a,b)=>{let i=s.indexOf(a),j=s.indexOf(b,i);A(i>=0&&j>i,[a,b]);return s.slice(i,j)};
function build(s,search){
 let stored='45',reads=0,writes=[];
 const ctx=vm.createContext({console,URLSearchParams,location:{search},sessionStorage:{getItem(){reads++;return stored},setItem(k,v){writes.push([k,v]);stored=v}},RallyStage:{find:()=>({})},Greenvale:{active:false}});
 const code=[
 cut(s,'(function(root,factory){const api=factory();','\nvar RallyWorldAssets'),
 cut(s,'/* RALLY_EXTREME_TORNADO_V81','/* Rally World deterministic, continuous forecast.'),
 cut(s,'const RallyWorldLightingV63=','// Greenvale Sprint.'),
 cut(s,s.includes('/* V81_STORM_PREVIEW_ENTRY')?'/* V81_STORM_PREVIEW_ENTRY':'const RallyWorld=(()=>{','// Travel-time Dijkstra'),
 'globalThis.entry={world:RallyWorld,weather:RallyWorldWeather,storm:RallyWorldExtreme,preview:typeof RallyStormPreviewV81!=="undefined"?RallyStormPreviewV81:null};'
 ].join('\n');
 vm.runInContext(code,ctx);
 const {world,weather,storm,preview}=ctx.entry;
 const enabled=world.enabled(),c=enabled?world.createCourse():null;
 let result={enabled,preview:preview?.name||null};
 if(c){
  const elapsed=c.weatherElapsed??weather.read();
  const pos={x:c.pose.x,z:c.pose.y,world:c.world};
  const w=weather.sample(elapsed,pos);
  const sample=c.world.sample(pos.x,pos.z);
  const surface=sample.surface;
  result={...result,position:[c.pose.x,c.pose.y,c.pose.heading],elapsed,active:w.extreme.active,storm:[w.extreme.tornado.strength,w.extreme.sandstorm.strength],distance:[Math.hypot(c.pose.x-w.extreme.tornado.x,c.pose.y-w.extreme.tornado.z),c.pose.x*w.extreme.sandstorm.nx+c.pose.y*w.extreme.sandstorm.nz-w.extreme.sandstorm.front],surface,initialRead:w.elapsed,weatherName:w.label,storedBeforeAdvance:stored};
  weather.advance({c},5.1);result.after=c.weatherElapsed;result.writeCount=writes.length;result.storedAfterAdvance=stored;
 }
 return JSON.parse(JSON.stringify(result));
}
const scenarios=[
 ['normal','?mode=world'],
 ['explicit-clear','?mode=world&extremeV81=1'],
 ['no-enable','?mode=world&storm=tornado'],
 ['invalid','?mode=world&extremeV81=1&storm=rubbish'],
 ['wrong-flag','?mode=world&extremeV81=0&storm=tornado'],
 ['stage','?stage=panzerplatte&extremeV81=1&storm=tornado'],
 ['menu','?extremeV81=1&storm=haboob'],
 ['tornado','?mode=world&extremeV81=1&storm=tornado&view=roof'],
 ['haboob','?mode=world&extremeV81=1&storm=haboob&view=roof'],
 ['conflicting-event','?mode=world&extremeV81=1&storm=tornado&event=not-a-storm']
];
const results={};for(const [name,q] of scenarios){
 const r=build(final,q);results[name]=r;
 if(name==='tornado'||name==='haboob'){
  A(r.enabled&&r.preview&&r.active);A.equal(r.writeCount,0);A.equal(r.storedAfterAdvance,'45');A(Math.abs(r.after-r.elapsed-5.1)<1e-7);
  A.equal(r.elapsed,name==='tornado'?750:1290);A(r.storm[name==='tornado'?0:1]>.95);
  A(Math.abs(r.distance[name==='tornado'?0:1]-(name==='tornado'?2400:396))<5);
 }else A.deepEqual(r,build(base,q),name);
}
console.log(JSON.stringify({result:'PASS',realGeography:true,scenarioCases:scenarios.length,baselineEqual:8,results},null,2));
