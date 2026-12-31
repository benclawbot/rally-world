'use strict';
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),path=require('path'),{performance}=require('perf_hooks'),cp=require('child_process');
const root=__dirname,base=root+'/scene/dist/assets/',source=fs.readFileSync(root+'/scene/dist/base.js','utf8');
const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1'},matchMedia:()=>({matches:false}),innerWidth:1200,innerHeight:675,devicePixelRatio:1,addEventListener(){},document:{createElement:()=>({getContext:()=>({})})}};
vm.createContext(ctx);vm.runInContext('let _r=12345;Math.random=()=>((_r=(Math.imul(_r,1664525)+1013904223)>>>0)/4294967296);',ctx);vm.runInContext(source.slice(0,source.indexOf('var Cn='))+';globalThis.qa={RallyStage};})();',ctx);
const qa=ctx.qa,R=qa.RallyStage;const raw=f=>{const b=zlib.gunzipSync(fs.readFileSync(base+f+'.gz'));return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)},j=f=>JSON.parse(fs.readFileSync(base+f));let metas=[];
for(const s of [{id:'fir-pass',typ:'fir'},...R.all.filter(o=>o.id!=='fir-pass')]){
 let a;if(s.id==='fir-pass')a={'course.json':j('course.json'),'ranges.json':j('ranges.json'),'grove.json':j('grove.json'),'earth.raw':raw('earth.raw'),'grove.raw':raw('grove.raw')};else {const z=zlib.gunzipSync(fs.readFileSync(base+'stage-tour/'+s.pack));a=R.parse(z.buffer.slice(z.byteOffset,z.byteOffset+z.byteLength),s);}
 a['forest.json']=j('forest.json');a['plants.json']=j('plants.json');R.prepareBackdrop(a);const g=new Float32Array(a['earth.raw']);let lx=Infinity,ly=Infinity,ux=-Infinity,uy=-Infinity;for(let i=0;i<g.length;i+=12)if(g[i+11]===2){lx=Math.min(lx,g[i]);ly=Math.min(ly,g[i+1]);ux=Math.max(ux,g[i]);uy=Math.max(uy,g[i+1]);}
 const step=4,x0=Math.floor(lx/step)*step,y0=Math.floor(ly/step)*step,NX=Math.ceil((ux-x0)/step)+1,NZ=Math.ceil((uy-y0)/step)+1;
 const road=a['course.json'].road.map(p=>[p[0],p[1],p[5]]).flat();const p=root+'/bake-input/'+s.typ;fs.writeFileSync(p+'.verts',Buffer.from(g.buffer,g.byteOffset,g.byteLength));fs.writeFileSync(p+'.road',Buffer.from(Float32Array.from(road).buffer));const call=cp.spawnSync(root+'/rasterize',[p,String(x0),String(y0),String(NX),String(NZ),String(step)],{encoding:'utf8'});if(call.status!==0)throw Error(call.stderr+' '+call.stdout);console.log(s.id, NX,NZ,call.stdout.trim());metas.push({id:s.id,typ:s.typ,origin:[x0,y0],NX,NZ,step,stagePack:s.pack||'earth.raw.gz',sourceVertices:g.length/12});fs.unlinkSync(p+'.verts');fs.unlinkSync(p+'.road');
}
fs.writeFileSync(root+'/bake-input/manifest.json',JSON.stringify(metas));
