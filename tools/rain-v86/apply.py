"""Apply idempotent V86 optical overlay to the exact V85 runtime, or use --output."""
import argparse, hashlib,json
from pathlib import Path
d=Path(__file__).resolve().parent/'src'; arg=argparse.ArgumentParser();arg.add_argument('runtime',type=Path);arg.add_argument('--output',type=Path);a=arg.parse_args(); src=a.runtime.read_bytes();s=src.decode()
if 'RALLY_BODY_WATER_V86_BEGIN' in s:
 if a.output:a.output.write_bytes(src)
 raise SystemExit(0)
assert hashlib.sha256(src).hexdigest()=='2c9e9705d1b02ff3cf96b648a825e26696e8f477a478a9fbb42ba7c3cf3e2905','Expected exact consolidated V85 body and shader contracts.'
def sub(old,new):
 global s
 assert s.count(old)==1,old[:90]
 s=s.replace(old,new)
code=(d/'body-water.js').read_text().replace('__BAKED_PROFILES__',(d/'profiles.json').read_text())
sub(' function makeVehicle(gl,mesh,stage,small,bind,compile,wreckRaw){',code+'\n function makeVehicle(gl,mesh,stage,small,bind,compile,wreckRaw,waterUnitV86){')
sub(' if(damagedQA)globalThis.RallyDamageRenderQA=', ' const bodyRain86=RallyBodyRainV86.renderer(gl,bind,k,damagedQA,waterUnitV86,stage);\n if(damagedQA)globalThis.RallyDamageRenderQA=')
sub('  updateBodyWaterFlow(gl,u,v);','  updateBodyWaterFlow(gl,u,v);bodyRain86.set(u,v,x,currentBody.vehicleID);')
sub('RallyStage.makeVehicle(t,e[RallyStage.sedan.file],terrain,l,$e,h,e["wreck.pack"]);','RallyStage.makeVehicle(t,e[RallyStage.sedan.file],terrain,l,$e,h,e["wreck.pack"],c.indexOf("frameTex"));')
sub(' const bodyWaterSurface=`\n vec3 rwFlowHash',' const bodyWaterSurface=`\n'+(d/'water.glsl').read_text()+'\n vec3 rwFlowHash')
begin=s.index(' float rwFlowFilm=0.;\n if(worldRain>.001)');end=s.index(' float rough=paint?`',begin)
s=s[:begin]+(d/'integration.glsl').read_text()+s[end:]
# Reflection/refraction of small lenses on unlit glass. Only hydrated material changes.
sub("   s=rep(s,'float alpha=0.;',`float alpha=0.;", """   s=rep(s,'alpha=.65+.23*pow(1.-nV,3.)+.065*sky;',`alpha=.65+.23*pow(1.-nV,3.)+.065*sky;
   if(rwOpticalEdge>.001){
    float lip=smoothstep(-.16,.26,rwCapSide);
    vec3 wetRefl=mix(col*.66,max(env*.68,skyIrradiance*.64+ambientLight*.14),lip);
    wetRefl=mix(wetRefl,env*1.04,pow(1.-nV,3.));
    col=mix(col,wetRefl,min(.86,rwOpticalEdge*.96));alpha=mix(alpha,.89,rwOpticalEdge*.46);
   }`);
   s=rep(s,'float alpha=0.;',`float alpha=0.;""")
sub('col=mix(col,reflectedWater,waterEdge);','''col=mix(col,reflectedWater,waterEdge);
   if(rwOpticalEdge>.001){
    // Paired refractive dark rim / sky-lit opposing lip. Only real scene
    // irradiance is reflected; no snow-white decal or night emission.
    float rwLip=smoothstep(-.19,.32,rwCapSide);
    vec3 rwWet=mix(col*.76,max(.71*col,.53*skyIrradiance+.055*ambientLight),rwLip);
    col=mix(col,rwWet,rwOpticalEdge*.51);
   }''')
(a.output or a.runtime).write_text(s)
print('V86 runtime',hashlib.sha256(s.encode()).hexdigest(),len(s.encode()))
