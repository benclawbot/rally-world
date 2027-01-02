"""WRC visual-only refinement over V136. No new texture or runtime sampler.
Apply to full game runtime; also emit identical standalone worker builder.
"""
from pathlib import Path
import sys
src=Path(sys.argv[1]); dst=Path(sys.argv[2]); base=Path(sys.argv[3]); out=Path(sys.argv[4])
r=src.read_text(); old=base.read_text(); b=old

def rep(s,a,z):
 assert s.count(a)==1,(a[:120],s.count(a))
 return s.replace(a,z)

# Add sub-grid shape only where the measured landscape supports rugged slopes.
# Keep source elevations authoritative: these bounded offsets do not affect
# physical height, shoulders, or a road contact; never claim terrain is surveyed.
b=rep(b,"""return h+reliefAmp*((hillNoise(wx/350+3,wy/350)-.5)*.96+(r*r-.43)*.63+(hillNoise(x/73,y/73+7)-.5)*.18);""","""let sculpt=reliefAmp*((hillNoise(wx/350+3,wy/350)-.5)*.96+(r*r-.43)*.63+(hillNoise(x/73,y/73+7)-.5)*.18);
  if(mountain||kind==='por'||kind==='wal'){
   // Existing 80m DEM supplies the kilometre-scale shape; narrow crests
   // and gullies on steep, exposed country break up smooth convex blobs.
   const a=hillNoise(wx/108+3,wy/108-8),g=1-Math.abs(2*hillNoise((wx+wy*.24)/94,(wy-wx*.17)/172)-1);
   const amp=(mountain?17:kind==='por'?8:5)*ruggedAt(x,y);
   sculpt+=amp*((a-.5)*.66+(g*g-.43)*.96);
  }
  return h+sculpt;""")
# Sample terrain roughness once on a stable 128m cache, rather than executing
# extra bicubic DEM lookups at every rendered vertex. Interpolate smoothly.
b=rep(b,"""function detailHeight(x,y){""","""const ruggedCache=new Map;
 function ruggedAt(x,y){
  const d=visualDEM||dem,u=x/128,v=y/128,i=Math.floor(u),j=Math.floor(v);
  const get=(a,b)=>{const k=a+','+b;if(ruggedCache.has(k))return ruggedCache.get(k);
   const X=a*128,Y=b*128,h=d?.detail(X,Y),hx=d?.detail(X+64,Y),hy=d?.detail(X,Y+64);
   const r=[h,hx,hy].every(Number.isFinite)?smooth((Math.hypot(hx-h,hy-h)/64-.15)/.65):0;
   ruggedCache.set(k,r);return r;};
  return lerp(lerp(get(i,j),get(i+1,j),smooth(u-i)),lerp(get(i,j+1),get(i+1,j+1),smooth(u-i)),smooth(v-j));
 }
 function detailHeight(x,y){""")
# Adaptive subdivision: select a stage-length-bounded set of high-relief
# distant mountain cells. All neighboring edges still use the same function.
# 4m/64m inner terrain and the road ribbons remain unchanged.
b=rep(b,"""const outerN=(a,b)=>{if(nearParents.has(key(a,b)))return 4;const q=parents.get(key(a,b));return q?(q.d<2300?4:2):1;};""","""const refinedOuter=new Set();
 if(mountain){
  const candidates=[];
  for(const p of outer){if(p.d<2300||p.d>4400)continue;
   const X=p.a*256,Y=p.b*256,pts=[[X,Y],[X+256,Y],[X+256,Y+256],[X,Y+256],[X+128,Y+128]].map(q=>terrain.detailHeight(...q));
   if(!pts.every(Number.isFinite))continue;
   const [a,b,c,d,m]=pts,curv=Math.abs(m-(a+b+c+d)*.25),slope=(Math.max(a,b,c,d,m)-Math.min(a,b,c,d,m))/256;
   const score=curv+Math.min(.90,slope)*19;
   if(score>16)candidates.push([key(p.a,p.b),score]);
  }
  candidates.sort((a,b)=>b[1]-a[1]);
  // At most 350 extra cells (~17k quads/68k vertices), and never more
  // than 5% of outer cells. This adds no draw calls or runtime simulation.
  for(const p of candidates.slice(0,Math.min(350,Math.ceil(outer.length*.05))))refinedOuter.add(p[0]);
 }
 const outerN=(a,b)=>{if(nearParents.has(key(a,b)))return 4;const q=parents.get(key(a,b));return q?(q.d<2300||refinedOuter.has(key(a,b))?4:2):1;};""")
# Shade forests with regional stand cohorts, independent of camera and RNG
# sequence. Exact positions, width, tree count and collision radius unchanged.
b=rep(b,"""const used=new Set();
 function plant""","""const used=new Set();
 function standTint(x,y,g,shade){
  if(g>=10)return [shade,shade,shade];
  const cohort=hillNoise(x/164+19,y/164-6),individual=hillHash(Math.round(x*2),Math.round(y*2));
  const warm=(cohort-.5)*.22+(individual-.5)*.08;
  const cool=(cohort-.5)*.10;
  const dim=shade*(.92+.13*cohort+.06*individual);
  return [clamp(dim*(1+warm),.56,1.12),clamp(dim*(1-cool*.34),.58,1.05),clamp(dim*(1-warm*.69+cool),.54,1.10)];
 }
 function plant""")
b=rep(b,"""group[g].push(p[0],p[1],floor-.04,s-50,size*Math.cos(angle),size*Math.sin(angle),zscale,phase,shade,shade,shade,1);""","""group[g].push(p[0],p[1],floor-.04,s-50,size*Math.cos(angle),size*Math.sin(angle),zscale,phase,...standTint(p[0],p[1],g,shade),1);""")
b=rep(b,"""p.size,.82,p.shade,p.shade,p.shade,1);""","""p.size*(.86+.25*hillNoise(p.x/115,p.y/115)),.82,...standTint(p.x,p.y,p.g,p.shade),1);""")
# Generate runtime with exact builder replacement and WRC-only shader changes.
r=rep(r,old,b)
a=r.index('function terrainMaterial(');z=r.index('function foliageColour(',a);m=r[a:z]
# In the late blend choose coherent mapped tree-floor / pasture, rather than
# painting an abstract brown stripe across every geographic classification.
# Existing photographs, slope normal and other data already sampled.
m=rep(m,"""  // V135 long-stage distance material:""","""  ${mappedCover&&k!=="swe"?`
  // V137 class-coherent verge: forest floor survives later meadow
  // overwrites. Use scanned albedo already sampled, with measured land-cover
  // weights and broad organic exposure; pixels do not select new textures.
  float rw137land=smoothstep(1.4,7.5,abs(uv.x))*(1.-smoothstep(150.,260.,d));
  float rw137tree=clamp(C.r,0.,1.);
  float rw137green=smoothstep(.25,.72,.67*rw137tree+.22*fw+.11*coarse);
  vec3 rw137duff=mix(vec3(.145,.102,.052),vec3(.31,.235,.136),smoothstep(.18,.78,soilLum));
  vec3 rw137moss=mix(vec3(.11,.17,.068),vec3(.28,.35,.145),coarse);
  vec3 rw137wood=mix(rw137duff,rw137moss,.30+.40*rw137green);
  rw137wood*=.82+.32*detailLum;
  vec3 rw137field=mix(landSample*vec3(.97,1.07,.91),earth*.76,smoothstep(.36,.74,fr)*(.23+.45*steep));
  rw137field*=.80+.36*coarse;
  c=mix(c,mix(rw137field,rw137wood,rw137tree),rw137land*.83*(1.-steep*.32));
  `:""}
  // V135 long-stage distance material:""")
# Broader coherent canopy color on remote terrain, with crown microvariation
# at appropriate projected sizes. Existing noise terms, no extra texture.
m=rep(m,"""vec3 forest=cover*(.77+.35*crowns);""","""vec3 rw137stand=mix(vec3(.90,1.01,.88),vec3(1.14,1.01,.84),field);
   vec3 forest=cover*(.71+.43*crowns)*rw137stand;""")
m=rep(m,"""vec3 exposedRock=detail*vec3(1.08,1.02,.94)*(.58+.40*crown2);""","""vec3 exposedRock=detail*vec3(1.12,1.03,.87)*(.60+.48*crown2);
   exposedRock*=mix(.78,1.16,smoothstep(.27,.75,field));""")
r=r[:a]+m+r[z:]
# On dry/clear documented WRC weather only, reduce excessive kilometre-scale
# airlight. Nearby scenery and all wet/snow/night / Open World weather stay
# unchanged. Atmosphere continues to respond to actual stage weather.
a=r.index('function sceneryLight(');z=r.index('function ',a+15);m=r[a:z]
m=rep(m,'float airAmount=${night?".56":k==="swe"?".77":clear?".49":".78"}*f;',
 'float airAmount=${night?".56":k==="swe"?".77":clear?".49":".78"}*f${clear?"*(1.-.30*smoothstep(220.,1500.,dist))":""};')
r=r[:a]+m+r[z:]
dst.write_text(r,newline='\n');out.write_text(b,newline='\n')
print('V137 WRC standalone builder and full runtime written.')
