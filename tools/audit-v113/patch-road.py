from pathlib import Path
import difflib,sys
src=Path(sys.argv[1] if len(sys.argv)>1 else "dist/rally-d11d2b171178bbf5.js");s=src.read_text();base=s

def change(old,new):
 global s
 n=s.count(old);assert n==1,(n,old[:120]);s=s.replace(old,new,1)

# Sweden: condition only existing authored snow berm vertices (outside exact road edge).
anchor='function prepareBackdrop(a){\n if(a["course.json"]?.world)return;conditionBackdrop(a);'
code='''// RW113_BERM_PROFILE: bounded transverse conditioning of authored Swedish plough banks.
// Road surface/control points, near shoulder edge, far berm seam, collisions and
// all other stage geometry stay exact; shared heightAt sees the revised bank.
const rwBermPrepared113=new WeakSet();
function rwBermProfile113(a){
 const raw=a["earth.raw"],course=a["course.json"];
 if(course?.stage?.typ!=="swe"||!raw||rwBermPrepared113.has(raw))return;
 const p=new Float32Array(raw),rows=new Map(),uMax=2.6901;
 const station=(i)=>p[i+7],off=(i)=>Math.round(p[i+6]*1000)/1000;
 const where=(i)=>{const u=off(i),d=station(i),r=course.road[Math.round(d)+50];if(!r||u<0||u>uMax||Math.abs(d-Math.round(d))>.001)return null;
  const cx=Math.cos(r[3]),cy=-Math.sin(r[3]),side=(p[i]-r[0])*cx+(p[i+1]-r[1])*cy;
  if(Math.abs(Math.abs(side)-(r[5]+u))>.42)return null;
  return {key:Math.round(d)+":"+(side<0?-1:1),u,cx,cy,side:side<0?-1:1};};
 for(let i=0;i<p.length;i+=12){if(p[i+11]!==2)continue;const q=where(i);if(!q)continue;let m=rows.get(q.key);if(!m){m=new Map;rows.set(q.key,m);}if(!m.has(q.u))m.set(q.u,{u:q.u,z:p[i+2],delta:0,deriv:0});}
 for(const m of rows.values()){
  const r=Array.from(m.values()).sort((a,b)=>a.u-b.u);if(r.length<7||r[0].u>.005||Math.abs(r.at(-1).u-2.69)>.01)continue;
  for(let j=1;j<r.length-1;j++){
   const l=r[j-1],v=r[j],h=r[j+1],f=(v.u-l.u)/(h.u-l.u),fit=l.z+(h.z-l.z)*f;
   const gate=Math.min(1,v.u/.48,(2.69-v.u)/.48);
   // At most 10 cm correction: smooth only over-exaggerated curvature;
   // retain the ploughed road's real safety boundary and original peak profile.
   v.delta=Math.max(-.10,Math.min(.10,(fit-v.z)*.84))*gate;
  }
  for(let j=0;j<r.length;j++){const l=r[Math.max(0,j-1)],h=r[Math.min(r.length-1,j+1)];r[j].deriv=(h.delta-l.delta)/Math.max(.02,h.u-l.u);}
 }
 for(let i=0;i<p.length;i+=12){if(p[i+11]!==2)continue;const q=where(i),r=q&&rows.get(q.key)?.get(q.u);if(!r||q.u<=.005||q.u>=2.6899)continue;
  p[i+2]+=r.delta;const nx=p[i+3]-q.cx*q.side*r.deriv*p[i+5],ny=p[i+4]-q.cy*q.side*r.deriv*p[i+5],nz=p[i+5],inv=1/Math.hypot(nx,ny,nz);p[i+3]=nx*inv;p[i+4]=ny*inv;p[i+5]=nz*inv;
 }
 rwBermPrepared113.add(raw);
}
function prepareBackdrop(a){
 if(a["course.json"]?.world)return;conditionBackdrop(a);rwBermProfile113(a);'''
change(anchor,code)

# WRC shoulder/litter band. Existing scan detail, no new sampler/fetch.
anchor='  // Facies alter physical roughness and scan relief on off-road tag2 only.'
code='''  // RW113_WRC_VERGE: the plough/tyre line is a broken physical-width mixture,
  // not one straight paint seam. Existing scan samples supply mineral/soil
  // detail. Leave road positions/tags and drainage physics unaffected.
  float rwEdge=max(0.,uv.x),rwRag=.60*(gr.g-.5)+.25*(grain.g-.5)+.12*(detailLum-.5);
  float rwBand=(1.-smoothstep(.06,.73+.55*gr.r,rwEdge+.44*rwRag))*smoothstep(.28,.70,.44*gr.b+.28*grain.g+.28*coarse);
  float rwDetritus=smoothstep(.34,.70,.42*detailLum+.37*gr.g+.21*grain.r);
  ${k==="swe"?`
   // Plough compresses contaminated snow at the toe; dry rounded berm
   // crowns are brighter, with a sparse granular seam of dirty melt snow.
   float toe=(1.-smoothstep(.10,.70,rwEdge+.18*rwRag))*(.40+.46*rwDetritus);
   vec3 slushy=mix(vec3(.47,.53,.57),vec3(.77,.82,.85),.31+.62*detailLum);
   c=mix(c,slushy,toe*.46);
  `:`
   vec3 rwLoose=clods*vec3(${k==="fir"?".74,.70,.65":k==="por"||k==="sar"?"1.13,1.06,.87":k==="alp"?".84,.82,.80":".94,.90,.83"});
   vec3 rwSoil=mix(earth,soilDetail*vec3(.78,.64,.50),${k==="fir"?".24":".45"});
   vec3 rwSweep=mix(rwSoil,rwLoose,${k==="fir"?".20+.25*rwDetritus":".31+.39*rwDetritus"});
   c=mix(c,rwSweep,rwBand*(.44+.28*rwDetritus));
   // Drainage collects in disconnected shallow streaks away from tyre contact.
   // Pigment/material relief only, not an invisible geometric trench.
   float rwDitch=(1.-smoothstep(.16,.66,abs(rwEdge-(1.18+.51*rwRag))))*
      smoothstep(.43,.76,.61*fw+.26*gr.r+.13*coarse)*(1.-.65*steep);
   c=mix(c,rwSoil*.68,rwDitch*.28);
  `}
'''
change(anchor,code+anchor)
# WRC road side: break straight hard material border at last ~15cm. Keep snow road/weather agent's shader unaffected.
anchor=' vec3 micro=normalize(n+vec3(bump*(1.-.938*smoothFilm),0.));'
code=''' ${k!=="swe"?`
 // RW113_ROAD_FRINGE: granular road-edge spill at a varying width measured
 // in metres, not a geometric widening or a fake new wheel rut.
 float rwEdgeM=max(0.,${glFloat(width)}-abs(p.x)),rwWidth=.07+.21*smoothstep(.27,.72,.50*large.g+.30*rough.r+.20*chips.g);
 float rwSpill=(1.-smoothstep(.025,rwWidth+footprintM*.4,rwEdgeM))*smoothstep(.23,.76,.39*chippings.g+.33*rough.r+.28*large.b);
 c=mix(c,chippings*vec3(${k==="fir"?".57,.51,.43":k==="alp"?".86,.84,.80":"1.01,.96,.88"}),rwSpill*.39);
 `:""}
'''
change(anchor,code+anchor)

# World full verge layering uses existing mineral/fine/grass scan values.
old='''  float u=clamp((edge-1.)*max(3.,abs(C.r))/3.6,0.,1.),outer=smoothstep(.05,.83,u+.10*(variation-.5));'''
new='''  // RW113_WORLD_VERGE: irregular mineral shoulder and drainage, width in metres.
  float ed=max(0.,(edge-1.)*max(3.,abs(C.r))),u=clamp(ed/3.6,0.,1.);
  float rag=.39*(variation-.5)+.15*(chips.g-.5)+.12*(fine.g-.5);
  float outer=smoothstep(.03,2.1+.78*variation,ed+rag);'''
change(old,new)
old='''  c=mix(edgeColor,natural,outer);'''
new='''  float swept=(1.-smoothstep(.11,1.28+.52*variation,ed+rag))*smoothstep(.26,.73,.48*chips.g+.33*variation+.19*fine.g);
  vec3 gravel=mix(mineral*vec3(.87,.84,.74),vergeEarth*vec3(.78,.73,.65),.36+.26*chips.g);
  c=mix(mix(edgeColor,natural,outer),gravel,swept*(snowPacked?.18:.48));
  float drainage=(1.-smoothstep(.18,.71,abs(ed-(1.28+.6*rag))))*smoothstep(.41,.76,.57*variation+.43*chips.g);
  c*=1.-drainage*(snowPacked?.035:.16);'''
change(old,new)
# World lean actual active road material. No new texture lookup; align existing grass with terrain rather than fluorescent strip.
old='''   float outer=smoothstep(.0,3.38,abs(across)-scale+.4*(wearMask-.5));
   vec3 shoulderGrass=rwNaturalGround(landCross*q*.19,0)*vec3(.93,1.17,1.41)+vec3(.014,.016,.030);
   float vergeWear=smoothstep(.33,.73,wearMask)*(.44+.34*(1.-outer));
   shoulderGrass=mix(shoulderGrass,vec3(.34,.29,.23)*(.81+.37*chip),vergeWear);
   c=mix(c,mix(mix(shoulderGrass,vec3(.55,.44,.32),C.g),vec3(.81,.87,.91),C.b)*(.79+.42*chip),outer);'''
new='''   // RW113_LEAN_VERGE: patchy loose swept gravel, humus and organic meadow
   // transition. Use existing scan and masks; stable road width/contact.
   float ed=max(0.,abs(across)-scale),rag=.58*(wearMask-.5)+.20*(chip-.5)+.19*(aggregate-.5);
   float outer=smoothstep(.03,2.10+.83*wearMask,ed+rag);
   vec3 shoulderGrass=rwNaturalGround(landCross*(q+P.z*vec2(.49,-.28))*.062,0)*vec3(.93,1.16,1.44)+vec3(.014,.016,.030);
   float vergeWear=smoothstep(.22,.78,.61*wearMask+.25*chip+.14*aggregate)*(.40+.27*(1.-outer));
   vec3 soil=vec3(.32,.27,.21)*(.72+.57*chip+.19*(aggregate-.5));
   shoulderGrass=mix(shoulderGrass,soil,vergeWear);
   vec3 natural=mix(mix(shoulderGrass,vec3(.55,.44,.32)*(.85+.27*chip),C.g),vec3(.81,.87,.91),C.b);
   float sweep=(1.-smoothstep(.08,1.33+.54*wearMask,ed+rag))*smoothstep(.30,.72,.42*chip+.38*wearMask+.20*aggregate);
   vec3 loose=mix(soil,vec3(.51,.44,.35)*(.75+.40*chip),.38+.32*aggregate);
   c=mix(c,natural*(.85+.25*chip),outer);
   c=mix(c,loose,sweep*.48*(1.-snow));
   float drainage=(1.-smoothstep(.17,.72,abs(ed-(1.24+.65*rag))))*smoothstep(.43,.76,.62*wearMask+.38*chip);
   c*=1.-drainage*.16*(1.-snow);'''
change(old,new)
out=Path(sys.argv[2] if len(sys.argv)>2 else '/tmp/rally-road-v113.js');out.write_text(s)
(out.parent/'road.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),fromfile='a/dist/rally.js',tofile='b/dist/rally.js',n=2)))
print('added bytes',len(s)-len(base))
