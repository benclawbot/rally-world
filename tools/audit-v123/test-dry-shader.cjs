'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const bundle=fs.readFileSync('dist/rally.js','utf8'),template=fs.readFileSync('tools/stages/materials.js','utf8');
// The actual Windscreen stage decorator in both maintained sources.
function shade(s){const a=s.indexOf(' if(program==="Windscreen"){'),b=s.indexOf(' if(program==="Lens"){',a);assert(a>=0&&b>a);return vm.runInNewContext('(function(src,stage){const program="Windscreen",k=stage?.typ||"fir",night=k==="alp";'+s.slice(a,b)+'return src;})');}
const modern=bundle.split('var Bs=`')[1].split('`;var zs=')[0];assert(modern.includes('RW_PHYSICAL_GLASS_V122'));
for(const s of [bundle,template]){const f=shade(s);for(const typ of ['fin','por','sar','ger','swe','alp']){const dry=f(modern,{typ,rain:false});assert(dry.includes('float amount=0.;'));assert(!/fresh=0\.;|fringe=0\.;|streak=vec2\(0\.\)/.test(dry));const wet=f(modern,{typ,rain:true});assert(wet.includes('float amount=sat(bead.a);'));const world=f(modern,{typ,world:true});assert(world.includes('float amount=sat(bead.a);'));}}
const legacy='float fresh=1.;float fringe=1.;vec2 streak=vec2(1.);float amount=sat(bead.a);';assert(shade(template)(legacy,{typ:'fin'}).includes('fresh=0.;fringe=0.;streak=vec2(0.);float amount=0.;'));console.log('PASS 37 source-generator and production variants: dry, wet, world and historical compatibility.');
