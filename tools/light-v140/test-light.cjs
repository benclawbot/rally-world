'use strict';
const fs=require('fs'),assert=require('assert/strict'),vm=require('vm'),path=require('path');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud');
const read=f=>fs.readFileSync(f,'utf8'),before=read(path.join(root,'dist/rally-v139-final.js')),after=read(path.join(base,'rally-v140-light/rally-v140-light.js'));
function weather(src){const a=src.indexOf('const RallyStageWeatherV124=(()=>{'),b=src.indexOf('const RallyWorldWeather=(()=>{',a);assert(a>0&&b>a);const c={};vm.runInNewContext(src.slice(a,b)+';globalThis.exposed=RallyStageWeatherV124;',c);return c.exposed;}
const A=weather(before),B=weather(after),m=JSON.parse(read(path.join(root,'dist/assets/full-wrc-v132/manifest.json'))).stages;
const smooth=(a,b,x)=>{let t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);};
const lightFields=new Set(['ambient','key']),value=x=>JSON.stringify(x),stat={weatherChecks:0,unchangedSamples:0,modifiedSamples:0,maxChangeInSampleStep:0,maxRelativeIrradiance:0};
for(const stage of m.concat(['ger','alp','swe','wal','por','fin','fir','sar'])){
 let prev,prevDiff;
 for(let t=0;t<=900;t+=.25){
  const old=A.sample(stage,t),now=B.sample(stage,t);
  for(const k of Object.keys(old))if(!lightFields.has(k))assert.equal(value(old[k]),value(now[k]),k);
  const active=stage?.fullWrc&&stage.typ==='ger',beam=active?smooth(.35,.82,now.daylight)*(1-smooth(.56,.92,now.cover))*(1-smooth(.025,.25,now.rain+now.snow)):0;
  if(!beam){assert.equal(value(old.ambient),value(now.ambient));assert.equal(value(old.key),value(now.key));stat.unchangedSamples++;}
  else{
   stat.modifiedSamples++;
   for(let i=0;i<3;i++){
    assert(now.key[i]>=old.key[i]&&now.ambient[i]<=old.ambient[i]&&now.ambient[i]>=0&&now.key[i]<4);
    const ratio=(now.ambient[i]+now.key[i])/(old.ambient[i]+old.key[i]);assert(ratio>=1&&ratio<1.40);
    stat.maxRelativeIrradiance=Math.max(stat.maxRelativeIrradiance,ratio);
   }
  }
  const dif=now.key.concat(now.ambient).map((x,i)=>x-old.key.concat(old.ambient)[i]);
  if(prevDiff)stat.maxChangeInSampleStep=Math.max(stat.maxChangeInSampleStep,...dif.map((x,i)=>Math.abs(x-prevDiff[i])));
  prev=now;prevDiff=dif;stat.weatherChecks++;
 }
}
assert(stat.maxChangeInSampleStep<.025);
const fixture='const vec3 sunlight=normalize(vec3(-.38,.25,.89));\nconst vec3 air=vec3(.65,.69,.74);\nconst vec3 ambientLight=vec3(.591,.666,.718);\nconst vec3 keyLight=vec3(.471,.447,.401);\nfloat f=1.-exp(-0.000943*dist*factorV111-0.000000*far*far*mix(.75,1.,layerV111));\nfloat airAmount=.49*f*(1.-.30*smoothstep(220.,1500.,dist));';
for(const stage of m){
 const s0=A.shade('Forest floor',fixture,stage),s1=B.shade('Forest floor',fixture,stage);
 if(stage.typ==='ger'){assert(s1.includes('dryAirV140'));assert(!s0.includes('dryAirV140'));assert.equal((s1.match(/\bexp\(/g)||[]).length,(s0.match(/\bexp\(/g)||[]).length);assert.equal((s1.match(/sampler\w+/g)||[]).length,(s0.match(/sampler\w+/g)||[]).length);}
 else assert.equal(s0,s1);
}
let rays=0,maxDelta=0;for(const slope of [-.7,-.4,-.1,0,.1,.4,.7]){
 let last=0;
 const layer=(a,b,k)=>{
  // analytic integral of exp(-height/H) clamped at terrain-local datum;
  // this is the existing layer shape, independent of the tested new optical law.
  const l=Math.min(a,b),h=Math.max(a,b);
  if(h-l<1e-9)return Math.exp(-Math.max(0,l)*k);
  if(h<=0)return 1;
  if(l<0)return (-l+(1-Math.exp(-h*k))/k)/(h-l);
  return (Math.exp(-l*k)-Math.exp(-h*k))/(k*(h-l));
 };
 for(let dist=0;dist<=10000;dist+=4){
  const L=layer(2.8,2.8+slope*dist,1/56),factor=.63+.37*L,far=Math.max(0,dist-45),dry=1-Math.exp(-.00044*dist*factor-.0000001*far*far*(.75+.25*L)),val=.415*dry;
  assert(val>=last-1e-12&&val<=.415);maxDelta=Math.max(maxDelta,val-last);last=val;rays++;
 }
}
stat.monotoneDryAirChecks=rays;stat.maxDistanceStep=maxDelta;
console.log(JSON.stringify(stat,null,2));
