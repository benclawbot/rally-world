(async()=>{
'use strict';
// Offline exact seed-61 terrainHeight samples and explicit clearance fields.
const fs=require('fs'),vm=require('vm'),crypto=require('crypto');
const [srcPath,out]=process.argv.slice(2),s=fs.readFileSync(srcPath,'utf8'),ctx={console,Math,TextDecoder,URLSearchParams,atob:b=>Buffer.from(b,'base64').toString('binary'),URL,Uint8Array,Int16Array,Uint32Array,DataView,Blob,Response,DecompressionStream,AbortController,setTimeout,clearTimeout,crypto:crypto.webcrypto,fetch:async url=>new Response(fs.readFileSync(require('node:path').join(require('node:path').dirname(srcPath),String(url)))),location:{href:'https://rally.example.test/?mode=world',search:"?mode=world"},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
vm.createContext(ctx);vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.init=whiteRidgePreloadV141;globalThis.getWorld=()=>RallyWorld.get();})();',ctx);await ctx.init();if(!ctx.WorldGeography.reliefPackV141())throw Error('prior White Ridge pack not loaded');ctx.W=ctx.getWorld();
const W=ctx.W,ox=5888,oz=2560,step=16,nx=297,nz=237,N=nx*nz,arr=new Float32Array(N*6);
const smooth=(a,b,x)=>{let t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
for(let j=0;j<nz;j++){
 for(let i=0;i<nx;i++){
  const x=ox+i*step,z=oz+j*step,k=j*nx+i,l=W.lakeAt(x,z),m=W.biomeMix(x,z);
  const road=W.nearestRoad(x,z,460),rd=road?road.distance-road.width*.5:460;
  const sett=Math.min(...W.settlements.map(s=>Math.hypot(s.x-x,s.z-z)-(s.radius||270)));
  const edge=Math.min(i*step,(nx-1-i)*step,j*step,(nz-1-j)*step,x-W.bounds.minX,W.bounds.maxX-x,z-W.bounds.minZ,W.bounds.maxZ-z);
  const guard=smooth(128,380,rd)*smooth(Math.max(150,(l.bankWidth||0)+128),Math.max(360,(l.bankWidth||0)+340),l.signedDistance)*smooth(140,330,sett)*smooth(128,560,edge)*smooth(.15,.65,m.desert+m.canyon);
  arr[k]=W.terrainHeight(x,z);arr[N+k]=guard;arr[N*2+k]=rd;arr[N*3+k]=l.signedDistance;arr[N*4+k]=sett;arr[N*5+k]=m.desert+m.canyon;
  if(!Number.isFinite(arr[k])||!Number.isFinite(guard))throw Error('invalid terrain');
 }
 if(j%40===0)console.log('sample rows',j,'/',nz);
}
fs.writeFileSync(out+'.f32',Buffer.from(arr.buffer));
const meta={ox,oz,step,nx,nz,N,seed:61,baseSHA256:crypto.createHash('sha256').update(s).digest('hex'),format:'float32 little endian; height,guard,road-edge-clearance,shore-clearance,settlement-clearance,desert+canyon'};
fs.writeFileSync(out+'.json',JSON.stringify(meta,null,2));console.log('wrote',N,'actual terrain samples');

})().catch(e=>{console.error(e);process.exitCode=1})
