/* RW GPU texture pilot — independent, no new texture units. */
const RallyGPUTextureV143=(()=>{
'use strict';
const road=new Set(['asphalt','roadScan','groundMap','soil','rockMap','shingleMap']);
const existing=new Set(['trees','bark','flock','fibre','grit','livery']);
const cut=Object.freeze({trees:.31,forestMap:.32,vergeMap:.162,procFlora:.31});
function setting(name){try{const q=typeof location!=='undefined'?new URLSearchParams(location.search):null;if(q?.has(name))return q.get(name)==='1';return globalThis.localStorage?.getItem('firPass.'+name+'PilotV143')==='1';}catch{return false;}}
const inspect={anisotropy:[],mips:[],fallbacks:[]};
function anisotropy(gl,ext,name,software,mobile){
 if(!ext||software||!road.has(name)&&!existing.has(name))return 1;
 const wanted=name==='livery'?8:road.has(name)?(mobile?4:8):4;
 const supported=Number(gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT));
 if(!Number.isFinite(supported)||supported<1)return 1;
 const value=Math.min(supported,wanted);
 gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,value);
 inspect.anisotropy.push({name,value});return value;
}
function alphaHist(src){
 const histogram=new Uint32Array(256);for(let i=3;i<src.length;i+=4)histogram[src[i]]++;return histogram;
}
function coverage(hist,cutoff,scale=1){
 const t=Math.max(1,Math.ceil((Math.ceil(cutoff*255)-.5)/scale));
 let hits=0,total=0;for(let i=0;i<256;i++){total+=hist[i];if(i>=t)hits+=hist[i];}return total?hits/total:0;
}
function coverageScale(hist,target,cutoff){
 // Bounded, deterministic nearest attainable count; prefer unity on ties.
 let best=1,error=Math.abs(coverage(hist,cutoff,1)-target);
 for(let i=1;i<256;i++){
  const f=Math.max(.75,Math.min(1.8,(Math.ceil(cutoff*255)-.5)/i+1e-5));
  const now=Math.abs(coverage(hist,cutoff,f)-target);
  if(now<error-1e-9||Math.abs(now-error)<=1e-9&&Math.abs(f-1)<Math.abs(best-1)){best=f;error=now;}
 }
 return best;
}
function downsample(src,w,h){
 const nw=Math.max(1,w>>1),nh=Math.max(1,h>>1),out=new Uint8Array(nw*nh*4);
 // Fast exactly 2×2 path for even levels; avoid per-texel JS resampling math.
 if(w===nw*2&&h===nh*2){
  for(let y=0;y<nh;y++)for(let x=0;x<nw;x++){
   const a0=(2*y*w+2*x)*4,a1=a0+4,a2=a0+4*w,a3=a2+4,i=(y*nw+x)*4;
   const A=src[a0+3],B=src[a1+3],C=src[a2+3],D=src[a3+3],sum=A+B+C+D;
   for(let k=0;k<3;k++)out[i+k]=Math.round(sum?(src[a0+k]*A+src[a1+k]*B+src[a2+k]*C+src[a3+k]*D)/sum:(src[a0+k]+src[a1+k]+src[a2+k]+src[a3+k])/4);
   out[i+3]=Math.round(sum*.25);
  } return {out,w:nw,h:nh};
 }
 // Area-weighted box; odd dimensions are covered without discarding edges.
 // Alpha-weighted RGB avoids black transparent texels bleeding into needles.
 for(let y=0;y<nh;y++){const y0=y*h/nh,y1=(y+1)*h/nh;for(let x=0;x<nw;x++){
  const x0=x*w/nw,x1=(x+1)*w/nw;
  let r=0,g=0,b=0,a=0,area=0,R=0,G=0,B=0;
  for(let sy=Math.floor(y0);sy<Math.ceil(y1);sy++){const yweight=Math.min(y1,sy+1)-Math.max(y0,sy);for(let sx=Math.floor(x0);sx<Math.ceil(x1);sx++){
   const weight=yweight*(Math.min(x1,sx+1)-Math.max(x0,sx)),i=(sy*w+sx)*4,alpha=src[i+3]*weight;
   r+=src[i]*alpha;g+=src[i+1]*alpha;b+=src[i+2]*alpha;a+=alpha;area+=weight;R+=src[i]*weight;G+=src[i+1]*weight;B+=src[i+2]*weight;
  }}
  const i=(y*nw+x)*4;out[i]=Math.round(a?r/a:R/area);out[i+1]=Math.round(a?g/a:G/area);out[i+2]=Math.round(a?b/a:B/area);out[i+3]=Math.round(a/area);
 }}
 return {out,w:nw,h:nh};
}
function mipChain(source,w,h,cutoff,emit){
 const target=coverage(alphaHist(source),cutoff);let level=0,rows=[];
 while(w>1||h>1){
  const next=downsample(source,w,h);source=next.out;w=next.w;h=next.h;level++;
  const hist=alphaHist(source);
  // Suppress global correction once atlas cells approach 1–4 pixels.
  const weight=Math.max(0,Math.min(1,(Math.min(w,h)-8)/24));
  const scale=1+(coverageScale(hist,target,cutoff)-1)*weight;
  const corrected=new Uint8Array(source);
  for(let i=3;i<corrected.length;i+=4)corrected[i]=Math.min(255,Math.round(corrected[i]*scale));
  emit(level,w,h,corrected);
  rows.push({level,w,h,target,baseline:coverage(hist,cutoff),actual:coverage(alphaHist(corrected),cutoff),scale});
 }return rows;
}
function uploadMips(gl,name,image){
 const cutoff=cut[name];
 if(!setting('coverageMips')||name==='procFlora'||!cutoff||!image||!Number.isInteger(image.width)||!Number.isInteger(image.height)||image.width*image.height>9437184||typeof OffscreenCanvas==='undefined'){
  gl.generateMipmap(gl.TEXTURE_2D);return false;
 }
 let canvas=null;
 try{
  // Never touch base level: original full-resolution asset is already uploaded.
  canvas=new OffscreenCanvas(image.width,image.height);
  const c=canvas.getContext('2d',{willReadFrequently:true});if(!c)throw Error('2D unavailable');
  c.drawImage(image,0,0);const data=c.getImageData(0,0,image.width,image.height).data;
  const w=image.width,h=image.height;canvas.width=1;canvas.height=1;
  const rows=mipChain(data,w,h,cutoff,(level,width,height,pixels)=>gl.texImage2D(gl.TEXTURE_2D,level,gl.RGBA,width,height,0,gl.RGBA,gl.UNSIGNED_BYTE,pixels));
  inspect.mips.push({name,w,h,rows});return true;
 }catch(e){inspect.fallbacks.push({name,reason:String(e?.message||e)});gl.generateMipmap(gl.TEXTURE_2D);return false;}
 finally{if(canvas){canvas.width=1;canvas.height=1;}}
}
if(typeof location!=='undefined'&&new URLSearchParams(location.search).get('qa')==='1')globalThis.rallyGPUTexturePilotV143=inspect;
return {setting,anisotropy,uploadMips,mipChain,alphaHist,coverage,inspect};
})();
