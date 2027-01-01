'use strict';
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),path=require('path'),{performance}=require('perf_hooks');
function open(file){let src=fs.readFileSync(file,'utf8');if(file.includes('candidate'))src=src.replace('rwErosionV114.apply(a);','{const t0=performance.now();rwErosionV114.apply(a);globalThis.erosionMs=performance.now()-t0;}');const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1'},matchMedia:()=>({matches:false}),innerWidth:1200,innerHeight:675,devicePixelRatio:1,addEventListener(){},document:{createElement:()=>({getContext:()=>({})})}};vm.createContext(ctx);vm.runInContext('let _r=12345;Math.random=()=>((_r=(Math.imul(_r,1664525)+1013904223)>>>0)/4294967296);',ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.qa={RallyStage,ie};})();',ctx);return ctx;}
const base='dist/assets/',A=open(process.argv[2]),B=open(process.argv[3]);const raw=f=>{const b=zlib.gunzipSync(fs.readFileSync(base+f+'.gz'));return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)},j=f=>JSON.parse(fs.readFileSync(base+f));
function assets(ctx,id){const q=ctx.qa,s=q.RallyStage.find(id);let a;if(id==='fir-pass')a={'course.json':j('course.json'),'ranges.json':j('ranges.json'),'grove.json':j('grove.json'),'earth.raw':raw('earth.raw'),'grove.raw':raw('grove.raw')};else{const x=zlib.gunzipSync(fs.readFileSync(base+'stage-tour/'+s.pack));a=q.RallyStage.parse(x.buffer.slice(x.byteOffset,x.byteOffset+x.byteLength),s);}a['forest.json']=j('forest.json');a['plants.json']=j('plants.json');const t=performance.now();q.RallyStage.prepareBackdrop(a);return [a,performance.now()-t];}


let summary=[];
for(const id of ['fir-pass','ouninpohja','fafe','monte-lerno','turini-entrevaux','vargasen','panzerplatte','sweet-lamb']){
 const [a,t0]=assets(A,id),[b,t1]=assets(B,id),p=new Float32Array(a['earth.raw']),q=new Float32Array(b['earth.raw']),c=a['course.json'],d=b['course.json'];let err=0,road=0,bad=0;for(let i=0;i<p.length;i++)if(p[i]!==q[i])bad++;
 if(JSON.stringify(c.road)!==JSON.stringify(d.road)||JSON.stringify(c.solid)!==JSON.stringify(d.solid)||bad)throw Error(id+' original mesh changed '+bad);
 for(let s=0;s<c.length;s+=4){const [x,y,z,h,b,w]=A.qa.ie(c,s);for(const o of [-w-15,-w-8,-w-2,-w,0,w,w+2,w+8,w+15]){const xx=x+Math.cos(h)*o,yy=y-Math.sin(h)*o,u=c.heightAt(xx,yy),v=d.heightAt(xx,yy);if(u!==v)throw Error(id+' sample changed');road++;}}
 let extras=0,invalid=0,wrong=0;for(let i=p.length;i<q.length;i+=48){for(let j=i;j<i+48;j++)if(!Number.isFinite(q[j]))invalid++;const dx=q[i+12]-q[i],dy=q[i+13]-q[i+1],ex=q[i+24]-q[i],ey=q[i+25]-q[i+1];if(dx*ey-dy*ex < -1e-9)wrong++;extras++;}
 if(invalid||wrong)throw Error(id+' invalid or inverted '+invalid+' '+wrong);
 let seamEdges=0,seamGap=0,seamError=0;
 if(id!=='fir-pass'){
 const seen=new Map(),source=new Map(),X=(x,y)=>x+','+y,K=(a,b)=>a<b?a+'|'+b:b+'|'+a;
 const edge=(v,i,j,map)=>{const a=X(v[i],v[i+1]),b=X(v[j],v[j+1]);if(a===b)return;const lo=a<b?i:j,hi=a<b?j:i,k=K(a,b),last=map.get(k);if(last)last.n++;else map.set(k,{n:1,a:v[lo+2],b:v[hi+2],x:v[lo],y:v[lo+1],X:v[hi],Y:v[hi+1]});};
 for(let i=0;i<p.length;i+=48)if(p[i+11]===2&&p[i+6]>=8&&p[i+18]>=8&&p[i+30]>=8&&p[i+42]>=8&&Math.abs(p[i+12]-p[i]-4)<.001&&Math.abs(p[i+25]-p[i+1]-4)<.001){for(let k=0;k<4;k++)edge(p,i+k*12,i+((k+1)%4)*12,source);}
 for(let i=p.length;i<q.length;i+=48)for(let k=0;k<4;k++)edge(q,i+k*12,i+((k+1)%4)*12,seen);
 // All matched exterior source edges must agree in endpoint height. Unmatched
 // inner grid cutouts are deliberately filled by the original road ribbon.
 for(const [k,v] of source)if(v.n===1&&seen.has(k)){const e=seen.get(k);seamEdges++;seamError=Math.max(seamError,Math.abs(e.a-v.a),Math.abs(e.b-v.b));}
 if(seamError>.0002||seamEdges<100)throw Error(id+' apron seam mismatch '+seamError+' edges '+seamEdges);
 }
 const data={id,originalVertices:p.length/12,apron:d.apronV131,preservedOriginalFloats:p.length,roadSamples:road,extraQuads:extras,invalid,wrong,seamEdges,seamError,prepareBeforeMs:t0,prepareAfterMs:t1};console.log(JSON.stringify(data));summary.push(data);
}
fs.writeFileSync('../terrain-v131/guard.json',JSON.stringify(summary,null,2));
