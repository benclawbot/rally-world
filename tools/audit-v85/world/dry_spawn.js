 // V85: choose the exact dry point, not the nearest road. For open water only,
 // project along the nearest shoreline normal. Recheck at concave coves.
 function drySpawn(x,z){
  const base=spawn(x,z),water=lakeAt(base.x,base.z);if(!water.water||base.road&&base.road.distance<=base.road.width*.5)return base;
  for(const d of [4,8,16,28,55])for(const theta of [0,-.4,.4,-.85,.85]){
   const c=Math.cos(theta),s=Math.sin(theta),dx=water.normalX*c-water.normalZ*s,dz=water.normalZ*c+water.normalX*s;
   const X=clamp(water.shoreX+dx*d,B.minX,B.maxX),Z=clamp(water.shoreZ+dz*d,B.minZ,B.maxZ),shore=lakeAt(X,Z);
   if(!shore.water&&shore.signedDistance>=2)return {...spawn(X,Z),adjustment:'nearest dry shore'};
  }
  const rr=base.road;return rr?{...spawn(rr.x,rr.z),adjustment:'nearest dry road'}:base;
 }
