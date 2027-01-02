#!/usr/bin/env python3
"""Composably patch Rally World V135+ runtime. Only airborne rain rendering and cockpit glass optical composition/weather precedence."""
from pathlib import Path
import sys

def patch(s):
    def rep(a,b,n=1):
        nonlocal s
        hits=s.count(a)
        if hits!=n: raise RuntimeError(f"Expected {n} anchor(s), found {hits}: {a[:100]}")
        s=s.replace(a,b)
    helper="""// RALLY_DROP_OPTICS_V136: finite live precipitation wins even at zero.
// Old stage/preview frames without weather use the same timed stage sampler.
function rallyPrecipV136(frame,stage){
 const w=frame?.weather, typ=stage?.typ;
 const liveRain=Number.isFinite(w?.rain),liveSnow=Number.isFinite(w?.snow);
 const stageWeather=(!liveRain||!liveSnow)&&stage?RallyStageWeatherV124.sample(stage,frame?.t??0):null;
 const clamp=(v)=>Math.max(0,Math.min(1,Number.isFinite(v)?v:0));
 const rain=clamp(liveRain?w.rain:stageWeather?.rain??0);
 const snow=clamp(liveSnow?w.snow:stageWeather?.snow??0);
 return {rain,snow};
}
"""
    rep("function rallyAirWeatherV80(gl,stage,small){",helper+"\nfunction rallyAirWeatherV80(gl,stage,small){")
    # Replace only the rain branch, preserving all existing snowfall/airborne dust dynamics.
    start="  if(kind==0){\n   vec3 pos=rainPosition.xyz,v=rainVelocity.xyz-vec3(windOffset.zw,viewportTime.w);"
    end="  // Two local volumes."
    out="""  if(kind==0){
   // True moving droplets, never shutter-extruded strips. Each silhouette is
   // centred on one current world position, using the measured drop diameter.
   vec3 pos=rainPosition.xyz;
   vec4 p=vp*vec4(pos,1.);
   vec2 q=vec2(float(gl_VertexID&1),float(gl_VertexID>>1))*2.-1.;
   if(p.w<.16||rainVelocity.w<.003){gl_Position=vec4(2.,2.,2.,1.);look=vec4(0.);uv=q;return;}
   float unit=clamp(viewportTime.y/720.,.65,1.65);
   float focal=length(vec3(vp[0].y,vp[1].y,vp[2].y))*viewportTime.y*.5;
   float dia=rainPosition.w*.001,diamPx=dia*focal/max(.20,p.w);
   float radius=clamp(.50*diamPx+.58*unit,max(.92,.95*unit),3.10*unit);
   // Large drops flatten slightly from aerodynamic pressure; never elongate
   // with vehicle speed or camera rotation. Small drops remain round.
   float flatten=mix(1.,.82,smoothstep(1.1,3.8,rainPosition.w));
   vec2 delta=q*radius*vec2(1.,flatten);
   float opacity=rainVelocity.w*mix(.62,.97,c)*clamp(diamPx/(radius*2.)+.43,.37,1.);
   opacity*=mix(.31,.96,airCounts.w);
   float lamp=rwWxLampV85(pos);
   gl_Position=vec4(p.xy+delta*(2./viewportTime.xy)*p.w,p.z,p.w);
   uv=q;look=vec4(0.,opacity*(1.+lamp*1.3),d,airCounts.w+lamp*.88);
   return;
  }
"""
    assert s.count(start)==2
    for _ in range(2):
        a=s.index(start); b=s.index(end,a)
        s=s[:a]+out+s[b:]
    # The actual sphere support is radial, with subtle sky glint and dark rim.
    rep("""   float profile=1.-smoothstep(.02,1.,abs(uv.x));
   // Bright refractive head and a smoothly tapered transparent tail.
   float tip=smoothstep(-1.,-.74,uv.y)*(1.-smoothstep(.48,1.,uv.y));
   float streak=mix(1.,.44,smoothstep(-.65,.94,uv.y));
   a=look.y*profile*tip*streak;c=mix(vec3(.60,.67,.72),vec3(.83,.87,.90),look.z)*(.52+.48*min(1.5,look.w));""",
"""   float r=length(uv),aa=clamp(fwidth(r),.055,.40);
   float disk=1.-smoothstep(1.-aa,1.,r);
   float rim=smoothstep(.44,.78,r);
   float cap=exp(-10.*dot(uv-vec2(-.27,.30),uv-vec2(-.27,.30)));
   a=clamp(look.y*disk*(.33+.31*rim+.34*cap),0.,.93);
   c=mix(vec3(.49,.58,.66),vec3(.90,.94,.98),clamp(cap*.82+rim*.23+look.z*.08,0.,1.))*(.54+.46*min(1.5,look.w));""",2)
    rep("""  const w=frame.weather,typ=stage?.typ,ow=!!w;
  const rain=clamp(ow?w.rain||0:((typ!=='swe'&&(stage?.rain||typ==='fir'||!stage)) ? .68 : 0)),
        snow=clamp(ow?w.snow||0:(typ==='swe' ? .64 : 0)),""",
"""  const w=frame.weather,precip=rallyPrecipV136(frame,stage);
  // Interior rain is represented exclusively by water adhered to the glass.
  const rain=frame.chase?precip.rain:0,
        snow=precip.snow,""",2)
    rep("if(x.replayReset)At.first=undefined;if(x.weather)At.intensity=x.weather.rain+x.weather.snow*.20;let L=x.chase?null:At.advance(x.t,x.vel,x.drive[2],x.glassMotion);",
"""if(x.replayReset)At.first=undefined;const precipV136=rallyPrecipV136(x,terrain);At.intensity=Math.min(1,precipV136.rain+precipV136.snow*.20);let L=x.chase?null:At.advance(x.t,x.vel,x.drive[2],x.glassMotion);""")
    # Restore actual atlas optics: V135 had sampled normals/coverage but discarded them.
    anchor=""" if(side)c=c*.651+vec3(.007,.009,.012);
 // Crack facets only"""
    rep(anchor,""" if(side)c=c*.651+vec3(.007,.009,.012);
 // RALLY_DROP_OPTICS_V136: the integrated bead atlas contains real surface
 // position, normal, cap height and alpha; each follows the existing solver
 // and physical wiper contacts. Apply refraction BEFORE blade compositing.
 // Dry glass takes no additional texture samples and remains identical.
 if(amount>.018){
  float water=clamp(amount,0.,1.);
  vec2 slope=nn/max(water,.19);
  float meniscus=clamp(bead.b/max(water,.19),0.,1.);
  vec2 warp=clamp(slope,vec2(-1.),vec2(1.))*vec2(.0077,.0094);
  // Specular highlights sit off-centre on the cap, with a dark lower edge
  // from total internal reflection. The scene itself refracts through it.
  vec3 transmit=windRadiance(outsideTex,clamp(center+warp,vec2(.001),vec2(.999)));
#ifdef RALLY_HDR
  transmit=pow(max(transmit,vec3(0.)),vec3(1./2.2));
#endif
  transmit=transmit*.947+vec3(.016,.018,.018);
  if(side)transmit=transmit*.651+vec3(.007,.009,.012);
  float border=(1.-smoothstep(.21,.79,meniscus))*smoothstep(.025,.22,water);
  float glint=pow(max(0.,dot(normalize(vec3(slope,max(.16,meniscus))),normalize(vec3(-.38,.68,.79)))),7.);
  float reflected=clamp(.15+.72*dot(transmit,vec3(.213,.715,.072))+.40*lighting.x,.11,.82);
  c=mix(c,transmit,smoothstep(.012,.69,water)*.95);
  c*=1.-water*border*(.49+.28*max(0.,-slope.y));
  c+=vec3(.72,.83,.94)*reflected*water*(.44*glint+.20*border*max(0.,slope.y));
 }
 // Crack facets only""")
    return s

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit("usage: patch_rain_v136.py input.js output.js")
    original=Path(sys.argv[1]).read_text(encoding="utf-8")
    result=patch(original)
    Path(sys.argv[2]).write_text(result,encoding="utf-8")
    print(f"Patched {len(original)} -> {len(result)} characters")
