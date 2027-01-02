 // RW_FTW_DECLARED_FIELDS_V147: exact source parcel raster drives ONLY the
 // colour channel of existing off-road terrain vertices after all geometry,
 // vegetation, agricultural and physics structures have been emitted.
 let ftwStatsV147=null;
 const ftwSourceV147=data.ftwFieldsV147;
 if(stage.id==='finland-ss02'&&ftwSourceV147?.version===1&&ftwSourceV147.stage===stage.id&&ftwSourceV147.license==='CC-BY-4.0'&&ftwSourceV147.sourceYear===2021&&
    Array.isArray(ftwSourceV147.origin)&&ftwSourceV147.origin[0]===data.origin?.[0]&&ftwSourceV147.origin[1]===data.origin?.[1]&&
    ftwSourceV147.step===4&&ftwSourceV147.width===392&&ftwSourceV147.height===392&&Number.isFinite(ftwSourceV147.minX)&&Number.isFinite(ftwSourceV147.minY)&&
    Math.abs(ftwSourceV147.minX)<100000&&Math.abs(ftwSourceV147.minY)<100000&&typeof ftwSourceV147.mask==='string'&&ftwSourceV147.mask.length<215000){
  const encoded=typeof atob==='function'?atob(ftwSourceV147.mask):Buffer.from(ftwSourceV147.mask,'base64').toString('binary');
  if(encoded.length===392*392){
   const mask=new Uint8Array(encoded.length);let valid=true;
   for(let j=0;j<mask.length;j++){const v=encoded.charCodeAt(j);if(v>32){valid=false;break;}mask[j]=v;}
   if(valid){
    const changed=[0,0,0,0];let minGap=999,vertices=0,excludedTreeWater=0,excludedRoad=0;
    for(const range of ranges){
     if(range[2])continue; // no road or physical shoulder mesh range altered
     const start=range[1]*12,end=start+range[3]*12;
     if(range[6]<ftwSourceV147.minX||range[4]>ftwSourceV147.minX+1568||range[7]<ftwSourceV147.minY||range[5]>ftwSourceV147.minY+1568)continue;
     for(let i=start;i<end;i+=12){
      if(earth[i+11]!==2||earth[i+9]<1.99||earth[i+10]<1.99)continue;
      const x=earth[i],y=earth[i+1],X=Math.floor((x-ftwSourceV147.minX)/4),Y=Math.floor((y-ftwSourceV147.minY)/4);
      if(X<0||Y<0||X>=392||Y>=392)continue;
      const code=mask[Y*392+X];if(!code)continue;
      // Keep measured forest/water conflicts untouched; source is 2021 and
      // geometry is intact. No foliage erased or reclassified.
      if(earth[i+8]>.68||earth[i+8]<-.12){excludedTreeWater++;continue;}
      // Exact route protection over every real neighbouring branch. The
      // spatial index stores every fourth road row; inspect adjacent
      // 1m intervals, as original roadside protection already does.
      const bins=terrain.sp.bins,C=32,bx=Math.floor(x/C),by=Math.floor(y/C),seen=new Set();let gap=Infinity;
      for(let u=-2;u<=2;u++)for(let v=-2;v<=2;v++)for(const k of bins.get((bx+u)*65536+by+v)||[])for(let j=Math.max(0,k-4);j<Math.min(rows.length-1,k+4);j++){
       if(seen.has(j))continue;seen.add(j);const a=rows[j],b=rows[j+1],dx=b[0]-a[0],dy=b[1]-a[1],ll=dx*dx+dy*dy,t=clamp(((x-a[0])*dx+(y-a[1])*dy)/Math.max(ll,1e-9),0,1);
       gap=Math.min(gap,Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-lerp(a[5],b[5],t));
      }
      if(gap<10||Math.abs(earth[i+6])<12){excludedRoad++;continue;}
      // C.r previously encodes canopy/cover, range [-1,1] on Finland; use
      // distinguishable crop codes only on the exact source field raster.
      // Existing C.g wetness/C.b rock, all UV/normal/position unchanged.
      earth[i+8]=2.2+(code-1)*.075;changed[Math.floor((code-1)/8)]++;vertices++;minGap=Math.min(minGap,gap);
     }
    }
    ftwStatsV147={sourceYear:2021,licensor:'Finnish Food Authority / Fields of The World',changedVertices:vertices,cropCategoryVertices:changed,excludedTreeWater,excludedRoad,minimumRoadGap:Number.isFinite(minGap)?minGap:null,sourceRasterCells:ftwSourceV147.activeRasterCells,sourceParcelCount:ftwSourceV147.actualActiveParcelCount,onlyColorChannel:true};
   }
  }
 }
