"""V120: feed the actual windshield water and physical motor state into the
existing windscreen material, not a free-running shader sweep on a dry pane."""
from pathlib import Path
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else 'dist/rally.js')
s=p.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# The same motor as physical wiper arm/strip. Remaining physical beads are
# independent from new precipitation (legitimate transient drying).
rep('function rallyWiperRest(){return {angle:rallyWiperPark,extension:rallyWiperExtension(rallyWiperPark),rate:0}}',
'''function rallyWiperRest(){return {angle:rallyWiperPark,extension:rallyWiperExtension(rallyWiperPark),rate:0}}
// RALLY_DRY_GLASS_V120. Shared state for the glass composite and wiper draw.
// x: wet sweep/fringe coverage; y: actual residual bead buffer present;
// z: real motor cycling or completing its return to park; w: motor-time seconds.
function rallyGlassStateV120(frame,intensity,beadFloats){
 const motor=frame.glassMotion?.motor,active=!!motor&&(motor.mode==='cycle'||motor.mode==='finishing');
 const t=Number.isFinite(frame.t)?frame.t:0,start=motor?.dynamic?motor.start:0;
 const phase=active&&Number.isFinite(start)?Math.max(0,t-start):0;
 const water=Math.max(0,Math.min(1,Number(intensity)||0));
 const q=Math.max(0,Math.min(1,(water-.012)/.108)),sweep=active?q*q*(3-2*q):0;
 return [sweep,beadFloats>0?1:0,active?1:0,phase];
}''')
rep('uniform vec4 info,eye,localEye,drive,lighting,rwGlassCrack;','uniform vec4 info,eye,localEye,drive,lighting,rwGlassCrack,rwGlassWetV120;')
a=s.index('var Bs=`#version 300 es');b=s.index('`;var zs=',a)
glass=s[a:b]
def gr(old,new):
 global glass
 assert glass.count(old)==1,(old[:120],glass.count(old));glass=glass.replace(old,new,1)
gr(' float t=info.x;',' float t=rwGlassWetV120.w;\n float wetSweep=rwGlassWetV120.x;')
gr('float fresh=exp(-age*3.51)*inside;','float fresh=wetSweep*exp(-age*3.51)*inside*step(age,t+.0001);')
gr('float scratches=texture(grit,vec2(len*2.265,a*.055+t*.004)).g-.5;','float scratches=wetSweep>0.?texture(grit,vec2(len*2.265,a*.055+t*.004)).g-.5:0.;')
gr('float wipe=texture(grit,vec2(len*.743,a*.313)).r-.46;','float wipe=wetSweep>0.?texture(grit,vec2(len*.743,a*.313)).r-.46:0.;')
gr('float globs=texture(grit,vec2(len*.65,a*1.732+t*.081)).r;','float globs=wetSweep>0.?texture(grit,vec2(len*.65,a*1.732+t*.081)).r:0.;')
gr('float fringe=smoothstep(.446,.624,globs)*(1.-smoothstep(.001,.0038,abs(ridge)))*smoothstep(-.22,.12,wipe+.39*scratches)*angular*(side?0.:1.);','float fringe=wetSweep*smoothstep(0.,1.78,t)*smoothstep(.446,.624,globs)*(1.-smoothstep(.001,.0038,abs(ridge)))*smoothstep(-.22,.12,wipe+.39*scratches)*angular*(side?0.:1.);')
gr('vec4 bead=texture(drops,(rainCoord+vec2(.89,.073))/vec2(2.56,.86));','vec4 bead=rwGlassWetV120.y>0.?texture(drops,(rainCoord+vec2(.89,.073))/vec2(2.56,.86)):vec4(.5,.5,0.,0.);')
gr('c+=.021*(1.-inside)+.017*scratches;','c+=wetSweep*(.021*(1.-inside)+.017*scratches);')
gr('if(!side&&abs(a-localEye.w)<.56&&len<.858){','if(rwGlassWetV120.z>0.&&!side&&abs(a-localEye.w)<.56&&len<.858){')
s=s[:a]+glass+s[b:]
# Stop a parked stationary blade from endlessly removing/re-emitting real
# drops at its parked point. Final return-to-park remains a physical sweep.
rep('if(rallyWiperContacts(b,S,touchRadius,s,i)){','if(Math.abs(i.angle-s.angle)>1e-7&&rallyWiperContacts(b,S,touchRadius,s,i)){')
# Skip invisible parked-wiper raster pass (and its sample) for actual sunny dry
# conditions. Snow-only stages can still cycle their real blade.
rep('airWeather.draw(x,cut,renderW,renderH);Ni.use();Bi(x,!0);',
'''airWeather.draw(x,cut,renderW,renderH);const glassWetV120=rallyGlassStateV120(x,dryDrops?0:At.intensity,L.length);if(glassWetV120[2]){Ni.use();Bi(x,!0);}''')
rep('Nn.use(0,!0,resolution.msaa);Bi(x,!1);t.useProgram(_.p);if(_.u.rwGlassCrack)',
    'Nn.use(0,!0,resolution.msaa);Bi(x,!1);t.useProgram(_.p);if(_.u.rwGlassWetV120)t.uniform4fv(_.u.rwGlassWetV120,glassWetV120);if(_.u.rwGlassCrack)')
p.write_text(s)
print('V120 patched')
