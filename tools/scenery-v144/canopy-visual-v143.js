/* RW_CANOPY_RENDER_ONLY_V143: read original physical grove, change
 * only vertical scale in one renderer-owned CPU copy. Existing root XY/Z,
 * width, species, tint, physical collider raw and all road data are exact.
 * Shader/draw/texture formats and HLOD use their original paths.
 */
function canopyVisualGroveV143(a,mesh,cards){
 const source=new Float32Array(a['grove.raw']),targets=a.canopyTargetsV143,groups=a['grove.json'];
 if(a['course.json']?.stage?.id!=='finland-ss02'||!(targets instanceof Float32Array)||targets.length!==groups.slice(0,10).reduce((n,x)=>n+x,0)*2)return source;
 const out=new Float32Array(source);let i=0,n=0,minFactor=1,maxFactor=1,changed=0;
 for(let g=0;g<10;g++){
  const top=Math.max(mesh[g]?.[3]||0,cards[g]?.[1]||0);
  for(let k=0;k<groups[g];k++,n++,i+=12){
   const h=targets[n*2],w=targets[n*2+1],scale=source[i+6];
   if(!(h>0&&w>0&&top>0&&scale>0&&Number.isFinite(h+w)))continue;
   const height=Math.max(h,7.2*scale); // never make visual crown shorter than original physical collision cylinder.
   const factor=Math.max(.73,Math.min(1.48,height/(top*scale)));
   const f=1+(factor-1)*Math.max(0,Math.min(1,w));
   if(Math.abs(f-1)<.012)continue;
   out[i+6]=scale*f;changed++;minFactor=Math.min(minFactor,f);maxFactor=Math.max(maxFactor,f);
  }
 }
 if(!changed)return source;
 if(a['course.json'].fullWrcStats)Object.assign(a['course.json'].fullWrcStats,{canopyRenderV143:{changed,minimumScale:minFactor,maximumScale:maxFactor,originalRawBytes:source.byteLength}});
 return out;
}
