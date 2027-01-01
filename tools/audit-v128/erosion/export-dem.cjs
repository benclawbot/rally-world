"use strict";
const fs=require('fs'),vm=require('vm'),crypto=require('crypto');
const [infile,dest]=process.argv.slice(2),src=fs.readFileSync(infile,'utf8');
const ctx={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.W=RallyWorld.get();})();',ctx);
const world=ctx.W,origin=[-16128,-9152],NX=505,NZ=287,step=64,N=NX*NZ,data=new Float32Array(N*5);
const smooth=(a,b,x)=>{let q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q)};
for(let j=0;j<NZ;j++){
 for(let i=0;i<NX;i++){
 const x=origin[0]+i*step,z=origin[1]+j*step,k=j*NX+i;
 const l=world.lakeAt(x,z),m=world.biomeMix(x,z),h=world.terrainHeight(x,z),r=world.nearestRoad(x,z,420);
 const rd=r?r.distance-r.width*.5:420,sett=Math.min(...world.settlements.map(s=>Math.hypot(s.x-x,s.z-z)-s.radius)),ed=Math.min(x+16000,16000-x,z+9000,9000-z);
 // 64m bilinear samples can propagate across 90.51m diagonals. Zero nodes
 // within 134m of road edges, >=140m of wet banks, 130m settlement buffers.
 const guard=smooth(134,300,rd)*smooth(Math.max(150,l.bankWidth+130),Math.max(330,l.bankWidth+290),l.signedDistance)*smooth(130,250,sett)*smooth(0,180,ed);
 data[k]=h;data[N+k]=guard;data[N*2+k]=m.desert+m.canyon;data[N*3+k]=m.alpine+m.snow;data[N*4+k]=m.forest+m.meadow;
 if(!Number.isFinite(h)||!Number.isFinite(guard))throw Error('invalid world');
 }
 if(j%32===0)console.error('row '+j+'/'+NZ);
}
fs.writeFileSync(dest+'.f32',Buffer.from(data.buffer));fs.writeFileSync(dest+'.json',JSON.stringify({origin,NX,NZ,step,sourceSha:crypto.createHash('sha256').update(src).digest('hex'),gridSha:crypto.createHash('sha256').update(Buffer.from(data.buffer)).digest('hex')},null,2));console.log('wrote actual '+N+' samples');
