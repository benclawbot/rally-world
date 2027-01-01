from pathlib import Path
import sys
p=Path(sys.argv[1])/'dist/rally.js';s=p.read_text();here=Path(__file__).parent
m=(here/'photogram-v124.js').read_text()
for k in ('verts','idx','tex'):m=m.replace('__'+k.upper()+'__',(here/(k+'.b64')).read_text())
needle='const ambientBirdsV124=rallyAmbientBirdsV124(t,h,e["course.json"]);';assert s.count(needle)==1;s=s.replace(needle,m+'\nconst photoAnchorV124=rallyPhotoAnchorV124(t,h,e["course.json"],textureUnit("grit"),wildlifeGritV124);\n'+needle)
needle='ambientBirdsV124(x);';assert s.count(needle)==2;s=s.replace(needle,'photoAnchorV124(x);'+needle)
p.write_text(s)
