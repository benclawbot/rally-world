#!/usr/bin/env python3
"""Fit Rally World's paved microfeatures to the actual pixel footprint. Composable with the water pass.
No dependency or external art. Usage: python3 apply-asphalt.py INPUT_RUNTIME OUTPUT_RUNTIME."""
from pathlib import Path
import argparse
BAND = '''
// RW_ASPHALT_COVERAGE_102. Integrate the physical band over this pixel,
// so a far-away 4 cm seal occupies a fraction of the pixel instead of
// growing to a full-width dark line. The narrow width floor is artist softness.
float rwPaveBand102(float offset,float halfWidth,float pixelWidth){
 float w=max(.00001,pixelWidth),h=.5*w,a=abs(offset);
 return clamp((min(halfWidth,a+h)-max(-halfWidth,a-h))/w,0.,1.);
}
'''
def replacements():
 pairs=[]
 def R(a,b):
  pairs.append((a,b))
 # The included helper compiles away in every non-paved WRC program.
 R('uniform sampler2D mirrorTex,asphalt,grit,soil,shingleMap,roadScan,groundMap;', 'uniform sampler2D mirrorTex,asphalt,grit,soil,shingleMap,roadScan,groundMap;'+ '${(k==="fir"||k==="ger"||k==="alp"||k==="por")?`'+BAND+'`:""}')
 # These two width tests were making the far-away fissure artificially fat.
 R('float lineW=clamp(footprintM*1.23,.002,.11);\n float crack=1.-smoothstep(.010,.025+.70*lineW,abs(trunk));\n crack=max(crack,(1.-smoothstep(.005,.014+.60*lineW,abs(leg)))*smoothstep(.49,.78,rough.b));',
 '''float lineW=max(.015,max(abs(mdx.x),abs(mdy.x))+.26*footprintM);
 float crack=rwPaveBand102(trunk,.0175,lineW);
 crack=max(crack,rwPaveBand102(leg,.0095,max(.009,lineW))*smoothstep(.49,.78,rough.b));''')
 # Germany is continuous asphalt, not concrete slabs. Sparse, irregular repairs
 # using the existing road scans; no interval bands, joints, or hash grid.
 R('c*=mix(.95,1.045,wearPatch)*(1.-.105*resurfaced);','''c*=mix(.95,1.045,wearPatch)*(1.-.105*resurfaced);
  float sealPath=p.x+1.28-1.97*(large.b-.5)-.43*(rough.g-.5)-.14*path;
  float sealWidth=max(.028,max(abs(mdx.x),abs(mdy.x))+.23*footprintM);
  float agedSeal=rwPaveBand102(sealPath,.027,sealWidth)*smoothstep(.54,.69,.69*large.g+.31*rough.b)*(1.-.89*resurfaced)*visibleBeds;
  c*=1.-.24*agedSeal;''')
 # Road-scan normals already mip; sign-changing normal detail should fade at
 # grazing angles in particular. A two-scale footprint leaves meso form intact.
 R('vec2 bump=(scan.rb-.5)*(.77+.23*visibleStone)+coarseNormal*(.34+.56*visibleStone*drySolid);','''vec2 bump=(scan.rb-.5)*(.77+.23*visibleStone)+coarseNormal*(.34+.56*visibleStone*drySolid);${k==="fir"||k==="ger"||k==="alp"||k==="por"?`
 float pavedShare=${k==="por"?"black*(1.-deposits)":k==="alp"?"1.-crust":k==="fir"?"1.-spill":"1."};
 vec2 resolvedBump=(scan.rb-.5)*(.19+.81*visibleStone)+coarseNormal*(.24+.66*visibleBeds*drySolid);
 bump=mix(bump,resolvedBump,clamp(pavedShare,0.,1.));`:""}''')
 # Shared by High/Ultra and the integrated-GPU Open World shader.
 R('vec3 worldScan(vec2 p,int tile){return worldScan4(p,tile).rgb;}', 'vec3 worldScan(vec2 p,int tile){return worldScan4(p,tile).rgb;}'+BAND)
 R('float crack=(1.-smoothstep(.004,.012+unit*.9,abs(crackWave)))*smoothstep(.57,.82,variation)*meso;', 'float crack=rwPaveBand102(crackWave,.008,max(.008,unit))*smoothstep(.57,.82,variation)*meso*apron;')
 # Keep the near footprint on broad resurfacing and rubber. Only micro-scale
 # detail is attenuated, and only the corresponding frequency band.
 R('float aaSeal=max(.0028,fwidth(fault)),fh=abs(fault-.516);\n float seam=(1.-smoothstep(.0028,.006+aaSeal,fh))*','float aaSeal=max(.0032,fwidth(fault));\n float seam=rwPaveBand102(fault-.516,.0044,aaSeal)*')
 R('float fines=clamp((scan.g-.47)*.52+(chips.g-.48)*.25,-.15,.20);\n c*=1.+fines*(.55+.45*micro)*(1.-.74*fresh)*(1.-.32*polished);',
 '''float fines=clamp((scan.g-.47)*.52*(.14+.86*micro)+(chips.g-.48)*.25*(.34+.66*meso),-.15,.20);
 c*=1.+fines*(1.-.74*fresh)*(1.-.32*polished);''')
 R('float beds=(1.-smoothstep(.12,.66,abs(centre-.79)))*apron;', '''float rubberWidth=max(.54,unit*laneHalf);
 float beds=rwPaveBand102(centre-.79,.39,rubberWidth)*apron;''')
 # Approximate only resolved, weather-dependent age details on the cheap path.
 # No extra shader samples even on the lowest integrated-GPU setting. All new
 # transfer terms are multiplied by exposed asphalt excluding shoulders/aprons.
 R('float grain=mix(chip,asphaltGrain,asphalt);\n float wearMask=texture(grit,q*.021).g;', '''float grain=mix(chip,asphaltGrain,asphalt);
 float wearMask=texture(grit,q*.021).g;
 float rwSpan102=max(length(dFdx(q)),length(dFdy(q)));
 float rwPaved102=asphalt*(1.-snow)*float(tag<=56)*step(0.,C.r);
 float rwNear102=1.-smoothstep(.029,.15,rwSpan102);
 float rwMeso102=1.-smoothstep(.085,.33,rwSpan102);
 aggregate=mix(aggregate,mix(.5,aggregate,.21+.79*rwNear102),rwPaved102);''')
 R('float wander=.19*(wearMask-.5)+.055*(chip-.5); float tyre=abs(abs(across+wander)-.49*scale); c*=1.-(1.-smoothstep(.18,.60+aa,tyre))*.035*step(0.,C.r); if(tag>=57){', '''float wander=.19*(wearMask-.5)+.055*(chip-.5); float tyre=abs(abs(across+wander)-.49*scale); c*=1.-(1.-smoothstep(.18,.60+aa,tyre))*.035*step(0.,C.r);
 if(rwPaved102>.002){
  // Break up two real wheel contact paths per lane rather than painting a permanent skid.
  float sweep=abs(abs(across)-.5*scale-.36*(wearMask-.5)-.06*(chip-.5))-.79;
  float polish=rwPaveBand102(sweep,.249,max(.31,aa))*(.29+.71*smoothstep(.34,.69,wearMask));
  // Sparse, finite tar repairs use only already-sampled data. Aprons stay clear.
  float mend=across+scale*.37-2.14*(wearMask-.5)-.20*(chip-.5);
  float keep=smoothstep(.52,.68,.78*wearMask+.22*asphaltGrain);
  float seal=rwPaveBand102(mend,.033,max(.029,aa+.14*rwSpan102))*keep*rwMeso102;
  c*=1.-rwPaved102*(.088*polish+.22*seal);
 }
 if(tag>=57){''')
 return pairs
def patch(s):
 for a,b in replacements():
  count=s.count(a)
  if count!=1: raise ValueError(f"asphalt anchor: expected 1, got {count}: {a[:125]!r}")
  s=s.replace(a,b)
 return s
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args();inp=Path(a.input);out=Path(a.output);out.write_text(patch(inp.read_text()))
