from pathlib import Path
import difflib
src=Path('../../rally-recovery/.sites-checkout/dist/rally-1ae08473b0658d58.js').read_text()
s=src
def repl(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a));s=s.replace(a,b,1)
# Same solar depth map and same hardware PCF reads. Full angular sun diameter
# gives detached shadows proper finite light source softness. Preserve near
# wheel/branch contact floor. Overcast max kernel is modestly larger.
repl('float width=clamp(.66+.27*rwOpenShade+separation*texPerMetre*mix(.0047,.038,worldRad.x),.66,3.70);','float width=clamp(.72+.32*rwOpenShade+separation*texPerMetre*mix(.0093,.043,worldRad.x),.72,4.05);')
repl('float width=mix(.93,2.35,worldRad.x)+.33*rwOpenShade;','float width=mix(1.32,2.70,worldRad.x)+.54*rwOpenShade;')
repl('float kernel=mix(1.16,2.35,worldRad.x);','float kernel=mix(1.48,2.70,worldRad.x);')
# same three comparisons in lean receiver; gap is distance outside tyre/axle
# envelope, so preserve contact width while increasing detached roof/wing
# penumbra in direct sunlight. Existing map, same cached scenery pass.
repl('float w=clamp(.86+.24*min(receiver,2.2)+cover*.80+dim.x/6.96*sep*mix(.0047,.012,cover),.86,4.75);','float w=clamp(.86+.24*min(receiver,2.2)+cover*.80+dim.x/6.96*sep*mix(.0093,.021,cover),.86,6.15);')
repl('sep*mix(.0047,.031,cover)+scattering),.81,8.25);','sep*mix(.0093,.035,cover)+scattering),.81,8.25);')
# Keep the accurate existing real depth-aware probe. On Auto/integrated the
# original path dropped correction; now do a second lookup only for sharp
# local reflected geometry. Sample first already has radial encoded depth.
a=' return ${lookup}(tex,garageProbeCoord(dir,level,probeBlend.y),level).rgb;'
b=''' vec4 captured=${lookup}(tex,garageProbeCoord(dir,level,probeBlend.y),level);
 // Encoded true depth, no guessed world-box. Near planes/tunnel walls get
 // a bounded parallax lookup; distant sky/rough reflections remain one read.
 if(level>=2.85||captured.a>=.69||captured.a<=.025)return captured.rgb;
 vec3 off=P-centre;
 float radius=clamp(6.*captured.a/max(.012,1.-captured.a),.7,13.35);
 float projected=dot(off,dir);
 float travel=max(.15,sqrt(max(.04,radius*radius-dot(off,off)+projected*projected))-projected);
 // Locally tangent wall correction is bounded by the captured radial
 // hit; never estimate a new wall or invent an environment map.
 float planeTravel=max(.15,radius-projected);
 travel=mix(travel,planeTravel,.7*(1.-smoothstep(4.,11.,radius)));
 vec3 corrected=off+dir*travel;
 return ${lookup}(tex,garageProbeCoord(corrected,level,probeBlend.y),level).rgb;'''
repl(a,b)
# Keep HDR full-quality two-read path, improve sharp depth LOD to avoid
# unrelated sky bleeding into the alpha distance. No third lookup.
repl('float a=textureLod(tex,garageProbeCoord(dir,level,probeBlend.y),level).a;','float hitMip=level<2.85?min(level,1.45):level;\n float a=textureLod(tex,garageProbeCoord(dir,hitMip,probeBlend.y),hitMip).a;')
# World headlamp: retain two independently shaped optics and chassis anchor;
# update far-field hotspot and an asymmetric, gradual low-beam cutoff.
# Comparable exponential count (two exp instead of old four). Day guard
# still inserted later and NPC lamp terms unchanged.
old='float w=1.9+z*.17;float fan=exp(-pow(x/w,2.)*2.1)*exp(-pow((y+.021*z)/(1.+z*.024),2.)*2.5);float spot=exp(-pow((abs(x)-.67)/(1.35+.055*z),2.)*2.2)*exp(-pow((y+.022*z)/(1.+.019*z),2.)*2.1);/* V88_WORLD_BEAM_NEAR_ENVELOPE */ return nearEnvelope*vec3(2.8,2.57,2.24)*(fan*.65+spot)*worldWeather.w/(1.+z*z*.00072)*(1.-smoothstep(90.,164.,z));'
new='''float ax=abs(x),z2=z*z;vec2 fanUV=vec2(max(ax-.67,0.)/(1.65+.22*z),(y+.056*z)/(.82+.058*z));vec2 spotUV=vec2((ax-.67-.018*z)/(1.10+.074*z),(y+.018*z)/(.60+.034*z));
 float fan=exp(-2.05*dot(fanUV,fanUV)),spot=exp(-2.08*dot(spotUV,spotUV));
 // Right-hand traffic low-beam cutoff rises gently toward right verge;
 // softer overlap at distance and two genuine light origins near the car.
 float incline=(y-.12)/max(3.,z);
 float kick=.010+.020*smoothstep(.05,.65,x/max(3.,z));
 float cut=1.-.83*smoothstep(kick-.007,kick+.026,incline);
 /* V88_WORLD_BEAM_NEAR_ENVELOPE */return nearEnvelope*vec3(2.80,2.57,2.24)*(fan*.67+spot*1.03)*cut*worldWeather.w/(1.+z2*.00070)*(1.-smoothstep(90.,164.,z));'''
repl(old,new)
Path('candidate-optical.js').write_text(s)
Path('shadow-probe-lamp.patch').write_text(''.join(difflib.unified_diff(src.splitlines(True),s.splitlines(True),'a/dist/rally.js','b/dist/rally.js')))
print('candidate',len(s),'bytes')
