"""Reproduce V104 from immutable V103 runtime and deterministic mask bake.
Only existing visual material masks/shader computations are changed."""
from pathlib import Path
import argparse,base64,hashlib,re
ROOT=Path(__file__).resolve().parents[2]; D=ROOT/'dist'
BASE='40c2d6e1f2497cbad8dadb302d7355454ef1597dd7541c846b01ab8b6efbe247'
arg=argparse.ArgumentParser()
arg.add_argument('facies',type=Path)
arg.add_argument('--input',type=Path,default=D/('rally-'+BASE[:16]+'.js'))
arg.add_argument('--candidate',type=Path)
a=arg.parse_args()
raw=a.input.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE,'unexpected baseline'
s=raw.decode()
def swap(old,new):
 global s
 assert s.count(old)==1,(old[:120],s.count(old))
 s=s.replace(old,new,1)
m=re.search(r'worldFaciesEncodedV65="([A-Za-z0-9+/=]+)"',s)
assert m and hashlib.sha256(base64.b64decode(m[1])).hexdigest()=='3d9164a298267f8c9be1eaa38ace33c8fa58ae401bd4f57edb7209fdb8f92bb7'
f=a.facies.read_bytes();assert len(f)==505*287*2
swap(m[1],base64.b64encode(f).decode())
# WORLD existing facies/slopes/scan samples and no extra texture sampling.
swap(' turf*=1.+cavityG*organ*.44*nearDetail;',''' // RW104 mineral-weathering: expose irregular, mineral-rich rock within existing
 // bare off-road slope facies. Damp mineral seams track the baked runoff.
 float rw104Rock=facies*barren*smoothstep(.12,.72,steep);
 float rw104Drain=rw104Rock*smoothstep(.30,.72,pFlow)*(.28+.72*moisture);
 vec3 rw104Lith=mix(vec3(.79,.83,.78),vec3(1.13,1.045,.92),smoothstep(.22,.78,.53*mineral+.47*mass));
 turf*=mix(vec3(1.),rw104Lith,rw104Rock*.76);
 turf*=1.-.18*rw104Drain;
 turf*=1.+cavityG*organ*.44*nearDetail;''')
swap(' earth=mix(earth,beds,canyonShare*(.16+.83*escarp));',''' // RW104 erosion-exposed sedimentary facies. Existing nonperiodic bed and
 // actual slope, not a painted repeating stripe. Reveal iron-rich and lighter
 // mineral bands with short weathered seams only on dominant exposed rock.
 float rw104Outcrop=facies*escarp*clamp(.32+.66*pRock,0.,1.);
 float rw104Beds=smoothstep(.27,.73,bed+.22*(landPatch-.5));
 vec3 rw104Oxide=mix(vec3(.64,.55,.49),vec3(1.15,1.08,.93),rw104Beds);
 beds*=mix(vec3(1.),rw104Oxide,rw104Outcrop*.89);
 float rw104Rill=smoothstep(.28,.79,pFlow)*wash*(.30+.70*escarp);
 beds*=1.-.16*facies*rw104Rill;
 earth=mix(earth,beds,canyonShare*(.16+.83*escarp));''')
swap('  earth=mix(earth,lag,facies*.22*faciesRock*(1.-dune));','''  earth=mix(earth,lag,facies*.22*faciesRock*(1.-dune));
  // Runoff exposes stony material; sediment fans brighten where the
  // hydraulic bake deposits sediment. Fade both into existing road protection.
  float rw104Fan=smoothstep(.28,.66,pDepos)*(1.-steep)*(.35+.65*wash);
  earth=mix(earth,fan*vec3(1.04,.98,.89),facies*.28*rw104Fan);
  earth=mix(earth,lag*vec3(.70,.66,.61),facies*.38*rw104Rill);
''')
swap(' winter=mix(winter,mix(stone*vec3(.88,.932,1.01),shingle*vec3(.88,.93,1.02),.27),rock);',''' // Actual wind-scoured and erosion-exposed rock has distinct
 // grey slate / mineral staining. This is restricted to exposed off-road
 // slope patches, with continuous snowy shoulders.
 float rw104Shelf=facies*rock*smoothstep(.17,.73,steep)*smoothstep(.20,.73,pRock);
 vec3 rw104AlpRock=mix(stone*vec3(.88,.932,1.01),shingle*vec3(.88,.93,1.02),.27);
 rw104AlpRock*=mix(vec3(1.),mix(vec3(.76,.80,.82),vec3(1.13,1.06,.92),smoothstep(.28,.72,landPatch)),rw104Shelf*.80);
 winter=mix(winter,rw104AlpRock,rock);
 winter*=1.-.12*rw104Shelf*smoothstep(.28,.75,pFlow);''')
# WRC chooses a near-wall projection without new atlas reads; fade at ties.
swap('   vec2 phFace=vec2(dot(P.xy,vec2(.859,.512)),P.z)*vec2(.095,.115)+.19*gr.rb;','''   vec2 phFace=vec2(dot(P.xy,vec2(.859,.512)),P.z)*vec2(.095,.115)+.19*gr.rb;
   // RW104 slope-aware physical mapping of the existing cliff scan.
   // Use its stable dominant wall projection, fade at diagonal ties.
   float rw104Axis=abs(n.x)-abs(n.y);
   vec2 rw104Wall=vec2(rw104Axis>0.?P.y:P.x,P.z)*vec2(.095,.115)+.19*gr.rb;
   float rw104Bank=faciesBank*smoothstep(.26,.75,steep)*smoothstep(.06,.30,abs(rw104Axis));
   phFace=mix(phFace,rw104Wall,rw104Bank);''')
swap('   c*=1.+(phRock.g-.5)*phRockCover*.61;\n   if(passKind==0&&d<100.)n=houseRelief(n,P,phFace,phRock.rgb,.28*phRockCover);','''   c*=1.+(phRock.g-.5)*phRockCover*.61;
   // Existing scans supply close mineral grain; original climate supplies
   // palette. Better contrast only inside naturally exposed steep banks.
   float rw104Exposed=faciesBank*smoothstep(.22,.68,steep)*exposedSite;
   float rw104Patch=smoothstep(.25,.75,.55*facPatch+.45*gr.g);
   c*=mix(vec3(1.),mix(vec3(.76,.79,.78),vec3(1.11,1.06,.96),rw104Patch),rw104Exposed*.77);
   c*=1.-.14*rw104Exposed*washSite;
   if(passKind==0&&d<100.)n=houseRelief(n,P,phFace,phRock.rgb,(.28+.20*rw104Exposed)*phRockCover);''')
data=s.encode(); digest=hashlib.sha256(data).hexdigest(); entry='rally-'+digest[:16]+'.js'
if a.candidate:
 a.candidate.write_bytes(data)
else:
 html=D/'index.html'; h=html.read_text(); old='rally-'+BASE[:16]+'.js'
 if '<title>Rally World V103 ' in h:
  assert h.count(old)==1
  h=h.replace(old,entry).replace('<title>Rally World V103 ','<title>Rally World V104 ')
 else: assert '<title>Rally World V104 ' in h and h.count(entry)==1
 (D/entry).write_bytes(data);(D/'rally.js').write_bytes(data);html.write_text(h)
print(entry,digest)
