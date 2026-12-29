#!/usr/bin/env python3
"""Apply the V102 visual-only road-water patch to Rally World's V101 runtime or a preceding nonoverlapping patch. Usage: apply-water.py SRC DEST"""
from pathlib import Path
import sys
if len(sys.argv)!=3: raise SystemExit(__doc__)
src,dest=map(Path,sys.argv[1:]); s=src.read_text()
if 'RW_ROAD_WATER_V102_BEGIN' in s:raise SystemExit('Water patch already present.')
def replace(before,after):
 global s
 n=s.count(before)
 if n!=1:raise ValueError(f'Expected one water hook, got {n}: {before[:120]}')
 s=s.replace(before,after,1)
mod=Path(__file__).with_name('water-runtime.js').read_text()
replace('const RallyWorldWeather=(()=>{',mod+'\nconst RallyWorldWeather=(()=>{')
replace(' function forecast(elapsed,x,z){', ' const poolCycleV102=RallyRoadWaterV102.bake(schedule);\n function forecast(elapsed,x,z){')
replace('let w={elapsed,hour,timeLabel,label:condition','let w={standingWater:RallyRoadWaterV102.sample(poolCycleV102,elapsed,x,z,(1-snowFraction)*(1-.76*desert)),elapsed,hour,timeLabel,label:condition')
replace("put('worldSnow',[w.snowCover,0,0,0]);","put('worldSnow',[w.snowCover,w.standingWater||0,0,0]);")
replace('uniform vec4 roadCapture;\nvec3 rainAsphalt','uniform vec4 roadCapture;\n${RallyRoadWaterV102.glsl}\nvec3 rainAsphalt')
replace('float film=worldSky.y*(1.-worldSnow.x);\n if(film<.003||asphaltMix<.02||dist>210.)return base;', '''float film=worldSky.y*(1.-worldSnow.x);
 float store=worldSnow.y*(1.-worldSnow.x); // visual reservoir only
 vec2 dpx=dFdx(point),dpy=dFdy(point);float foot=max(length(dpx),length(dpy));
 if(max(film,store)<.003||asphaltMix<.02||dist>210.)return base;''')
replace('float water=smoothstep(.60-.33*film,.78-.22*film,mask);','''float water=smoothstep(.60-.33*film,.78-.22*film,mask);
 // Depressions keep a smooth water surface after the film drains from the crown.
 // Do not gloss the entire road; steep surfaces have virtually no storage.
 float basin=smoothstep(.585-.16*store,.745-.12*store,mask)*smoothstep(.92,.995,normal.z);
 float standing=basin*store,depth=max(standing,film*water*water);
 float localWet=max(film,standing);
 if(localWet<.003)return base;
 water=max(water,standing);''')
replace('vec2 perturb=slope*mix(.17,.026,water)+ripples*.042*worldWeather.y;', 'vec2 perturb=slope*mix(.17,.026,water)+ripples*.042*worldWeather.y+rwWetWakeV102(P,depth,foot);')
replace('float sheen=film*asphaltMix*(.28+.62*water)', 'float sheen=localWet*asphaltMix*(.28+.62*water)')
replace('return mix(base*(1.-.18*film*asphaltMix),env,sheen', 'return mix(base*(1.-.18*localWet*asphaltMix),env,sheen')
replace(' // Pools are deterministic shallow basins in along-route metres.', ' ${RallyRoadWaterV102.glsl}\n // Pools are deterministic shallow basins in along-route metres.')
replace('ripple=mix(ripple,.027*waveNormal,.94*puddle);', '''ripple=mix(ripple,.027*waveNormal,.94*puddle);
    // Bend the existing reflected image in the actual mirror camera basis.
    vec2 wake=rwWetWakeV102(P,${k==="wal"?"max(puddle,ford)":"puddle"},footprintM);
    if(dot(wake,wake)>0.){
     vec4 bend=mirror*vec4(wake*min(10.,1.8+.12*d),0.,0.);
     coord+=.5*(bend.xy-reflected.xy*(bend.w/max(.01,reflected.w)))/max(.01,reflected.w);
    }''')
replace('}if(roof)roofCameraFrame(It,this,e);', '''}
 It.rwSignedV102=this.vel;It.rwContactV102=!this.airborne&&!(this.off>.7);
 if(roof)roofCameraFrame(It,this,e);''')
replace('const syncYielding=worldMode?()=>{}:', '''const rwWheelPathV102=(worldMode||!terrain||terrain.typ==="fir"||terrain.typ==="wal")?RallyRoadWaterV102.path():null;
const syncYielding=worldMode?()=>{}:''')
replace(' const priorShadowV85=solar.generationV85;', ''' // Once per successfully prepared driving frame, never from a cubemap, mirror, or shadow pass.
 if(rwWheelPathV102&&rwWheelPathV102.update(x,worldMode)){const road=worldMode?u:d;t.useProgram(road.p);rwWheelPathV102.upload(t,road.u);}
 const priorShadowV85=solar.generationV85;''')
dest.write_text(s)
