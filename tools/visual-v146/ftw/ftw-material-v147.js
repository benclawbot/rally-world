  ${fullWrc&&stageId==='finland-ss02'? `
   // RW_FTW_DECLARED_FIELDS_V147: actual field-boundary raster was baked into
   // existing terrain vertex colors, no added sampler/texture/geometry.
   // Source crop category is measured 2021 registration; row angle/spacing
   // are inferred from source parcel shape and illustrative crop type.
   float parcelBlend147=smoothstep(1.25,2.18,C.r)*smoothstep(9.,17.,abs(uv.x))*(1.-smoothstep(.34,.62,steep));
   if(parcelBlend147>.001){
    float encoded147=floor(max(0.,(C.r-2.2)/.075)+.5);
    int crop147=int(clamp(floor(encoded147/8.),0.,3.));
    float axis147=mod(encoded147,8.)*.3926990817;
    vec2 dir147=vec2(-sin(axis147),cos(axis147));
    float spacing147=crop147==0?.25:crop147==1?.74:crop147==2?1.9:.43;
    float rowCoord147=dot(P.xy,dir147)/spacing147;
    float rowPixel147=max(fwidth(rowCoord147),.0001);
    float row147=1.-smoothstep(.16,.39,abs(fract(rowCoord147+.5)-.5));
    row147=mix(row147,.46,smoothstep(.32,1.15,rowPixel147));
    float organic147=rw135Noise(P.xy/14.7+vec2(8.,-2.));
    float fine147=.78+.34*detailLum;
    vec3 ground147=mix(vec3(.26,.21,.13),vec3(.46,.37,.24),soilLum)*(.88+.22*coarse);
    vec3 cropA147=crop147==0?vec3(.47,.43,.16):crop147==1?vec3(.22,.37,.095):crop147==2?vec3(.25,.40,.12):vec3(.26,.40,.09);
    vec3 cropB147=crop147==0?vec3(.62,.54,.23):crop147==1?vec3(.32,.48,.15):crop147==2?vec3(.39,.49,.18):vec3(.37,.47,.13);
    vec3 leaves147=mix(cropA147,cropB147,.42+.36*organic147)*fine147;
    float canopy147=crop147==2?.91:crop147==0?.81:crop147==1?.49:.70;
    float rowStrength147=crop147==2?.028:crop147==1?.36:.13;
    vec3 field147=mix(ground147,leaves147,clamp(canopy147+(row147-.46)*rowStrength147,0.,1.));
    c=mix(c,field147,parcelBlend147*.86);
    phMaterialRoughness=mix(phMaterialRoughness,.93,parcelBlend147*.66);
   }
  ` : "" }
