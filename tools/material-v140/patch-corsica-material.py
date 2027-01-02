#!/usr/bin/env python3
"""Region-specific material calibration; no textures, geometry, or new passes."""
from pathlib import Path
import argparse

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"expected one anchor, found {s.count(a)}: {a[:130]}")
    return s.replace(a,b,1)

def patch(src):
    i=src.index('function roadShader(');j=src.index('const houseMaterials=',i)
    s=src[i:j]
    s=once(s,' const panzer=k==="ger"',' const corsica140=stage?.fullWrc&&stage.rallyId==="corsica";\n const panzer=k==="ger"')
    s=once(s,'?[.359,.355,.337]','?[.318,.320,.310]')
    # Use metre-based, near-isotropic breakup, not 48:1 longitudinal stretched noise.
    s=once(s,' vec3 large=texture(grit,p*vec2(.106,.029)).rgb;',' vec3 large=texture(grit,${corsica140?"mat2(.875,.484,-.484,.875)*P.xy*.073":"p*vec2(.106,.029)"}).rgb;')
    s=once(s,' vec3 rough=texture(grit,p*vec2(.53,.136)+.497).rgb;',' vec3 rough=texture(grit,${corsica140?"mat2(.71,.704,-.704,.71)*P.xy*.39":"p*vec2(.53,.136)"}+.497).rgb;')
    s=once(s,' vec3 streak=texture(grit,p*vec2(1.1,.023)+.2).rgb;',' vec3 streak=texture(grit,${corsica140?"p*vec2(.17,.12)":"p*vec2(1.1,.023)"}+.2).rgb;')
    s=once(s,' vec3 fine=texture(grit,p*vec2(3.82,.174)+.03*large.rg).rgb;',' vec3 fine=texture(grit,${corsica140?"P.xy*1.42":"p*vec2(3.82,.174)"}+.03*large.rg).rgb;')
    s=once(s,'+.15*large.rb;','+${corsica140?".034":".15"}*large.rb;')
    s=once(s,'ger:".145"','ger:corsica140?".285":".145"')
    s=once(s,'chipUV+=vec2(.17,.419)+.19*large.gb+.055*rough.rg;','chipUV+=vec2(.17,.419)+${corsica140?".047":".19"}*large.gb+${corsica140?".014":".055"}*rough.rg;')
    s=once(s,'float grain=.71*scan.g+.29*chips.g;','float grain=${corsica140?"mix(.5,.81*scan.g+.19*chips.g,.33+.67*visibleBeds)":".71*scan.g+.29*chips.g"};')
    s=once(s,'*(.968+.98*(grain-.5)+.178*(rough.r-.5));','*(.968+${corsica140?".65":".98"}*(grain-.5)+${corsica140?".095":".178"}*(rough.r-.5));')
    s=once(s,'${k==="ger"?"hardRelief*=.53;":""}','${k==="ger"?(corsica140?"hardRelief*=.43;":"hardRelief*=.53;"):""}')
    s=once(s,' vec3 micro=normalize(n+vec3(bump*(1.-.938*smoothFilm),0.));',' vec3 micro=normalize(n+vec3(bump*(1.-.938*smoothFilm)*${corsica140?"(.67*(.36+.64*visibleBeds))":"1."},0.));')
    # Real road scan still visible; broad repair weather colour comes from existing
    # isotropic texture channel, so no artificial stripe or extra noise fetch.
    s=once(s,'  c*=mix(.95,1.045,wearPatch)*(1.-.105*resurfaced);','  c*=${corsica140?"mix(.975,1.025,wearPatch)*(1.-.080*resurfaced)":"mix(.95,1.045,wearPatch)*(1.-.105*resurfaced)"};\n  ${corsica140?`c*=mix(.98,1.025,smoothstep(.18,.73,large.r))*(.99+.025*rough.g);`:""}')
    s=once(s,'float variation=clamp(.5+(large.r-.48)*1.73+(large.b-.47)*.73,.0,1.);','float variation=clamp(.5+(large.r-.48)*${corsica140?".85":"1.73"}+(large.b-.47)*${corsica140?".40":".73"},.0,1.);')
    s=once(s,'c*=.94+.15*variation+.12*(rough.r-.5)-.061*swept-.028*rut;','c*=${corsica140?".97+.08*variation+.07*(rough.r-.5)-.045*swept-.016*rut":".94+.15*variation+.12*(rough.r-.5)-.061*swept-.028*rut"};')
    src=src[:i]+s+src[j:]
    i=src.index('function terrainMaterial(');j=src.index('function foliageColour(',i)
    s=src[i:j]
    s=once(s,' const alpineDry=',' const corsica140=fullWrc&&region==="corsica";\n const alpineDry=')
    # Reuse precisely the existing two atlas texture reads, but with physically
    # sized CC0 grass_ground 2.51m and forest_floor 2.14m. The previous alpine
    # facies used a pale sandy gravel scan and macro aerial dirt at road scale.
    s=once(s,'  vec2 rwGroundP=diagonal*.117;','  vec2 rwGroundP=diagonal*${corsica140?".3984":".117"};')
    s=once(s,'  vec3 landSample=rwVarietyGroundV129(rwGroundP,${terrainStageBaseV129[terrainKey]});','  vec3 landSample=rwVarietyGroundV129(rwGroundP,${corsica140?4:terrainStageBaseV129[terrainKey]});')
    s=once(s,'  int rwAtlasTile=rwAtlasFacies<.37?','  int rwAtlasTile=${corsica140?"6:":"rwAtlasFacies<.37?"}')
    # The ternary tail above would be invalid with a literal 6. Instead build
    # the original or constant entire expression in a template.
    a='  int rwAtlasTile=${corsica140?"6:":"rwAtlasFacies<.37?"}${terrainStageChoicesV129[terrainKey][0]}:rwAtlasFacies<.61?${terrainStageChoicesV129[terrainKey][1]}:${terrainStageChoicesV129[terrainKey][2]};'
    b='  int rwAtlasTile=${corsica140?"6":"rwAtlasFacies<.37?"+terrainStageChoicesV129[terrainKey][0]+":rwAtlasFacies<.61?"+terrainStageChoicesV129[terrainKey][1]+":"+terrainStageChoicesV129[terrainKey][2]};'
    s=once(s,a,b)
    s=once(s,'  float rwAtlasCert=smoothstep(.014,.09,min(abs(rwAtlasFacies-.37),abs(rwAtlasFacies-.61)));','  float rwAtlasCert=${corsica140?"1.":"smoothstep(.014,.09,min(abs(rwAtlasFacies-.37),abs(rwAtlasFacies-.61)))"};')
    s=once(s,'diagonal*rwTerrainScaleV129(rwAtlasTile)+.116*gr.rb','diagonal*${corsica140?".4673":"rwTerrainScaleV129(rwAtlasTile)"}+${corsica140?".020":".116"}*gr.rb')
    # Place the coherent flat/rolling bank material at the end, after the old
    # V110 blanket and V136 pale mineral layer. Retain steep rock, water, far
    # scenery and the road shoulder fade; never paint soil over water.
    extra='''  ${corsica140?`
   // RW_CORSICA_BANK_V140: photo leaf litter and dry grass, coherent substrate.
   float cover140=(clamp(C.r,0.,1.)*(1.-smoothstep(1.,1.24,C.r)));
   float mineral140=smoothstep(.32,.75,steep)*(.45+.55*fr);
   float litter140=clamp(.16+.48*cover140+.14*fw+.22*(gr.g-.5),.02,.84);
   vec3 medGrass140=landSample*vec3(.71,1.16,.72);
   vec3 medLitter140=rwPhotograph*vec3(.67,.72,.65);
   vec3 medGround140=mix(medGrass140,medLitter140,litter140);
   vec3 medSoil140=mix(soilDetail*vec3(.75,.70,.58),clods*vec3(.66,.65,.59),.29+.25*fr);
   float dryDust140=(1.-smoothstep(.30,2.45,abs(uv.x)))*(.51+.25*gr.r);
   float groundMix140=clamp(mineral140+dryDust140+.10*drySite,0.,1.);
   medGround140=mix(medGround140,medSoil140,groundMix140);
   // Real photo variation supplies the small-scale detail. Keep strong
   // contrast away from broad low-frequency pigment so there is no chalk
   // or repeated brown/white patchwork on flat dry scenery.
   medGround140*=.92+.19*broad+.14*(grain.g-.5);
   float nearMed140=(1.-smoothstep(96.,175.,d))*smoothstep(.16,1.15,abs(uv.x))*(1.-smoothstep(.55,.92,steep));
   float water140=smoothstep(.20,.65,-C.r);
   c=mix(c,medGround140,nearMed140*.92*(1.-water140));
   phMaterialRoughness=mix(phMaterialRoughness,.90,nearMed140*.66);
  `:""}
'''
    tail=s.rindex("\n `;\n}");s=s[:tail]+extra+s[tail:]
    # Corsica's prior material blend height gradients are much too strong
    # on shallow ground; use .035m rather than .057m across scanned details.
    s=once(s,'k==="sar"||k==="alp"?".082":".057"','k==="sar"||k==="alp"?".082":corsica140?".035":".057"')
    return src[:i]+s+src[j:]

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.write_text(patch(a.input.read_text()),encoding='utf-8')
