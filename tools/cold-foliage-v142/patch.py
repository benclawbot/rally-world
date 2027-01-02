"""Cold tree material correction using same licensed atlas and exact geometry.
One existing material sample retained, no extra draw/texture units.
"""
import sys
from pathlib import Path
FAR_OLD='if(naturalFrost>.5){float sf=textureLod(grit,P.xy*.31+P.z*.083,1.).g;float f=smoothstep(.12,.49,dot(c,vec3(.26,.60,.14))+.17*max(n.z,0.)+.20*(sf-.5));c=mix(c,vec3(.76,.82,.88)*(.90+.17*sf),f*.77);}'
FAR_NEW='if(naturalFrost>.5){float sf=textureLod(grit,P.xy*.31+P.z*.083,1.).g;float rwNeedle=smoothstep(.008,.070,m.g-max(m.r,m.b));float rwCap=smoothstep(.28,.66,sf+.105*max(n.z,0.));c=mix(c,vec3(.76,.82,.88)*(.90+.17*sf),rwNeedle*rwCap*.68);}'
# Main source's proc leaf decorator substitutes the old legacy frost.
NEAR_REPLACE_OLD="replace('f*.77);','f*(procFrost(tag)?.44:.77));')"
NEAR_REPLACE_NEW="replace('f*.77);','f*(procFrost(tag)?.0:.77));')"
NEAR_OLD='if(procFrost(tag)){float grain=textureLod(grit,P.xy*.37+P.z*.095,1.).g;float top=smoothstep(.25,.79,max(n.z,0.)+.23*(grain-.50));float snowPatch=smoothstep(.31,.72,grain);c=mix(c,vec3(.80,.85,.90)*(.88+.16*grain),top*snowPatch*.58);}'
NEAR_NEW='if(procFrost(tag)){float grain=textureLod(grit,P.xy*.31+P.z*.083,1.).g;float top=smoothstep(.15,.80,max(n.z,0.)+.13*(grain-.50));float snowPatch=smoothstep(.28,.66,grain+.105*max(n.z,0.));float rwNeedle=smoothstep(.008,.070,c.g-max(c.r,c.b));c=mix(c,vec3(.76,.82,.88)*(.90+.17*grain),top*snowPatch*rwNeedle*.68);}'
def patch(s):
 for a,b in [(FAR_OLD,FAR_NEW),(NEAR_REPLACE_OLD,NEAR_REPLACE_NEW),(NEAR_OLD,NEAR_NEW)]:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 return s
def replay(s):
 for a,b in [(FAR_OLD,FAR_NEW),('f*(procFrost(tag)?.44:.77));','f*(procFrost(tag)?.0:.77));'),(NEAR_OLD,NEAR_NEW)]:
  s=s.replace(a,b)
 return s
if __name__=='__main__':
 inp,out=map(Path,sys.argv[1:]);out.write_text(patch(inp.read_text()))
