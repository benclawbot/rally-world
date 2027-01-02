#!/usr/bin/env python3
"""V141 isolated photographic dry road + region-specific verge material recipes."""
from pathlib import Path
import argparse

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f"expected one anchor {s.count(a)}: {a[:120]}")
    return s.replace(a,b,1)

def patch(src):
    i=src.index('function roadShader(');j=src.index('const houseMaterials=',i)
    s=src[i:j]
    # Preserve original Corsica V140 road, extend its verified sampling
    # to daylight bitumen only. Panzer concrete/Turini ice/wet road remain.
    s=once(s,' const panzer=k==="ger"&&!!stage&&["germany-ss12","germany-ss13","panzerplatte"].includes(stage.id);',
           ' const panzer=k==="ger"&&!!stage&&["germany-ss12","germany-ss13","panzerplatte"].includes(stage.id);\n const dryTar141=!!stage?.fullWrc&&k==="ger"&&!panzer&&!stage.rain&&["corsica","monte-carlo","germany","spain"].includes(stage.rallyId);\n const dryGravel141=!!stage?.fullWrc&&!stage.rain&&(k==="por"||k==="sar")&&["portugal","spain"].includes(stage.rallyId);')
    s=s.replace('corsica140?', 'dryTar141?')
    # The Corsica-only variable was used exclusively in shader selection within
    # the old V140 road; regional base colour choice remains independent.
    s=once(s,'por:[.77,.661,.512],sar:[.746,.594,.413],','por:dryGravel141?[.717,.625,.49]:[.77,.661,.512],sar:dryGravel141?[.702,.557,.390]:[.746,.594,.413],')
    # Gravel keeps physical swept paths and roughness, but no 48x stretched
    # noise: longitudinal compaction remains at an approximate 2:1 aspect.
    for old,new in [
      ('dryTar141?"mat2(.875,.484,-.484,.875)*P.xy*.073"','(dryTar141||dryGravel141)?"mat2(.875,.484,-.484,.875)*P.xy*.073"'),
      ('dryTar141?"mat2(.71,.704,-.704,.71)*P.xy*.39"','(dryTar141||dryGravel141)?"mat2(.71,.704,-.704,.71)*P.xy*.39"'),
      ('dryTar141?"p*vec2(.17,.12)":"p*vec2(1.1,.023)"','dryTar141?"p*vec2(.17,.12)":dryGravel141?"p*vec2(.38,.19)":"p*vec2(1.1,.023)"'),
      ('dryTar141?"P.xy*1.42":"p*vec2(3.82,.174)"','dryTar141?"P.xy*1.42":dryGravel141?"P.xy*1.70":"p*vec2(3.82,.174)"'),
      ('dryTar141?".85":"1.73"','dryTar141?".85":dryGravel141?"1.05":"1.73"'),
      ('dryTar141?".40":".73"','dryTar141?".40":dryGravel141?".54":".73"'),
      ('dryTar141?".034":".15"','dryTar141?".034":dryGravel141?".057":".15"'),
      ('dryTar141?".047":".19"','dryTar141?".047":dryGravel141?".072":".19"'),
      ('dryTar141?".014":".055"','dryTar141?".014":dryGravel141?".026":".055"'),
      ('dryTar141?"mix(.5,.81*scan.g+.19*chips.g,.33+.67*visibleBeds)":".71*scan.g+.29*chips.g"','dryTar141?"mix(.5,.81*scan.g+.19*chips.g,.33+.67*visibleBeds)":dryGravel141?"mix(.5,.76*scan.g+.24*chips.g,.58+.42*visibleBeds)":".71*scan.g+.29*chips.g"'),
      ('dryTar141?".65":".98"','dryTar141?".65":dryGravel141?".84":".98"'),
      ('dryTar141?".095":".178"','dryTar141?".095":dryGravel141?".13":".178"'),
      ('dryTar141?"(.67*(.36+.64*visibleBeds))":"1."','dryTar141?"(.67*(.36+.64*visibleBeds))":dryGravel141?"(.86*(.65+.35*visibleBeds))":"1."')]:
        s=once(s,old,new)
    s=once(s,'  c*=1.-wear*hard-.171*threads-.122*stripes-scuff;','  c*=1.-wear*hard-${dryGravel141?".112":".171"}*threads-${dryGravel141?".074":".122"}*stripes-scuff;')
    src=src[:i]+s+src[j:]
    i=src.index('function terrainMaterial(');j=src.index('function foliageColour(',i)
    s=src[i:j]
    s=once(s,'function terrainMaterial(k,fullWrc=false,region="",mappedCover=false){','function terrainMaterial(k,fullWrc=false,region="",mappedCover=false,stageId=""){')
    s=once(s,' const corsica140=fullWrc&&region==="corsica";',
      ''' const corsica140=fullWrc&&region==="corsica";
 const alpine141=fullWrc&&region==="monte-carlo"&&k==="ger";
 const iberia141=fullWrc&&["portugal","spain"].includes(region)&&(k==="por"||k==="sar");
 const temperate141=fullWrc&&region==="germany"&&k==="ger"&&!["germany-ss12","germany-ss13","panzerplatte"].includes(stageId);
 const photo141=alpine141||iberia141||temperate141;''')
    # No extra sampler/fetch: regional choice of the same two existing atlas
    # read sites and measured photo tile scales. Ground = grass_ground 2.51m;
    # mineral = mossy_rock 3m Alpine, withered_grass 2m Iberia, forest_floor
    # 2.14m temperate. Existing soil/grit/clods reads drive regional facets.
    s=once(s,'diagonal*${corsica140?".3984":".117"}','diagonal*${corsica140?".3984":alpine141?"((C.r>1.10||C.r<-.18)?.117:.3800)":".117"}')
    s=once(s,'${corsica140?4:terrainStageBaseV129[terrainKey]}','${corsica140?"4":alpine141?"((C.r>1.10||C.r<-.18)?"+terrainStageBaseV129[terrainKey]+":15)":terrainStageBaseV129[terrainKey]}')
    s=once(s,'${corsica140?"6":"rwAtlasFacies<.37?"+terrainStageChoicesV129[terrainKey][0]','${corsica140?"6":alpine141?"((C.r>1.10||C.r<-.18)?(rwAtlasFacies<.37?"+terrainStageChoicesV129[terrainKey][0]+":rwAtlasFacies<.61?"+terrainStageChoicesV129[terrainKey][1]+":"+terrainStageChoicesV129[terrainKey][2]+"):"+(temperate141?"6":alpine141?"7":"5")+")":"rwAtlasFacies<.37?"+terrainStageChoicesV129[terrainKey][0]')
    s=once(s,'${corsica140?"1.":"smoothstep(.014,.09,min(abs(rwAtlasFacies-.37),abs(rwAtlasFacies-.61)))"}','${corsica140?"1.":alpine141?"((C.r>1.10||C.r<-.18)?smoothstep(.014,.09,min(abs(rwAtlasFacies-.37),abs(rwAtlasFacies-.61))):1.)":"smoothstep(.014,.09,min(abs(rwAtlasFacies-.37),abs(rwAtlasFacies-.61)))"}')
    s=once(s,'${corsica140?".4673":"rwTerrainScaleV129(rwAtlasTile)"}+${corsica140?".020":".116"}','${corsica140?".4673":alpine141?"((C.r>1.10||C.r<-.18)?rwTerrainScaleV129(rwAtlasTile):.3333)":"rwTerrainScaleV129(rwAtlasTile)"}+${corsica140?".020":alpine141?"((C.r>1.10||C.r<-.18)?.116:.020)":".116"}')
    # Keep authentic variation on Corsica by gradual local moisture/soil exposure,
    # using real source scans (not white/brown high contrast masks).
    s=once(s,'float litter140=clamp(.16+.48*cover140+.14*fw+.22*(gr.g-.5),.02,.84);',
           'float litter140=clamp(.13+.42*cover140+.13*fw+.44*(smoothstep(.29,.75,.54*gr.g+.46*gr.r)-.38),.04,.88);')
    s=once(s,'float groundMix140=clamp(mineral140+dryDust140+.10*drySite,0.,1.);',
           'float exposed140=smoothstep(.48,.82,.48*fr+.29*drySite+.23*gr.r);\n   float groundMix140=clamp(mineral140+dryDust140+.10*drySite+.32*exposed140*(1.-.55*cover140),0.,1.);')
    # New regional finish layer only where crop and water aren't dominant.
    # Existing crop terrain from V138 is preserved, as are far horizon, steep
    # rock outcrop, snow and wet season material classes.
    new='''  ${photo141?`
  // RW_REGIONAL_VERGE_V141: photo-driven ground types, not one olive carpet.
  float canopy141=clamp(C.r,0.,1.)*(1.-smoothstep(1.,1.27,C.r));
  canopy141=mix(.30,canopy141,smoothstep(11.,24.,abs(uv.x)));
  float protected141=max(smoothstep(.18,.68,-C.r),smoothstep(1.,1.28,C.r));
  float exposure141=smoothstep(.32,.72,.58*fr+.20*steep+.22*gr.r);
  float patch141=smoothstep(.28,.72,.48*gr.r+.33*gr.g+.19*(1.-fw));
  float wet141=clamp(.70*fw+.30*(1.-patch141),0.,1.);
  vec3 leafGrass141=landSample*vec3(${alpine141?".85,.93,.80":iberia141?".79,1.06,.75":".71,1.15,.76"});
  vec3 realMineral141=mix(clods*vec3(.76,.74,.66),soilDetail*vec3(.72,.66,.54),.51);
  vec3 regional141;
  ${alpine141?`
   // Alpine rain-washed mineral material, occasional mossy rock, organic
   // woodland pockets. Keep actual cliff shading as slope grows.
   vec3 mossStone141=rwPhotograph*vec3(1.03,.99,.90);
   vec3 duff141=soilDetail*vec3(.64,.58,.51);
   vec3 green141=mix(leafGrass141,duff141,clamp(.14+.57*canopy141+.13*wet141,0.,.88));
   float talus141=clamp(.48+.38*exposure141+.31*steep+.14*patch141-.18*canopy141,.36,.93);
   regional141=mix(green141,mix(mossStone141,realMineral141,.25+.33*patch141),talus141);
  `:iberia141?`
   // Dry Iberian pasture and sun-bleached stubble retain a warm soil bed.
   // Damp shelter and woody cover lead to richer green, not one beige tone.
   vec3 dryStem141=rwPhotograph*vec3(.76,.70,.58);
   float dry141=clamp(.18+.58*drySite+.22*patch141-.31*canopy141-.14*wet141,0.,.86);
   regional141=mix(leafGrass141,dryStem141,dry141);
   float bare141=clamp(.12+.54*exposure141+.25*patch141-.22*canopy141,0.,.77);
   regional141=mix(regional141,realMineral141,bare141*.69);
  `:`
   // Temperate fields and deciduous leaf litter, with modest mud/exposed
   // soil in sheltered patches. Agricultural crop class remains untouched.
   vec3 litter141=rwPhotograph*vec3(.63,.70,.65);
   float shadeLitter141=clamp(.08+.57*canopy141+.21*wet141+.28*(patch141-.44),.03,.89);
   regional141=mix(leafGrass141,litter141,shadeLitter141);
   regional141=mix(regional141,realMineral141,.34*exposure141*(1.-.48*canopy141));
  `}
  // Natural dust transition close to the current shoulder, without widening
  // the driving surface or repainting its separate material.
  float wornEdge141=(1.-smoothstep(.25,2.75,abs(uv.x)))*(.37+.27*patch141);
  regional141=mix(regional141,realMineral141,wornEdge141);
  regional141*=.88+.18*broad+.12*(grain.g-.5);
  float local141=(1.-smoothstep(85.,165.,d))*smoothstep(.15,1.05,abs(uv.x))*(1.-smoothstep(.70,.98,steep));
  c=mix(c,regional141,local141*${alpine141?".72":iberia141?".52":".48"}*(1.-protected141));
  phMaterialRoughness=mix(phMaterialRoughness,mix(.92,.77,wet141),local141*.63*(1.-protected141));
  `:""}
'''
    tail=s.rindex("\n `;\n}");s=s[:tail]+new+s[tail:]
    src=src[:i]+s+src[j:]
    src=once(src,'terrainMaterial(k,!!stage?.fullWrc,stage?.rallyId||"",!!stage?.landCoverV136)','terrainMaterial(k,!!stage?.fullWrc,stage?.rallyId||"",!!stage?.landCoverV136,stage?.id||"")')
    return src

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.write_text(patch(a.input.read_text()),encoding='utf-8')
