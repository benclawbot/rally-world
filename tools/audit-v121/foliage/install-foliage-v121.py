#!/usr/bin/env python3
"""Apply the V121 scenery illumination patch, no asset/geometry/caster changes."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
if 'RW_FOLIAGE_LIGHT_V121' in s:raise RuntimeError('Already applied')
def repl(a,b):
 global s
 assert s.count(a)==1,(a[:72],s.count(a));s=s.replace(a,b,1)
# Retire the old display-space grey/desaturation/brightness clamp. Actual
# scanned bark and leaves already contain source detail and color variation.
a='''    if(world)E=E.replace('c=sceneryDiffuse(c,flux);',`// Canopy fill and bounded leaf irradiance maintain separation without neon foliage.
    flux+=ambientLight*.16*(1.-shadow);
    flux=mix(flux,min(flux,vec3(1.35)),.57);
    c=sceneryDiffuse(c,flux);
    float leafY=luminance(c);c=mix(c,vec3(leafY)*vec3(.94,1.01,.90),.20+.18*smoothstep(.28,.60,leafY));c*=1.-.20*smoothstep(.29,.65,leafY);`);'''
repl(a,'    // V121 canopy light is applied after all material decorators.')
a=''' if(world)E=E.replace('c=sceneryDiffuse(c,flux);',`if(procLeaf(tag)){flux+=ambientLight*.16*(1.-direct);flux=mix(flux,min(flux,vec3(1.35)),.57);}c=sceneryDiffuse(c,flux);
 if(procLeaf(tag)){float leafY=luminance(c);c=mix(c,vec3(leafY)*vec3(.94,1.01,.90),.20+.18*smoothstep(.28,.60,leafY));c*=1.-.20*smoothstep(.29,.65,leafY);}`);'''
repl(a,' // V121 actual scanned leaf colors retained; directional irradiance applied last.')
# Add a final isolated illumination decorator. No additional uniforms, fetches,
# geometry or sampling, leaf/wood/ground keep native alpha and contact shadows.
anchor='[L,E]=RallyAirBudgetV111.shade(x,L,E,worldMode,e["course.json"]?.stage?.typ||"fir",lowOptics||GraphicsSettings.level()<3);'
repl(anchor,'E=RallyFoliageLightV121.shade(x,E,worldMode,e["course.json"]?.stage?.typ||"fir");'+anchor)
module=(Path(__file__).parent/'foliage-light-v121.js').read_text()
# insert before renderer construction. All helper declarations are program-local.
anchor='function Hs(r,e){'
repl(anchor,module+'\n'+anchor)
p.write_text(s);print('V121 foliage light patched:',p)
