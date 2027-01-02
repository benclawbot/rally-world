"""Extend selected genuine visual DSM sidecars; compatible with V139.
Usage: python patch-glo30-v140.py INPUT_RUNTIME OUTPUT_RUNTIME INPUT_WORKER OUTPUT_WORKER.
Nine new stages only; all others maintain V139 or 80m fallback. No physics edits.
"""
from pathlib import Path
import sys
src,dst,base,out=map(Path,sys.argv[1:]);r=src.read_text();old=base.read_text();b=old
def rep(s,a,z):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,z)
# Adaptive subdivision is also useful on the nine selected measured rugged
# routes outside Monte Carlo/Corsica. Already gated on actual valid fine DSM.
b=rep(b,'if(terrain.highRes&&mountain){','if(terrain.highRes){')
r=rep(r,old,b)
r=rep(r,"const finer=(stage.rallyId==='monte-carlo'||stage.rallyId==='corsica')?sidecarV137(stage,'assets/full-wrc-v139/manifest.json','WorldDEM-30 visual elevation'):null;","""const additionalFineV140=['portugal-ss03','portugal-ss02','portugal-ss10','portugal-ss08','spain-ss15','spain-ss14','germany-ss02','germany-ss16','wales-ss12'].includes(stage.id);
  const finer=(stage.rallyId==='monte-carlo'||stage.rallyId==='corsica')?sidecarV137(stage,'assets/full-wrc-v139/manifest.json','WorldDEM-30 visual elevation'):additionalFineV140?sidecarV137(stage,'assets/full-wrc-v140/manifest.json','WorldDEM-30 regional visual elevation'):null;""")
r=rep(r,"const glo30Visual=full&&(it.rallyId==='monte-carlo'||it.rallyId==='corsica');","const glo30Extension=full&&['portugal-ss03','portugal-ss02','portugal-ss10','portugal-ss08','spain-ss15','spain-ss14','germany-ss02','germany-ss16','wales-ss12'].includes(it.id);\n  const glo30Visual=full&&(it.rallyId==='monte-carlo'||it.rallyId==='corsica'||glo30Extension);")
r=rep(r,'Full license: assets/full-wrc-v139/ATTRIBUTION.txt','Full license: assets/full-wrc-v"+(glo30Extension?"140":"139")+"/ATTRIBUTION.txt')
r=r.replace('full-wrc-stage-worker-v139.js','full-wrc-stage-worker-v140.js')
dst.write_text(r,newline='\n');out.write_text(b,newline='\n');print('V140 nine-stage DSM routing and adaptive mesh generated')
