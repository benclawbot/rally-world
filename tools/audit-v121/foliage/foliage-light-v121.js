// RW_FOLIAGE_LIGHT_V121: leaf transmission, canopy/soil indirect light and
// material response in linear irradiance. Existing weather sky and sun are
// authoritative; never brighten a night scene or alter depth/cutout/casters.
const RallyFoliageLightV121=(()=>{
 function shade(name,E,world,typ){
  if(!['Forest floor','Asphalt','Foliage','Forest edge'].includes(name)||!E.includes('sceneryDiffuse')||E.includes('RW_FOLIAGE_LIGHT_V121'))return E;
  const night=!world&&typ==='alp';
  // Night maps stay exactly unmodified (except old world-only clamp, which
  // has no WRC application). Dynamic world night uses its actual daylight.
  if(night)return E;
  const day=world?'clamp(worldSky.x,0.,1.)':'1.';
  const gain=world?'1.':'0.70';
  const leaf=name==='Foliage'||name==='Forest edge';
  if(leaf){
   const sig='vec3 leafFlux(vec3 n,vec3 ray,float visible,float blade)';
   const i=E.indexOf(sig);
   if(i>=0){let a=E.indexOf('{',i),j=a+1,d=1;for(;d&&j<E.length;j++)d+=(E[j]==='{')-(E[j]==='}');
    // A broad two-sided lobe plus forward scatter through real needles/leaves.
    // No light on alpha-cut holes and no unbounded gain on snow or at night.
    const f=`vec3 leafFlux(vec3 n,vec3 ray,float visible,float blade){
      float incidence=dot(n,sunlight);
      float through=max(-incidence,0.);
      float toward=max(dot(ray,sunlight),0.);
      float forward=.32+.68*toward*toward;
      float edge=1.-abs(incidence);
      vec3 scatter=keyLight*vec3(.88,1.00,.65)*visible*(.065+.18*blade)*(.26+.50*through+.24*edge)*forward;
      vec3 diffuse=ambientLight*vec3(.94,1.02,.91)*blade*(.08+.13*(1.-abs(n.z)));
      return (scatter+diffuse)*${day}*${gain};
    }`;
    E=E.slice(0,i)+f+E.slice(j);
   }
   const hook='c=sceneryDiffuse(c,flux);';
   if(!E.includes(hook))return E;
   // Reduce over-wrapped direct lighting that made every leaf face the sun.
   E=E.replace('?.76:.30','?.46:.30').replace('tuft==1?.83:.52','tuft==1?.83:.43');
   const canopy=name==='Forest edge'?'tuft!=1':E.includes('bool procLeaf(int v)')?'(tag==3||tag==48||procLeaf(tag))':'(tag==3||tag==48)';
   const wood=name==='Foliage'?(E.includes('bool procWood(int v)')?'(procWood(tag)||tag==4||tag==44||tag==45)':'(tag==4||tag==44||tag==45)'):'false';
   const N=name==='Forest edge'?'n':'normal',sun=name==='Forest edge'?'shadow':'direct';
   E=E.replace(hook,`// RW_FOLIAGE_LIGHT_V121: illumination only; texture chroma and AO intact.
    if(${canopy}){
      float rwDay=${day}*${gain},rwShade=1.-${sun};
      float rwSky=.52+.48*abs(${N}.z);
      // Clear, sky-visible crowns receive cool hemispherical light, even
      // when the leaf's direct solar term is occluded. Small warm/neutral
      // bounce uses the actual key; contrast/contact remain in caster depth.
      vec3 rwBounce=ambientLight*(.13+.27*rwShade)*rwSky+
        keyLight*vec3(.070,.087,.106)*rwShade*(.43+.57*rwSky);
      flux+=rwDay*rwBounce;
      c=mix(c,vec3(dot(c,vec3(.24,.64,.12)))*vec3(.91,1.01,.95),rwDay*.10);
      // Chromatically neutral soft shoulder, not grey or per-channel clip.
      // Preserve bright leaf tips without suppressing real directional shape.
      float rwExcess=max(0.,dot(flux,vec3(.24,.64,.12))-1.42);
      flux*=mix(1.,(1.+.12*rwExcess)/(1.+.48*rwExcess),rwDay);
    }else if(${wood}){
      float rwShade=1.-${sun};
      flux+=${day}*${gain}*(ambientLight*.24+keyLight*vec3(.038,.048,.060)*rwShade)*(.52+.48*abs(${N}.z));
    }
    ${hook}`);
   return E;
  }
  // Add bounced illumination to actual shadowed ground/road receivers only;
  // never lighten ambient occlusion twice or remove caster/contact shadows.
  const detached=world&&E.includes('float rwOpenShade')?'*(.70+.75*rwOpenShade)':'';
  const shadeAdd=(n,vis)=>`(${day}*${gain}*(1.-${vis})*(.30+.70*max(0.,${n}.z))*(ambientLight*.36+keyLight*vec3(.073,.094,.117)${detached}))`;
  if(name==='Forest floor'){
   const hook='c=sceneryDiffuse(c,flux);';
   if(E.includes(hook))E=E.replace(hook,`/* RW_FOLIAGE_LIGHT_V121 */if(direct<.999&&(tag==2||(tag>=50&&tag<=58)))flux+=${shadeAdd('normal','direct')};${hook}`);
  }else{
   const old='incident(P,micro,shadow,.16)',worldReceiver='rwCarGroundIncident(P,micro,shadow,.16,rwCarVis)',expr=E.includes(worldReceiver)?worldReceiver:old;
   const hook='c=sceneryDiffuse(c,'+expr+');';
   if(E.includes(hook))E=E.replace(hook,`/* RW_FOLIAGE_LIGHT_V121 */c=sceneryDiffuse(c,${expr}+${shadeAdd('micro','shadow')});`);
  }
  return E;
 }
 return Object.freeze({shade});
})();
