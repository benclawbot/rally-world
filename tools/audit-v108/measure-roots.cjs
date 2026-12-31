// Adapt the native recorder only: count exact production foliage calls, without
// altering their return values or adding instrumentation to the shipped runtime.
'use strict';
const fs=require('fs'),path=require('path'),Module=require('module');
const file=path.resolve(__dirname,'../lamps-v79/trace_world_lamps.cjs');
let src=fs.readFileSync(file,'utf8');
const anchor='const canvas={getContext:()=>gl},renderer=ctx.qa.Hs(canvas,assets);';
if(src.split(anchor).length!==2)throw Error('trace recorder changed');
src=src.replace(anchor,`const counts={plant:0,landscape:0};for(const [name,key] of [['insidePlant','plant'],['insideLandscape','landscape']]){const raw=ctx.qa.RallyStage[name];ctx.qa.RallyStage[name]=function(...a){counts[key]++;return raw.apply(this,a)}};`+anchor);
src=src.replace('for(const w of weatherWorkers)w.terminate();fs.closeSync(fd);','console.log("ROOT_COUNTS",JSON.stringify(counts));for(const w of weatherWorkers)w.terminate();fs.closeSync(fd);');
const mod=new Module(file,module);mod.filename=file;mod.paths=module.paths;mod._compile(src,file);
