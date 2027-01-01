const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const s=fs.readFileSync('dist/rally.js','utf8'),a=s.indexOf('const RallyShadowCascadeV124=(()=>{'),b=s.indexOf('function Hs(r,e){',a),c={};vm.createContext(c);vm.runInContext(s.slice(a,b)+'\nglobalThis.csm=RallyShadowCascadeV124;',c);
const ext=[72,72,156],farExt=[216,216,408],dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
function basis(ang,alt){const d=[Math.cos(ang)*Math.cos(alt),Math.sin(ang)*Math.cos(alt),Math.sin(alt)],r=Math.hypot(d[0],d[1]);return [[d[1]/r,-d[0]/r,0],[d[2]*d[0]/r,d[2]*d[1]/r,-r],d.map(v=>-v)];}
function vp(b,cen,ext,res){const m=new Float32Array(16);m[15]=1;for(let i=0;i<3;i++){for(let j=0;j<3;j++)m[4*j+i]=b[i][j]/ext[i];m[12+i]=-Math.round(dot(b[i],cen)*res/(2*ext[i]))*2/res;}return m;}
function mul(m,p){return [0,1,2].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i]);}
let max=0;
for(let i=0;i<1000;i++){const origin=[8000*Math.sin(i),8000*Math.cos(i),300+100*Math.sin(i*.7)],next=origin.map((v,j)=>v+[43,-17,4][j]),bn=basis(i*.01,.3+i*.0003),bf=basis(i*.01-.02,.3+i*.0003-.01),n=vp(bn,next,ext,2048),f=vp(bf,origin,farExt,1024),m=c.csm.mapping(new Float32Array(16),n,f,bn,bf,ext,farExt);
for(let j=0;j<6;j++){const p=origin.map((v,k)=>v+200*Math.sin(j+k+i)),x=mul(m,mul(n,p)),y=mul(f,p);max=Math.max(max,...x.map((v,k)=>Math.abs(v-y[k])));}}
assert(max<2e-5);console.log('6000 independently computed far projection comparisons, max clip error',max);
