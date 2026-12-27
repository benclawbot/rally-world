'use strict';
const fs=require('fs'),vm=require('vm'),path=require('path');
const src=fs.readFileSync(process.argv[2],'utf8'),out=process.argv[3],programs=[],scenes={};
const c={console,TextDecoder,URLSearchParams,URL,performance,location:{search:'?mode=world&extremeV81=1'},document:{createElement:()=>({getContext:()=>({})})},matchMedia:()=>({matches:false}),navigator:{},addEventListener(){},setTimeout,clearTimeout};
vm.createContext(c);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.api={rallyAirWeather,RallyExtremeSharedV81};})();',c);
let last,us={};
const gl=new Proxy({VERTEX_SHADER:35633,FRAGMENT_SHADER:35632,COMPILE_STATUS:35713,LINK_STATUS:35714,
 createShader:k=>({k}),shaderSource:(s,x)=>s.src=x,getShaderParameter:()=>true,getProgramParameter:()=>true,createProgram:()=>({sh:[]}),attachShader:(p,s)=>p.sh.push(s),
 linkProgram:p=>programs.push({vs:p.sh.find(s=>s.k===35633).src,fs:p.sh.find(s=>s.k===35632).src}),
 createVertexArray:()=>({}),createBuffer:()=>({}),getUniformLocation:(_,n)=>n,uniformMatrix4fv:(n,_,a)=>us[n]=Array.from(a),
 uniform4f:(n,...v)=>us[n]=v,uniform2f:(n,...v)=>us[n]=v,drawArraysInstanced:(a,b,c,n)=>last={n,u:structuredClone(us)}
},{get:(o,k)=>k in o?o[k]:k===k.toUpperCase()?k:()=>{}});
const cam=(eye,target)=>{
 const norm=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((n,x,i)=>n+x*b[i],0);
 const z=norm(eye.map((x,i)=>x-target[i])),x=norm(cross([0,0,1],z)),y=cross(z,x),view=[x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1],near=.05,far=1000,s=1/Math.tan(.52),p=[s*9/16,0,0,0,0,s,0,0,0,0,-(far+near)/(far-near),-1,0,0,-2*far*near/(far-near),0];
 const out=[];for(let i=0;i<4;i++)for(let j=0;j<4;j++)out.push(p[j]*view[4*i]+p[4+j]*view[4*i+1]+p[8+j]*view[4*i+2]+p[12+j]*view[4*i+3]);return out;
};
for(const weather of ['rain','snow','dust'])for(const light of ['off','forward','backward']){
 const f={t:33,world:cam([0,-4,2.7],[0,17,1.35]),eye:[0,-4,2.7],ambient:.5,weather:{elapsed:33,daylight:.12,lamps:light==='off'?0:1,rain:weather==='rain'?1:0,snow:weather==='snow'?1:0,wind:[0,0],extreme:{wind:weather==='dust'?[28.565,5.004]:[0,0],sandstorm:{local:weather==='dust'?1:0,soil:{x:0,y:0,h:0,salt:.9,sx:0,sy:0}}}},chassis:[1,0,0,0,0,light==='backward'?-1:1,0,0,0,0,1,0,0,0,1.3,1]};
 const fx=c.api.rallyAirWeather(gl,{typ:'alp'},false);fx.draw(f,true,640,360);scenes[weather+'-'+light]=last;
}
c.api.RallyExtremeSharedV81.create(gl,{},false,true,0,1);
const dedup=new Map;for(const p of programs)dedup.set(p.vs+p.fs,p);fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'native-input.json'),JSON.stringify({programs:[...dedup.values()],scenes}));
