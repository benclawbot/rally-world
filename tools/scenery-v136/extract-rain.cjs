const fs=require('fs'),src=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8'),old=fs.readFileSync(process.argv[3]||'dist/rally-03629d7e7d58abd2.js','utf8');
const slice=(s,a,b)=>{let pos=s.indexOf(a),end=s.indexOf(b,pos);if(pos<0||end<0)throw Error(a);return s.slice(pos,end)};
const stage=slice(src,'const RallyStageWeatherV124=','\n})();')+'\n})();';
const helpers=slice(src,'function rallyPrecipV136','function rallyAirWeatherV80');
const lamp=slice(src,'const rallyWxLampShaderV85=','function rallyWxLampV85');
const precip=Function(stage+'\n'+helpers+'\nreturn rallyPrecipV136;')();
let cases=0;for(let typ of ['fir','wal','fin','por','swe','alp','ger','sar']) for(let t of [0,30,70,180,360]){
 let q=precip({t},{typ}),zero=precip({t,weather:{rain:0,snow:0}},{typ});
 if(!(q.rain>=0&&q.rain<=1&&q.snow>=0&&q.snow<=1&&zero.rain===0&&zero.snow===0&&precip({t,weather:{rain:.37,snow:.16}},{typ}).rain===.37))throw Error('precip');cases+=3;
}
console.log(cases+' precipitation tests passed');
const lampCode=Function(lamp+'return rallyWxLampShaderV85;')();
const shaders={};for(const [i,name] of ['function rallyAirWeatherV80','function rallyAirWeather('].entries()){
 const r=src.slice(src.indexOf(name));let vs=r.match(/const vs=`([\s\S]+?)`\.replace\('idToFloat','([^']+)'\)/), fs1=r.match(/const fs=`([\s\S]+?)`;/);
 shaders['air'+i]=[vs[1].replace('${rallyWxLampShaderV85}',lampCode).replace('idToFloat',vs[2]),fs1[1]];
}
const v=`#version 300 es
precision highp float;out vec2 uv;void main(){uv=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));gl_Position=vec4(uv*2.-1.,0.,1.);}`;
const glass=slice(src,'var Bs=`','`;var zs=').slice('var Bs=`'.length),og=slice(old,'var Bs=`','`;var zs=').slice('var Bs=`'.length);
const world=slice(src,'globalThis.RallyWorldOptics=','\n})();')+'\n})();';Function(world)();
for(const [key,g] of [['glass',glass],['worldglass',globalThis.RallyWorldOptics.shade('Windscreen',glass)],['oldglass',og]])for(let hdr of [false,true])shaders[key+(hdr?'HDR':'')]=[v,hdr?g.replace('#version 300 es','#version 300 es\n#define RALLY_HDR 1'):g];
fs.writeFileSync('shaders.json',JSON.stringify(shaders));
