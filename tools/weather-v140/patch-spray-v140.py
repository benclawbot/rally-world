from pathlib import Path
import sys
def patch(s):
 def rep(a,b):
  nonlocal s
  if s.count(a)!=1:raise ValueError(f"Expected one anchor: {a[:60]}, got {s.count(a)}")
  s=s.replace(a,b)
 rep("""  }else{
   // Oriented, tapering droplets: a transparent watery core, bright leading
   // reflection and dark side. Avoid neon rods or long white laser streaks.
   float sheet=step(3.5,type);""","""  }else if(mat==2.){
   // V140: water splashes are compact liquid beads, not projected lines.
   // Keep the existing ballistic material and light field. The bright cap
   // and darker rim follow the local illumination, with subpixel AA.
   float aa=clamp(fwidth(r),.04,.28);
   float disk=1.-smoothstep(1.-aa,1.,r);
   float rim=smoothstep(.40,.83,r);
   vec2 capOffset=illumination*.27;
   float glint=exp(-10.*dot(uv-capOffset,uv-capOffset));
   vec3 dye=mix(color.rgb*.63,min(vec3(.91),color.rgb*1.07+.035),clamp(.32*rim+.72*glint,0.,1.));
   pixel=vec4(dye,color.a*disk*(.59+.22*rim+.13*glint));
  }else{
   // Existing wet snow and particulate slush retain their material optics.
   float sheet=step(3.5,type);""")
 rep("""   const radius=p.size+(p.cloud?Math.min(p.type===5?(p.mat===0?2.4:p.mat===1?1.92:1.20):2.1,t*p.growth):0);""","""   const liquidDropV140=p.mat===2&&p.type>=3&&p.type<5&&!p.cloud;
   const radius=p.size*(liquidDropV140?1.22:1.)+(p.cloud?Math.min(p.type===5?(p.mat===0?2.4:p.mat===1?1.92:1.20):2.1,t*p.growth):0);""")
 rep("""   const asp=p.type>=3&&p.type<5?p.aspect*clamp(.75+.058*Math.hypot(vx,vy,vz),.75,1.45):p.aspect;""","""   const asp=liquidDropV140?clamp(p.aspect*.24,.92,1.32):p.type>=3&&p.type<5?p.aspect*clamp(.75+.058*Math.hypot(vx,vy,vz),.75,1.45):p.aspect;""")
 return s
if __name__=='__main__':
 p=Path(sys.argv[1]);q=Path(sys.argv[2]);q.write_text(patch(p.read_text()))
