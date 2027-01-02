const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const visual=fs.readFileSync('RallyVisualV124.cjs','utf8'),atmosphere=fs.readFileSync('RallyAtmosphereV144.cjs','utf8'),html=fs.readFileSync('index-optin.html','utf8');
assert.equal((html.match(/id="visual124-atmosphere"/g)||[]).length,1);assert(html.includes('Physical atmosphere (experimental)'));assert(html.includes('Restart game · Medium+'));
let storage={};
function launch(search=''){
 const checkbox={checked:false,addEventListener(ev,fn){assert.equal(ev,'change');this.handler=fn}};
 const sandbox={URLSearchParams, location:{search},localStorage:{getItem(k){return storage[k]??null},setItem(k,v){storage[k]=v}},document:{getElementById(id){return id==='visual124-atmosphere'?checkbox:null}}};
 vm.createContext(sandbox);vm.runInContext(visual+'\n'+atmosphere+'\nglobalThis.visual=RallyVisualV124;globalThis.atmosphere=RallyAtmosphereV144;',sandbox);
 sandbox.visual.install();return {checkbox,...sandbox};
}
let a=launch();assert(!a.visual.opts.atmosphere&&!a.atmosphere.enabled&&!a.checkbox.checked);const glsl='precision highp float;';assert.equal(a.atmosphere.shade('Clouds',glsl),glsl);
a.checkbox.checked=true;a.checkbox.handler();assert(a.visual.opts.atmosphere);assert(a.atmosphere.enabled===false,'restart latch unchanged');assert(JSON.parse(storage['rally.visual124']).atmosphere);
a=launch();assert(a.atmosphere.enabled&&a.checkbox.checked);
a=launch('?atmosphere144=0');assert(!a.atmosphere.enabled&&a.checkbox.checked);
a=launch();a.checkbox.checked=false;a.checkbox.handler();assert(!JSON.parse(storage['rally.visual124']).atmosphere);a=launch('?atmosphere144=1');assert(a.atmosphere.enabled&&!a.checkbox.checked);assert(!JSON.parse(storage['rally.visual124']).atmosphere,'query must not persist');
a=launch();assert(!a.atmosphere.enabled);
console.log('Actual settings module/HTML label: 15 persistence, explicit URL override, restart latch and no-source disabled assertions passed.');
