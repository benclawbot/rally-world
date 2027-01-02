'use strict';const vm=require('vm'),fs=require('fs'),assert=require('node:assert/strict');
const src=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8'),cut=src.indexOf(';function Es(r,e,t)');assert(cut>0);
const nodes=new Map(),node=id=>{if(!nodes.has(id))nodes.set(id,{value:id==='regional-trial-mode'?'solo':id==='regional-trial-difficulty'?'sport':'white-ridge-frost',hidden:false});return nodes.get(id)};
const ctx=vm.createContext({console,Math,TextDecoder,URL,URLSearchParams,performance,atob,location:{search:''},matchMedia:()=>({matches:false}),document:{getElementById:node},T:{c:{}},Greenvale:{active:false}});
vm.runInContext(src.slice(0,cut)+';globalThis.qa=RegionalTrialsUI;})();',ctx);
const w=ctx.WorldGeography.create(61),api=ctx.RallyRegionalTrials,qa=ctx.qa;qa.setup(w);

const results=[];for(const width of [320,480,800,1280,1920]){const height=width*9/16,arcs=[],stack=[],scale={x:1,y:1},paint=new Proxy({}, {get:(o,k)=>k==='arc'?((x,y,r)=>arcs.push({x,y,r:r*scale.x})):k==='save'?(()=>stack.push({...scale})):k==='restore'?(()=>{Object.assign(scale,stack.pop())}):k==='scale'?((x,y)=>{scale.x*=x;scale.y*=y}):(()=>{}),set(){return true}});const canvas={width:1280,height:720,getContext:()=>paint,getBoundingClientRect:()=>({left:11,top:21,width,height})};const view={u:0,v:0,size:1};node('regional-trial-select').value='white-ridge-frost';qa.render(canvas,view);let pins=qa.pins(),radii=arcs.map(a=>a.r*width/1280);assert.equal(pins.length,11);assert.equal(radii.length,11);assert(radii.every(r=>r>=10.99&&r<=13.01),String(radii));let min=Infinity;
 for(let i=0;i<pins.length;i++)for(let j=i+1;j<pins.length;j++)min=Math.min(min,Math.hypot((pins[i].x-pins[j].x)*width/1280,(pins[i].y-pins[j].y)*height/720));assert(min>29,'overlapping hit targets');
 for(const a of pins){for(const offset of [0,14,17]){const mouse={clientX:11+a.x*width/1280+offset,clientY:21+a.y*height/720};assert(qa.pick(canvas,mouse));assert.equal(node('regional-trial-select').value,a.id,`wrong pin at ${width}`);}}
 results.push({width,minSeparation:min,smallDiameter:2*Math.min(...radii),largeDiameter:2*Math.max(...radii),allPinsClickable:true});}
// Co-located route cards must remain individually selectable at every zoom.
const routes=api.routes(w),pairs=[['highland-hairpins','forest-endurance'],['lake-shore','lake-endurance'],['redstone-canyon','desert-endurance']],zoomChecks=[];
for(const width of [320,800,1280])for(const size of [.5,.2])for(const [original,extended] of pairs){
 const t=routes.find(r=>r.id===original),u=w.worldToMap(t.start.x,t.start.z),height=width*9/16;
 const view={u:Math.max(0,Math.min(1-size,u.u-size/2)),v:Math.max(0,Math.min(1-size,u.v-size/2)),size};
 const paint=new Proxy({}, {get:(o,k)=>()=>{},set(){return true}}),canvas={width:1280,height:720,getContext:()=>paint,getBoundingClientRect:()=>({left:11,top:21,width,height})};
 qa.render(canvas,view);const p=qa.pins().find(x=>x.id===original),q=qa.pins().find(x=>x.id===extended);assert(p&&q);
 assert.equal(p.anchorX,q.anchorX);assert.equal(p.anchorY,q.anchorY);
 assert(Math.abs(p.anchorX-(u.u-view.u)*canvas.width/size)<1e-8);
 assert(Math.abs(p.anchorY-(u.v-view.v)*canvas.height/size)<1e-8);
 const d=Math.hypot((p.x-q.x)*width/canvas.width,(p.y-q.y)*height/canvas.height);assert(d>=36,original+' shared marker separation '+d);
 for(const k of [p,q]){assert(qa.pick(canvas,{clientX:11+k.x*width/canvas.width,clientY:21+k.y*height/canvas.height}));assert.equal(node('regional-trial-select').value,k.id);}
 zoomChecks.push({width,size,original,extended,separation:d});
}
console.log(JSON.stringify({pass:true,results,zoomChecks},null,2));
