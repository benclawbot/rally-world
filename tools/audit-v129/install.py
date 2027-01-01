from pathlib import Path
import json,sys,re
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);manifest=json.loads(Path(sys.argv[3]).read_text())
s=src.read_text()
def rep(a,b,n=1):
 global s
 q=s.count(a)
 if q!=n:raise ValueError((a[:100],q,n))
 s=s.replace(a,b)
means=',\n'.join('vec3('+','.join(f'{x:.6f}' for x in e['mean'])+')' for e in manifest['materials'])
helper="""/* RALLY_TERRAIN_ATLAS_V129: bounded, shared sixteen-chart CC0 diffuse atlas.
   UVs are in physical world metres; no camera-seeded or per-vertex random.
   The original groundMap slot is retained and unresolved scan frequencies
   fade to each chart's measured colour mean, not adjacent charts. */
const terrainAtlasGLSLV129=`
const vec3 rwTerrainMeansV129[16]=vec3[16](
"""+means+"""
);
vec3 rwTerrainMeanV129(int tile){return rwTerrainMeansV129[clamp(tile,0,15)];}
float rwTerrainScaleV129(int tile){
 if(tile==8)return .055;
 if(tile==9)return .025;
 if(tile==11)return .095;
 return tile==6||tile==14?.43:.38;
}
vec2 rwTerrainUVV129(vec2 p,int tile){
 vec2 cell=vec2(float(tile%4),float(tile/4));
 return cell*.25+vec2(.00390625)+fract(p)*.2421875;
}
vec3 rwVarietyGroundV129(vec2 p,int tile){
 vec2 gx=dFdx(p),gy=dFdy(p);
 float f=max(length(gx),length(gy));
 vec3 mean=rwTerrainMeanV129(tile);
 if(f>=.34)return mean;
 float k=min(1.,.023/max(f,.001));
 return mix(textureGrad(groundMap,rwTerrainUVV129(p,tile),gx*.2421875*k,gy*.2421875*k).rgb,
            mean,smoothstep(.10,.34,f));
}
vec3 rwVarietyBounceV129(vec2 p,int tile){
 return textureLod(groundMap,rwTerrainUVV129(p,tile),3.).rgb;
}
`;
const terrainStageBaseV129={fir:1,fin:0,por:0,sar:15,alp:2,swe:3,ger:0,wal:0};
const terrainStageChoicesV129={fir:[6,14,7],fin:[4,5,6],por:[4,5,10],sar:[10,8,9],alp:[9,7,13],swe:[12,13,9],ger:[4,5,6],wal:[4,6,8]};
"""
rep('function roadShader(k){',helper+'\nfunction roadShader(k){')
# All WRC and World maps use the same once-loaded atlas. Older versions may retain old paths.
rep('groundMap:"openworld/world-macro-ground-v110.webp"', 'groundMap:"openworld/terrain-variety-v129.webp"',2)
rep('...(!stage?.world&&["fin","por","wal","ger"].includes(k)?{groundMap:"openworld/terrain-variety-v129.webp"}:{})','groundMap:"openworld/terrain-variety-v129.webp"')
# Existing road spill sample uses the same measured leaf chart (not the full atlas wrapping).
rep('vec3 leaves=texture(groundMap,P.xy*.468).rgb;','vec3 leaves=rwVarietyGroundV129(P.xy*.468,1);')
# Inject the same helper into every shader which declares groundMap; functions defined prior to main.
rep('uniform sampler2D mirrorTex,asphalt,grit,soil,shingleMap,roadScan,groundMap;${','uniform sampler2D mirrorTex,asphalt,grit,soil,shingleMap,roadScan,groundMap;\n${terrainAtlasGLSLV129}\n${')
rep('uniform sampler2D forestMap,vergeMap,grit,trees,groundMap;','uniform sampler2D forestMap,vergeMap,grit,trees,groundMap;\n${terrainAtlasGLSLV129}')
rep('uniform sampler2D groundMap,shingleMap,rockMap,peopleMap;','uniform sampler2D groundMap,shingleMap,rockMap,peopleMap;\n${terrainAtlasGLSLV129}')
# All stage bounces retain one texture fetch and use the selected stage chart.
old='textureLod(groundMap,${k==="fin"||k==="por"||k==="wal"||k==="ger"?"vec2(.5,0.)+(vec2(8.)+fract(P.xy*.12)*(float(textureSize(groundMap,0).x)*.5-16.))/float(textureSize(groundMap,0).x)":"P.xy*.12"},3.).rgb'
rep(old,'rwVarietyBounceV129(P.xy*.12,${terrainStageBaseV129[k]})',2)
# Earlier WorldLightingPerfV64 replacement must continue to preserve forest scan bounce.
# World emits a fully-qualified chart and inherits the already-injected helper.
rep("src=src.replaceAll('textureLod(groundMap,P.xy*.12,3.).rgb','textureLod(groundMap,vec2(.5,0.)+(vec2(8.)+fract(P.xy*.12)*(float(textureSize(groundMap,0).x)*.5-16.))/float(textureSize(groundMap,0).x),3.).rgb');",
"src=src.replace(/rwVarietyBounceV129\\(P\\.xy\\*\\.12,\\d+\\)/g,'rwVarietyBounceV129(P.xy*.12,1)');")
# Replace WRC first two groundMap taps; material choices use world-fixed terrain/facies,
# and exactly the previous two scan taps. Confidence fades to baseline at facies boundaries.
a=s.index('  ${k==="fin"||k==="por"||k==="wal"||k==="ger"?`',s.index('function terrainMaterial(k)'))
b=s.index('  vec3 soilDetail=',a)
s=s[:a]+"""  vec3 gr=texture(grit,P.xy*.046).rgb;
  vec3 clods=texture(shingleMap,P.xy*.369+.069*gr.rg).rgb;
  vec3 grain=texture(grit,P.xy*1.36).rgb;
  vec2 diagonal=mat2(.782,.623,-.623,.782)*P.xy;
  vec2 rwGroundP=diagonal*.117;
  vec3 landSample=rwVarietyGroundV129(rwGroundP,${terrainStageBaseV129[k]});
  float rwAtlasMoist=C.g>1.5?clamp(C.g-2.,0.,1.):gr.g;
  float rwAtlasRock=C.b>1.5?clamp(C.b-2.,0.,1.):.32;
  float rwAtlasSlope=1.-smoothstep(.48,.93,abs(n.z));
  float rwAtlasFacies=clamp(.46*gr.r+.22*gr.g+.22*(1.-rwAtlasMoist)+.13*rwAtlasRock+.15*rwAtlasSlope,0.,.999);
  int rwAtlasTile=rwAtlasFacies<.37?${terrainStageChoicesV129[k][0]}:rwAtlasFacies<.61?${terrainStageChoicesV129[k][1]}:${terrainStageChoicesV129[k][2]};
  float rwAtlasCert=smoothstep(.014,.09,min(abs(rwAtlasFacies-.37),abs(rwAtlasFacies-.61)));
  vec3 rwPhotograph=rwVarietyGroundV129(diagonal*rwTerrainScaleV129(rwAtlasTile)+.116*gr.rb,rwAtlasTile);
  vec3 detail=mix(landSample,rwPhotograph,rwAtlasCert);
""" +s[b:]
# Real colour contrast on WRC seasonal banks; fade to original macro at transition ties,
# road shader untouched apart from Fir leaf-edge spill sampling.
rep('  // POLYHAVEN_STAGE_TERRAIN_V63: additional measured detail only on',
'''  // Eleven additional actual diffuse scans: preserve climate lighting and existing
  // PBR normals, vary the physical substrate with measured colour and texture.
  if(d<180.){
   vec3 rwPhotoMean=rwTerrainMeanV129(rwAtlasTile);
   float rwPhotoAmount=rwAtlasCert*(.28+.28*faciesBank)*(1.-smoothstep(38.,180.,d));
   vec3 rwPhotoRatio=clamp(rwPhotograph/max(vec3(.075),rwPhotoMean),vec3(.47),vec3(1.63));
   c*=mix(vec3(1.),rwPhotoRatio,rwPhotoAmount);
  }
  // POLYHAVEN_STAGE_TERRAIN_V63: additional measured detail only on''')
# Existing World macro helper delegates to same bounded chart function.
a=s.index('vec3 rwNaturalGround(vec2 p,int tile){')
b=s.index('\n}\n',a)+3
s=s[:a]+'''vec3 rwNaturalGround(vec2 p,int tile){return rwVarietyGroundV129(p,tile);}'''+s[b:]
# World varied texture slots replace/reuse existing taps, preserving normal+roughness layers.
rep('vec3 stone=rwNaturalGround(landCross*(q+warp*18.)*.052+phase,2);',
'''vec3 stone=rwNaturalGround(landCross*(q+warp*18.)*.052+phase,2);
 // Steep, sheltered soil-bearing slopes expose actual mossy rock, while
 // bare high ridges and hot canyon walls reveal the surveyed rocky terrain.
 if(slope>.28&&span<1.40){
  float rwLitho=smoothstep(.28,.80,.55*dryRidge+.24*steep+.21*landPatch);
  int rwStoneTile=rwLitho>.51?9:7;
  float rwStoneCert=smoothstep(.015,.15,abs(rwLitho-.51));
  vec2 rwStoneUV=vec2(dot(q,vec2(.859,.512)),P.z)*rwTerrainScaleV129(rwStoneTile)+phase*.31;
  stone=mix(stone,rwNaturalGround(rwStoneUV,rwStoneTile),rwStoneCert*smoothstep(.28,.60,slope)*(1.-smoothstep(.5,1.4,span))*.86);
 }''')
rep('vec3 detail=worldScan(diagonal*.49+phase,6);','''float rwGrassChoice=clamp(.64*dryRidge+.21*ecoMeadow+.15*tuft,0.,1.);
 int rwGrassTile=rwGrassChoice>.51?5:4;
 float rwGrassCert=smoothstep(.014,.13,abs(rwGrassChoice-.51));
 vec3 detail=mix(field,rwNaturalGround(diagonal*rwTerrainScaleV129(rwGrassTile)+phase,rwGrassTile),rwGrassCert);''')
rep('vec3 leaves=rwNaturalGround(landCross*q*.32+phase*.62,1);','''float rwLitterChoice=smoothstep(.22,.75,.53*moisture+.25*forest+.22*hummock);
 int rwLitterTile=rwLitterChoice>.48?6:14;
 float rwLitterCert=smoothstep(.018,.13,abs(rwLitterChoice-.48));
 vec3 leaves=rwNaturalGround(landCross*q*.32+phase*.62,rwLitterTile);
 leaves=mix(rwTerrainMeanV129(1),leaves,rwLitterCert);''')
rep('grass=mix(grass,measured,.68);','''grass=mix(grass,measured,.68);
 // New grass photographs: patchy straw and turf structure at a metre scale,
 // retaining broad regional vegetation colour and the existing PBR normals.
 vec3 rwGrassMean=rwTerrainMeanV129(rwGrassTile);
 vec3 rwGrassRatio=clamp(detail/max(vec3(.075),rwGrassMean),vec3(.46),vec3(1.65));
 grass=mix(grass,grass*rwGrassRatio,.43*rwGrassCert*(.30+.70*nearDetail));''')
rep('vec3 earth=mix(vec3(.31,.257,.194),shingle*vec3(.94,.88,.81),.54)*(.76+.46*pebble);',
'''vec3 earth=mix(vec3(.31,.257,.194),shingle*vec3(.94,.88,.81),.54)*(.76+.46*pebble);
 // Earth and dry-grass photographs show through the turf; retain normal and height paths.
 float rwSoilCover=smoothstep(.10,.48,soil)*(1.-smoothstep(.82,2.2,span));
 // Reuse the existing measured turf/dry-soil detail tap. Do not add
 // another texture sample on the terrain's busiest shader.
 earth=mix(earth,detail*vec3(.82,.80,.75),rwSoilCover*.48);
 float rwLivingMeadow=smoothstep(.29,.68,.44*moisture+.31*hummock+.25*landPatch)*(1.-.62*thin);
 grass*=mix(vec3(1.),vec3(.83,1.09,.89),rwLivingMeadow*.73);
''')
rep('vec3 reg=worldScan(q*.236+phase*.6,8);','vec3 reg=rwNaturalGround(q*.236+phase*.6,15);')
rep('vec3 fan=mix(shingle*vec3(1.10,.98,.81),reg*vec3(.80,.89,1.02),.32);',
'''vec3 fan=mix(shingle*vec3(1.10,.98,.81),reg*vec3(.80,.89,1.02),.32);
 if(span<1.80){
  float rwDeposit=clamp(.55*pDepos+.30*wash+.15*moisture,0.,1.);
  int rwDryTile=rwDeposit>.50?11:10;
  float rwDryCert=smoothstep(.015,.13,abs(rwDeposit-.50));
  vec3 rwDry=rwNaturalGround(landCross*q*rwTerrainScaleV129(rwDryTile)+phase,rwDryTile);
  fan=mix(fan,rwDry*vec3(1.06,.99,.88),.68*rwDryCert*(1.-smoothstep(.65,1.8,span)));
 }''')
rep('vec3 blanket=rwNaturalGround(landCross*(q+warp*22.)*.052+phase*.43,3),bits=worldScan(diagonal*.94+phase,5);',
'''vec3 blanket=rwNaturalGround(landCross*(q+warp*22.)*.025+phase*.43,3),bits=worldScan(diagonal*.94+phase,5);''')
rep('float photoSnow=landLuma(phSnow.rgb);','''float photoSnow=landLuma(phSnow.rgb);
 if(span<1.2){
  float rwSnowSite=clamp(.59*settle+.21*windward+.20*lee,0.,1.);
  int rwSnowTile=rwSnowSite>.48?12:13;
  vec3 rwSnowDetail=rwNaturalGround(landCross*q*.39+phase*.35,rwSnowTile);
  float rwSnowLum=landLuma(rwSnowDetail);
  photoSnow=mix(photoSnow,rwSnowLum,.62*smoothstep(.018,.13,abs(rwSnowSite-.48))*(1.-smoothstep(.2,1.2,span)));
 }''')
# Main load priority: keep terrain atlas in ground phase without changing source cache semantics.
rep('/world-macro-ground|leaves_forest_ground|dry_ground_rocks|snow_03/','/terrain-variety|world-macro-ground|leaves_forest_ground|dry_ground_rocks|snow_03/')
# Add exact cache generation new version via index; no runtime controls changed.
dst.write_text(s)
