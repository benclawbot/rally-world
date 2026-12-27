/* RALLY_CHASSIS_V90 */
const RallyChassisV90=(()=>{
 // Wheelbase and half track from the retained model anchors. Load distribution
 // is a documented gameplay calibration, not measured homologation of a
 // tuned/fictional car. Existing gearbox, tyre radius, shape and wheel meshes
 // stay untouched. Front load on the works car matches the accepted tune.
 const cfg={
  works:[.54,.38,.65],a3:[.57,.40,.65],gr:[.535,.38,.65],i20:[.53,.37,.65],
  bmw:[.52,.44,.62],ferrari:[.41,.36,.58]
 };
 const sat=v=>Math.max(0,Math.min(1,v));
 const smooth=v=>{v=sat(v);return v*v*(3-2*v)};
 const profiles={};
 function profile(spec=RallyStage.sedan){
  const id=spec.id,old=profiles[id];if(old)return old;
  const [front,cg,bias]=cfg[id]||cfg.works,wb=(spec.half||1.275)*2,track=spec.track||.785;
  return profiles[id]=Object.freeze({id,wb,track,front,cg,bias,af:wb*(1-front),ar:wb*front,iz:1.98*(spec.inertia||1)*(wb/2.55)**2});
 }
 // WRC stage geometry has an authored longitudinal zone and one metre
 // surface ribbon. Project the four actual model hub footprints first.
 // The small continuous shoulder transition only acts where a tyre crosses
 // the drawn road edge, instead of treating the whole body as off-road.
 function stagePatch(c,d,lat,stageMat){
  const stage=c.stage,type=stage?.typ||"fir";
  const a=ie(c,d),m=RallyStage.surface(stage,d);
  const road=smooth((a[5]+.40-Math.abs(lat))/.65);
  const shoulder={fin:.65,por:.64,sar:.65,swe:.44,ger:.65,alp:.54,wal:.55,fir:.65}[type]||.65;
  const paved=type==="ger"||type==="alp"||type==="fir"?1:type==="por"?sat((m.grip-.73)/.22):0;
  return [m.grip*road+shoulder*(1-road),paved*road,road];
 }
 const maxHalfWidth=new WeakMap();
 function worldPatch(c,x,z){
  const w=c.world,j=w.junctionAt(x,z,.75),center=c._wheelCenterPoseV90===c.pose?c.sample:null;
  const separation=Math.hypot(x-c.pose.x,z-c.pose.y);
  let widest=maxHalfWidth.get(w);
  if(widest===undefined){widest=0;for(const edge of w.edges)widest=Math.max(widest,edge.width*.5);maxHalfWidth.set(w,widest);}
  // Triangle inequality: no edge can intersect this patch if even the
  // closest centreline is farther than the widest ribbon plus our offset.
  // Limit reuse to actual model-sized footprints relative to center sample.
  const far=!!center&&separation<2.1&&(center.road?.distance??65)>widest+.75+separation;
  const r=far?null:w.nearestRoad(x,z,65);
  if(!j&&(!r||r.distance>=r.width*.5+.75)){
   // Exact V85 off-road material blend: there is no apron/road weight.
   // Only the canonical biome weights and optional water matter; skip the
   // redundant biomeAt/nearest-road work and reuse a proven shoreline side.
   const shore=center?.shoreDistance,water=Number.isFinite(shore)&&Math.abs(shore)>separation+.10&&separation<2.1?shore<0:w.lakeAt(x,z).water;
   if(water)return [w.surfaceInfo.water.grip,0,0];
   const q=w.biomeMix(x,z),g=w.surfaceInfo;
   const snow=q.snow>1e-9?q.snow:0,grass=q.alpine+q.meadow>1e-9?q.alpine+q.meadow:0,
    dirt=q.forest>1e-9?q.forest:0,sand=q.desert>1e-9?q.desert:0,gravel=q.canyon>1e-9?q.canyon:0;
   const sum=snow+grass+dirt+sand+gravel||1;
   return [(snow*g.snow.grip+grass*g.grass.grip+dirt*g.dirt.grip+sand*g.sand.grip+gravel*g.gravel.grip)/sum,0,0];
  }
  // In full-weight road interior outside an apron, surfaceBlend is exactly
  // roadTransition. At edges/junctions call canonical surfaceBlend with the
  // same resolved nearest road and apron.
  const b=r&&r.distance<=r.width*.5-.75&&!j?w.roadTransition(r.edge,r.distanceAlong):w.surfaceBlend(x,z,r,j||null);
  return [b.grip,(b.weights?.tarmac||0)+(b.weights?.wet||0),b.roadWeight??0];
 }
 function localPavement(c,stageMat){
  if(c.world)return c.sample?.surfaceWeights?.tarmac??(stageMat?.typ==="ger"||stageMat?.typ==="fir"?1:0);
  const type=c.stage?.typ;
  if(c.stage?.world){const kind=stageMat?.typ;return kind==="ger"||kind==="fir"?1:kind==="swe"||kind==="fin"||kind==="sar"||kind==="por"?0:sat(((stageMat?.grip??1)-.75)/.18)}
  return !type||type==="fir"||type==="ger"||type==="alp"?1:type==="por"?sat(((stageMat?.grip??.73)-.73)/.22):0;
 }
 function sample(car,road,stageMat){
  const c=car.c,p=profile(),mat=stageMat||RallyStage.surface(c.stage,car.d),base=mat.grip??1;
  let cache=car._wheelMaterialV90;
  if(!cache||cache.profile!==p||cache.course!==c||car.t<cache.lastT){
   cache=car._wheelMaterialV90={profile:p,course:c,raw:new Float64Array(4),grip:new Float64Array(4),paved:new Float64Array(4),roadWeight:new Float64Array(4),x:new Float64Array(4),z:new Float64Array(4),valid:false,lastT:-Infinity,refreshes:0};
  }
  cache.lastT=car.t;
  // Synthetic solver fixtures have a uniform material and no WorldGeography.
  // Keep the historical chassis tests useful without querying false geometry.
  const uniform=c.stage?.world&&!c.world;
  const heading=road[3]+car.yaw,cs=Math.cos(heading),sn=Math.sin(heading),
   ox=road[0]+Math.cos(road[3])*car.lat,oz=road[1]-Math.sin(road[3])*car.lat;
  const movement=Math.hypot(ox-(cache.ox??Infinity),oz-(cache.oz??Infinity));
  const rotation=Math.abs(Math.atan2(Math.sin(heading-(cache.heading??heading)),Math.cos(heading-(cache.heading??heading))));
  const changed=uniform&&base!==cache.base;
  // Sample at close intervals around mixed surfaces. A fully homogeneous
  // road interior has a conservative footprint/shoulder buffer; off-road
  // climate is a continuous kilometre-scale field except at shoreline and
  // road transitions. In these certified interiors only, refresh at 55cm.
  // Current center sample is from the exact per-tick world pose. Never use
  // this shortcut for detached diagnostics, a mixed footprint or an apron.
  const center=c.sample,validCenter=c.world&&center&&c._wheelCenterPoseV90===c.pose&&Math.hypot(c.pose.x-ox,c.pose.y-oz)<.02;
  let coarse=false;
  if(validCenter&&cache.valid){
   const rr=center.road,buffer=Math.hypot(p.wb*.5,p.track)+.75+.65;
   const edgeMargin=rr?rr.width*.5-rr.distance:-Infinity;
   const homogeneous=cache.raw.every(g=>Math.abs(g-center.grip)<1e-7)&&cache.roadWeight.every(v=>v>.999999);
   coarse=!center.junction&&center.roadWeight>.999999&&homogeneous&&edgeMargin>buffer;
   if(!coarse&&center.roadWeight<1e-8&&cache.roadWeight.every(v=>v<1e-8)){
    const awayFromRoad=!rr||-edgeMargin>buffer+2;
    coarse=awayFromRoad&&!center.water&&center.shoreDistance>buffer+2;
   }
  }
  // Weather is applied every physics tick independent of geometry queries.
  if(!cache.valid||movement>(coarse?.55:.16)||rotation>(coarse?.060:.025)||changed){
   cache.valid=true;cache.ox=ox;cache.oz=oz;cache.heading=heading;cache.base=base;cache.refreshes++;
   const sinY=Math.sin(car.yaw),cosY=Math.cos(car.yaw);
   for(let i=0;i<4;i++){
    const along=(i<2?p.wb*.5:-p.wb*.5),side=(i%2?p.track:-p.track);
    const x=ox+sn*along+cs*side,z=oz+cs*along-sn*side;
    cache.x[i]=x;cache.z[i]=z;
    let raw;
    if(uniform)raw=[base,localPavement(c,mat),1];
    else if(c.world)raw=worldPatch(c,x,z);
    else{
     // One local tangent correction resolves the footprint to the original
     // packed road's curved coordinate system rather than a straight guess.
     let d=car.d+along*cosY-side*sinY;
     const a=ie(c,d);d+=Math.sin(a[3])*(x-a[0])+Math.cos(a[3])*(z-a[1]);
     const b=ie(c,d),lat=(x-b[0])*Math.cos(b[3])-(z-b[1])*Math.sin(b[3]);
     raw=stagePatch(c,d,lat,mat);
    }
    cache.raw[i]=raw[0];cache.paved[i]=raw[1];cache.roadWeight[i]=raw[2];
   }
  }
  const weather=c.world&&c.sample?.grip>0?base/c.sample.grip:1;
  let sum=0,pave=0;
  for(let i=0;i<4;i++){const value=Math.max(.02,cache.raw[i]*weather);cache.grip[i]=value;sum+=value;pave+=cache.paved[i]}
  cache.average=sum*.25;cache.pavement=pave*.25;
  const f=cache.grip[0]+cache.grip[1],r=cache.grip[2]+cache.grip[3];
  cache.frontRatio=2*f/sum;cache.rearRatio=2*r/sum;
  cache.frontSplit=(cache.grip[0]-cache.grip[1])/f;cache.rearSplit=(cache.grip[2]-cache.grip[3])/r;
  return cache;
 }
 return {profile,sample,localPavement};
})();

