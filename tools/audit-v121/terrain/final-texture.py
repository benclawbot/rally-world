from pathlib import Path
import sys
OLD='float shade=(.83+.25*lambert)*(.88+.12*shoulder);'
NEW="""// World-anchored coarse forest/rock facies: a single continuous
        // broad noise octave on estimated distant surface coordinates (not
        // screen space or a repeated angular pattern). Directional contrast
        // is deliberately low to suppress crest-selector columns.
        vec3 faciesP=vec3(eye.xy+normalize(r.xy)*d,eye.z+height*d);
        float facies=rwNoise(faciesP*vec3(.004,.004,.009));
        float shade=(.90+.08*lambert)*(.90+.10*shoulder)*(.77+.40*smoothstep(.12,.88,facies));"""
def apply(s):
 assert s.count(OLD)==1;s=s.replace(OLD,NEW)
 return s
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:]);dst.write_text(apply(src.read_text()))
