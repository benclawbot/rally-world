"""V142 four accepted optional visual-only GLO30 grids atop V141 (hairpin preserved).
Usage python patch-glo30-v142.py INPUT_RUNTIME OUTPUT_RUNTIME
No worker bytes touched; same V141 worker remains authoritative. No physics edits.
"""
from pathlib import Path
import sys,json
src,dst=map(Path,sys.argv[1:3]);s=src.read_text()
ids=['portugal-ss09', 'germany-ss17', 'spain-ss08', 'spain-ss09']
if len(sys.argv)>3:ids=sys.argv[3:]
js=json.dumps(ids,separators=(',',':'))
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
rep("const finer=(stage.rallyId==='monte-carlo'||stage.rallyId==='corsica')?sidecarV137(stage,'assets/full-wrc-v139/manifest.json','WorldDEM-30 visual elevation'):additionalFineV140?sidecarV137(stage,'assets/full-wrc-v140/manifest.json','WorldDEM-30 regional visual elevation'):null;",
"const additionalFineV142="+js+".includes(stage.id);\n  const finer=(stage.rallyId==='monte-carlo'||stage.rallyId==='corsica')?sidecarV137(stage,'assets/full-wrc-v139/manifest.json','WorldDEM-30 visual elevation'):additionalFineV140?sidecarV137(stage,'assets/full-wrc-v140/manifest.json','WorldDEM-30 regional visual elevation'):additionalFineV142?sidecarV137(stage,'assets/full-wrc-v142/manifest.json','WorldDEM-30 regional visual elevation'):null;")
rep("const glo30Visual=full&&(it.rallyId==='monte-carlo'||it.rallyId==='corsica'||glo30Extension);","const glo30ExtensionV142=full&&"+js+".includes(it.id);\n  const glo30Visual=full&&(it.rallyId==='monte-carlo'||it.rallyId==='corsica'||glo30Extension||glo30ExtensionV142);")
rep('(glo30Extension?"140":"139")','(glo30ExtensionV142?"142":glo30Extension?"140":"139")')
dst.write_text(s,newline='\n')
print('V142 optional visual source routing; no geometry builder/worker byte changes')
