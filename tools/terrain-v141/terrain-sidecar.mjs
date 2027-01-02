/* Prototype ONLY: atomic, SHA-verified terrain sidecar; no game integration.
   One preloaded immutable main payload, same arrays cloned into worker init.
   Fail closed to original consistent physical/far terrain on any failure. */
const LIMIT=500000,MAGIC='RWHF141\0',NX=505,NZ=287;
const utf8=new TextDecoder('utf-8',{fatal:true});
export const MAX_TERRAIN_BYTES=LIMIT;
const fail=m=>{throw Error(m)};
const validInt=(v,l,h)=>Number.isSafeInteger(v)&&v>=l&&v<=h;
function hex(a){return Array.from(new Uint8Array(a),x=>x.toString(16).padStart(2,'0')).join('')}
export async function parseTerrainPack(bytes,manifest,subtle=globalThis.crypto?.subtle){
 if(!(bytes instanceof Uint8Array)||!subtle||!validInt(bytes.length,17,LIMIT)||bytes.length!==manifest.bytes)fail('length/crypto');
 const dig=hex(await subtle.digest('SHA-256',bytes));
 if(typeof manifest.sha256!=='string'||dig!==manifest.sha256)fail('digest');
 const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(utf8.decode(bytes.subarray(0,8))!==MAGIC)fail('magic');
 const jsonLen=view.getUint32(8,true),payloadLen=view.getUint32(12,true);
 if(!validInt(jsonLen,2,16000)||jsonLen+payloadLen+16!==bytes.length)fail('header length');
 const meta=JSON.parse(utf8.decode(bytes.subarray(16,16+jsonLen))),payload=bytes.subarray(16+jsonLen);
 if(meta.version!==1||meta.seed!==61||meta.baseSHA256!==manifest.baseSHA256||!Array.isArray(meta.regions)||!validInt(meta.regions.length,1,4))fail('metadata');
 let offset=0,totalNodes=0;const regions=[],farSeen=new Set();
 for(const r of meta.regions){
  const {id,ox,oz,step,nx,nz,deltaOffset,deltaBytes,farOffset,farCount}=r;
  if(typeof id!=='string'||!/^[a-z0-9-]{1,40}$/.test(id)||regions.some(x=>x.id===id))fail('region id');
  if(!validInt(ox,-16128,16000)||!validInt(oz,-9152,9000)||![16,32].includes(step)||ox%64!==0||oz%64!==0||!validInt(nx,2,513)||!validInt(nz,2,513))fail('bounds');
  const ex=ox+(nx-1)*step,ez=oz+(nz-1)*step,N=nx*nz;
  if(ex>16128||ez>9152||N>125000||(totalNodes+=N)>500000)fail('world bounds');
  if(regions.some(o=>Math.max(ox,o.ox)<Math.min(ex,o.ex)&&Math.max(oz,o.oz)<Math.min(ez,o.ez)))fail('overlapping regions');
  if(deltaOffset!==offset||!validInt(deltaBytes,1,payload.length-offset)||farOffset!==deltaOffset+deltaBytes||!validInt(farCount,0,16000)||farOffset+farCount*6>payload.length)fail('payload limits');
  const g=new Int16Array(N),encoded=new DataView(payload.buffer,payload.byteOffset+deltaOffset,deltaBytes);
  let cursor=0,i=0;
  for(;i<deltaBytes;){
   const code=encoded.getUint8(i++),run=(code&127)+1;
   if(cursor+run>N)fail('RLE overflow');
   if(code&128){cursor+=run;continue}
   if(i+run*2>deltaBytes)fail('RLE underflow');
   for(let j=0;j<run;j++){const v=encoded.getInt16(i,true);i+=2;if(Math.abs(v)>1600)fail('relief bound');g[cursor++]=v;}
  }
  if(cursor!==N||i!==deltaBytes)fail('RLE length');
  for(let x=0;x<nx;x++)if(g[x]||g[(nz-1)*nx+x])fail('boundary nonzero');
  for(let z=0;z<nz;z++)if(g[z*nx]||g[z*nx+nx-1])fail('boundary nonzero');
  const far=new Uint32Array(farCount*2),fv=new DataView(payload.buffer,payload.byteOffset+farOffset,farCount*6);
  for(let j=0;j<farCount;j++){
   const k=fv.getUint32(j*6,true),h=fv.getUint16(j*6+4,true);
   if(!validInt(k,0,NX*NZ-1)||farSeen.has(k))fail('far index');farSeen.add(k);
   const x=-16128+(k%NX)*64,y=-9152+Math.floor(k/NX)*64,u=(x-ox)/step,v=(y-oz)/step;
   if(!validInt(u,0,nx-1)||!validInt(v,0,nz-1)||g[v*nx+u]===0)fail('far patch outside changed region');
   far[j*2]=k;far[j*2+1]=h;
  }
  offset=farOffset+farCount*6;regions.push(Object.freeze({id,ox,oz,ex,ez,step,nx,nz,grid:g,far}));
 }
 if(offset!==payload.length)fail('extra payload');
 return Object.freeze({baseSHA256:meta.baseSHA256,regions:Object.freeze(regions),sha256:dig});
}
export async function loadTerrainPack(manifest,fetcher=globalThis.fetch,subtle=globalThis.crypto?.subtle,timeoutMs=3000){
 const controller=new AbortController();
 let timer;
 try{
  if(!manifest||!validInt(manifest.bytes,17,LIMIT))return null;
  const validated=(async()=>{
   const r=await fetcher(manifest.path,{signal:controller.signal,cache:'force-cache'});
   if(!r?.ok)fail('http');
   const declared=r.headers?.get('Content-Length');
   if(declared!==null&&declared!==undefined&&Number(declared)>LIMIT)fail('declared too large');
   // Browser normally exposes decompressed stream; hard cap after each chunk
   // stops malicious/incorrect server responses before full allocation.
   if(r.body?.getReader){
    const reader=r.body.getReader(),chunks=[];let size=0;
    try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>manifest.bytes||size>LIMIT)fail('stream exceeds cap');chunks.push(value);}
     const bytes=new Uint8Array(size);let at=0;for(const chunk of chunks){bytes.set(chunk,at);at+=chunk.length;}
     return parseTerrainPack(bytes,manifest,subtle);
    }finally{try{await reader.cancel()}catch{}}
   }
   return parseTerrainPack(new Uint8Array(await r.arrayBuffer()),manifest,subtle);
  })();
  return await Promise.race([validated,new Promise((_,reject)=>{timer=setTimeout(()=>{controller.abort();reject(Error('terrain load timeout'))},timeoutMs)})]);
 }catch{controller.abort();return null}
 finally{clearTimeout(timer)}
}
export function terrainRelief(pack,x,z){
 if(!pack)return 0;
 for(const r of pack.regions){if(x<r.ox||z<r.oz||x>=r.ex||z>=r.ez)continue;
  const u=(x-r.ox)/r.step,v=(z-r.oz)/r.step,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*r.nx+i,g=r.grid;
  return ((g[k]+(g[k+1]-g[k])*a)*(1-b)+(g[k+r.nx]+(g[k+r.nx+1]-g[k+r.nx])*a)*b)/16;
 }
 return 0;
}
export function applyFarTerrain(pack,original){
 if(!pack)return original;
 const out=new Uint8Array(original);
 for(const r of pack.regions)for(let i=0;i<r.far.length;i+=2){const k=r.far[i]*3,q=r.far[i+1];out[k]=q&255;out[k+1]=q>>>8;}
 return out;
}
// Production-facing transport prototype: explicitly compressed asset, both
// compressed and decoded SHA/length, bounded streaming decompression.
async function readBounded(stream,expected){
 if(!stream?.getReader)fail('stream unavailable');
 const reader=stream.getReader(),chunks=[];let bytes=0;
 try{while(true){const r=await reader.read();if(r.done)break;bytes+=r.value.length;if(bytes>expected||bytes>LIMIT)fail('bounded stream overflow');chunks.push(r.value)}
  if(bytes!==expected)fail('bounded stream size mismatch');
  const out=new Uint8Array(bytes);let at=0;for(const chunk of chunks){out.set(chunk,at);at+=chunk.length;}return out;
 }finally{try{await reader.cancel()}catch{}}
}
export async function loadTerrainGzip(manifest,fetcher=globalThis.fetch,subtle=globalThis.crypto?.subtle,seen=()=>{},timeoutMs=3500){
 const controller=new AbortController();let timer;
 try{
  if(!manifest||!subtle||!validInt(manifest.bytes,1,LIMIT)||!validInt(manifest.rawBytes,17,LIMIT)||typeof DecompressionStream==='undefined')return null;
  const validated=(async()=>{
   const res=await fetcher(manifest.path,{signal:controller.signal,cache:'force-cache'});
   if(!res?.ok)fail('http');
   const compressed=await readBounded(res.body,manifest.bytes);
   if(hex(await subtle.digest('SHA-256',compressed))!==manifest.sha256)fail('compressed digest');
   const raw=await readBounded(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip')),manifest.rawBytes);
   return parseTerrainPack(raw,{bytes:manifest.rawBytes,sha256:manifest.rawSHA256,baseSHA256:manifest.baseSHA256},subtle);
  })();
  const pack=await Promise.race([validated,new Promise((_,rej)=>{timer=setTimeout(()=>{controller.abort();rej(Error('timeout'))},timeoutMs)})]);
  try{seen(manifest.path)}catch{}
  return pack;
 }catch{controller.abort();return null}
 finally{clearTimeout(timer)}
}
