'use strict';
// Export existing map for offline material-mask erosion.
// Never changes height, road or lake geometry.
const fs=require('fs'),vm=require('vm'),crypto=require('crypto');
const [infile,dest]=process.argv.slice(2),src=fs.readFileSync(infile,'utf8');
const m=/worldFaciesOriginV65=(\[[^\]]+\]),worldFaciesNXV65=(\d+),worldFaciesNZV65=(\d+),worldFaciesStepV65=64,worldFaciesEncodedV65="([A-Za-z0-9+/=]+)"/.exec(src);
if(!m)throw Error('Missing V65 facies grid');
const origin=JSON.parse(m[1]),NX=+m[2],NZ=+m[3],mask=Buffer.from(m[4],'base64');
const ctx={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
vm.createContext(ctx); vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();})();',ctx);
const world=ctx.W;
const h=new Float32Array(NX*NZ);
for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){let y=world.terrainHeight(origin[0]+64*i,origin[1]+64*j);if(!Number.isFinite(y))throw Error('Invalid real world height');h[j*NX+i]=y;}
fs.writeFileSync(dest+'.f32',Buffer.from(h.buffer));fs.writeFileSync(dest+'.facies',mask);
fs.writeFileSync(dest+'.json',JSON.stringify({origin,NX,NZ,spacing:64,sourceSha:crypto.createHash('sha256').update(src).digest('hex'),heightSha:crypto.createHash('sha256').update(Buffer.from(h.buffer)).digest('hex'),faciesSha:crypto.createHash('sha256').update(mask).digest('hex')},null,2));
console.log('Exported '+h.length+' original world samples; existing runtime unchanged');
