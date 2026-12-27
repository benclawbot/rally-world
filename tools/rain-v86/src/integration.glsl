// V86 exterior only: the shaded livery continues to receive the actual environment,
// including headlamp/night exposure, through the animated cap normals.
 float rwFlowFilm=0.,rwOpticalEdge=0.,rwCapSide=0.;
 if((worldRain>.001||rwRainMeta.y>.001)&&(((paint||glass)&&!lens)||rwRainMeta.w<.5)){
  vec3 localNormal=normalize(transpose(mat3(body))*n);
  float waterCoverage=(paint||glass)&&!lens?max(worldFilm,rwRainMeta.y*mix(.72,1.,smoothstep(-.12,.75,n.z))*(1.-smoothstep(.18,.58,mud))):0.;
  vec3 dx=dFdx(P),dy=dFdy(P),r1=cross(dy,n),r2=cross(n,dx);float det=dot(dx,r1);
  vec3 grad=vec3(0.); float baseMip=reflectionMip;
  if(rwRainMeta.w>.5&&rwRainMeta.y>.001){
   vec4 field=rwLivingWater(rest,localNormal,clamp(waterCoverage*(.92+.31*rwRainMeta.y),0.,1.),glass);
   rwFlowFilm=field.z;rwOpticalEdge=field.w;
   grad=sign(det)*(field.x*r1+field.y*r2)/max(abs(det),1.e-8);
  }else if(rwRainMeta.w<.5){
   vec2 field=rwBodyWater(rest,localNormal,worldSky.w,waterCoverage,clamp(worldWeather.y,0.,1.));rwFlowFilm=field.y;
   grad=sign(det)*(dFdx(field.x)*r1+dFdy(field.x)*r2)/max(abs(det),1.e-8);
  }
  float capSlope=rwRainMeta.w>.5?.86:.34;
  vec3 nDry=n;n=normalize(n-grad*min(1.,capSlope/max(length(grad),1.e-6)));
  rwCapSide=dot(n-nDry,normalize(.60*sunlight+vec3(-.12,.18,.80)));
  R=reflect(-V,n);nV=max(.035,dot(n,V));nL=max(dot(n,sunlight),0.);nH=max(dot(n,H),0.);
  reflectedFootprint=max(length(dFdx(R)),length(dFdy(R)))*probeBlend.y*.30;
  reflectionMip=max(0.,log2(max(1.,reflectedFootprint)));
  if(rwRainMeta.w>.5)reflectionMip=min(reflectionMip,baseMip+1.10);
  sky=smoothstep(-.32,.32,R.z);
 }
