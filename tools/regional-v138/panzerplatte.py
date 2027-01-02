#!/usr/bin/env python3
"""ADAC-documented concrete slab surface on Panzerplatte routes only.
Uses existing CC0 packed concrete scan, same sampler/draw path, no physical route changes.
The precise slab locations and mixed-surface extents are illustrative.
"""
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:3]);s=a.read_text()
def rep(x,y):
 global s
 assert s.count(x)==1,(x[:150],s.count(x));s=s.replace(x,y)
rep('if(stage?.fullWrc)selectedMaps.skyMap="openworld/world-skylight-five-v63.png";','''if(stage?.fullWrc)selectedMaps.skyMap="openworld/world-skylight-five-v63.png";
  if(stage&&["germany-ss12","germany-ss13","panzerplatte"].includes(stage.id))selectedMaps.roadScan="scenery/gravel_concrete_02-66e536756ea077.jpg";''')
rep('function roadShader(k){','''function roadShader(k,stage=null){
 const panzer=k==="ger"&&!!stage&&["germany-ss12","germany-ss13","panzerplatte"].includes(stage.id);''')
rep('if(program==="Asphalt")return roadShader(k);','if(program==="Asphalt")return roadShader(k,stage);')
# Stage-specific road daylight and mirror approximation; preserve legacy.
u=s.index('function roadShader(k,stage=null)');v=s.index('function ',u+30)
# First nested function is GLSL text (not JS function), so choose the unique
# road shader's sceneryLight interpolation within its template.
target='${sceneryLight(k)}'
i=s.index(target,u)
s=s[:i]+'${sceneryLight(k,!!stage?.fullWrc)}'+s[i+len(target):]
rep('ger:[.292,.303,.312],swe:[.84,.885,.92]', 'ger:panzer?[.48,.475,.452]:stage?.fullWrc&&stage.rallyId==="corsica"?[.359,.355,.337]:stage?.fullWrc&&stage.rallyId==="spain"?[.328,.324,.305]:[.292,.303,.312],swe:[.84,.885,.92]')

rep('const scale={fin:.418,por:.369,sar:.428,ger:.392,swe:.295,wal:.58,alp:.41,fir:.52}[k];','const scale=panzer?.43:{fin:.418,por:.369,sar:.428,ger:.392,swe:.295,wal:.58,alp:.41,fir:.52}[k];')
rep(' ger:`\n  // Continuous weathered bitumen',''' ger:panzer?`
  // RW_PANZERPLATTE_V138: the actual 2019 event's predominant rough concrete
  // slabs plus occasional patched asphalt. The packed concrete scan uses
  // R/B normal and G albedo/AO, at metre-correct scale.
  float region=sin(p.y*.018+.45*sin(p.y*.0047+2.1))*.5+.5;
  float brokenRegion=smoothstep(.21,.43,.76*region+.24*large.r);
  float slabConcrete=.48+.52*brokenRegion;
  float lane=step(0.,p.x);
  // Stable lane-specific long joints, lightly staggered transverse joints,
  // subtle edge spalls. Integrated pixel footprint prevents distant shimmer.
  float shifted=p.y+.78*lane+.090*sin(p.y*.29)+.034*(rough.r-.5);
  float slabIndex=floor(shifted/5.65);
  float seamY=abs(mod(shifted+2.825,5.65)-2.825);
  float seamX=abs(p.x+.045*(rough.g-.5));
  float seamW=max(.018,max(abs(mdx.y),abs(mdy.y))+.12*footprintM);
  float joint=rwPaveBand102(seamY,.038+.025*(rough.b-.5),seamW);
  float longJoint=rwPaveBand102(seamX,.032,max(.018,max(abs(mdx.x),abs(mdy.x))+.10*footprintM));
  float slabTone=fract(sin(slabIndex*17.327+lane*7.719)*42758.5453);
  vec3 cement=vec3(.55,.542,.514)*(.86+.30*scan.g+.15*chips.g+.18*(slabTone-.5));
  vec3 binder=c*(.54+.12*variation);
  c=mix(binder,cement,slabConcrete*.92);
  float seal=max(joint,longJoint*.78)*slabConcrete;
  float spall=max(0.,1.-smoothstep(.026,.082+.047*rough.r,seamY))*smoothstep(.51,.78,chips.g)*slabConcrete*(1.-seal);
  c=mix(c,vec3(.305,.287,.252)*(.76+.24*rough.b),seal*.82);
  c*=1.-.15*spall-.09*swept*slabConcrete;
  float shoulder=smoothstep(.75,1.025,edge+.09*(rough.g-.5));
  c=mix(c,chippings*vec3(.62,.59,.55),shoulder*.31);
  water=.00;
  smoothFilm=.05;
 `:`
  // Continuous weathered bitumen''')
b.write_text(s)
