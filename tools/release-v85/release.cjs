/* Check exactly what index.html launches. Source archive and screenshots are not app assets. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
// A clean GitHub checkout contains hash-verified chunks, not the 15MB atlas.
const atlas='dist/assets/openworld/world-surfaces-cc0-v66.webp', atlasHash='5075c914ab5a44ca458593b3af2ebd356df57225f384cc784c0b785f1fff9ea9';
if(!fs.existsSync(atlas)||sha(fs.readFileSync(atlas))!==atlasHash)require('node:child_process').execFileSync('python3',['tools/world/v66/materials/assemble_asset.py'],{stdio:'inherit'});
assert.equal(sha(fs.readFileSync(atlas)),atlasHash,'Open World material atlas integrity');
const dir='dist',html=fs.readFileSync(path.join(dir,'index.html'),'utf8'),entries=Array.from(html.matchAll(/<script src="(rally-([a-f0-9]{16})\.js)"/g));
assert.equal(entries.length,1);const name=entries[0][1],raw=fs.readFileSync(path.join(dir,name)),h=sha(raw);assert.equal(h.slice(0,16),entries[0][2]);assert.equal(sha(fs.readFileSync(path.join(dir,'rally.js'))),h,'Authoring/runtime differ');
for(const f of [name,'pwa.js','sw.js','manifest.webmanifest'])assert(fs.statSync(path.join(dir,f)).size>32);
const worker=new Set(raw.toString().match(/world-geometry-worker-[0-9a-f]{16}\.js/g));assert(worker.size>=1);for(const f of worker){const b=fs.readFileSync(path.join(dir,f));assert.equal(sha(b).slice(0,16),f.slice(22,38),'Worker identity '+f)}
const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);for(const id of ['road','boot','boot-actions','boot-retry','boot-home','nav-snap','world-map-home','map-pad-help','offline-drive','stage-tour','graphics-panel'])assert.equal(ids.filter(i=>i===id).length,1,id);
function sizes(p){let n=0;for(const f of fs.readdirSync(p)){const x=path.join(p,f),s=fs.statSync(x);n+=s.isDirectory()?sizes(x):s.size}return n}
console.log('PASS release identity, shell, referenced workers and controls:',name,h,'; checked-in dist',(sizes(dir)/1048576).toFixed(2),'MiB (publication pack has its own 256 MiB gate).');

