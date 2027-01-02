from pathlib import Path
import sys,re,hashlib,shutil
h=Path(__file__).resolve().parent;base=Path(sys.argv[1]);out=Path(sys.argv[2]);wnew=sys.argv[3] if len(sys.argv)>3 else 'full-wrc-stage-worker-v147.js'
d=out/'dist';d.mkdir(parents=True,exist_ok=True);s=(base/'dist/rally.js').read_text()
old=re.search(r"new URL\('(full-wrc-stage-worker-v[^']+\.js)',location.href\)",s)[1]
def rep(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b)
def patch(s):
 anchor=' const earth=new Float32Array(floats);ofs=0;for(const p of parts){earth.set(p,ofs);ofs+=p.length;}'
 s=rep(s,anchor,anchor+'\n'+(h/'ftw-colour-v147.js').read_text())
 return rep(s,'refinedDSMCells:fineOuter.size,...(canopyStatsV143?','refinedDSMCells:fineOuter.size,...(ftwStatsV147?{ftwStatsV147}:{}),...(canopyStatsV143?')
w=patch((base/'dist'/old).read_text());s=patch(s).replace(old,wnew)
# Existing stage and source fetch code unchanged except scoped optional asset.
horizon=',horizon' if 'osmRegional,horizon]);' in s else ''
horizonResult=',_horizonV144' if horizon else ''
s=rep(s,'  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm,canopy,osmRegional'+horizon+']);',"""  const ftwFields=stage.id==='finland-ss02'?sidecarV137(stage,'assets/full-wrc-v147-ftw/manifest.json','Declared agricultural field boundaries'):null;
  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm,canopy,osmRegional"""+horizon+""",ftwFields]);""")
s=rep(s,'osmVineyardV143,canopyV143,osmRegionalV145]=results.map','osmVineyardV143,canopyV143,osmRegionalV145'+horizonResult+',ftwFieldsV147]=results.map')
s=rep(s,'  let assets;\n  if(typeof Worker===\'function\'','  if(ftwFieldsV147)payload.ftwFieldsV147=ftwFieldsV147;\n  let assets;\n  if(typeof Worker===\'function\'')
# A stage-specific existing terrain material clause, no new program/sampler.
anchor='  ${corsica140?`\n   // RW_CORSICA_BANK_V140: photo leaf litter and dry grass, coherent substrate.'
s=rep(s,anchor,(h/'ftw-material-v147.js').read_text()+'\n'+anchor)
(d/'rally.js').write_text(s);(d/wnew).write_text(w)
for f in (base/'dist').iterdir():
 if f.name in ['rally.js',wnew,'index.html','assets']:continue
 if not (d/f.name).exists():(d/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
(d/'assets').mkdir(exist_ok=True)
for f in (base/'dist/assets').iterdir():
 if f.name=='full-wrc-v147-ftw':continue
 if not (d/'assets'/f.name).exists():(d/'assets'/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
shutil.copytree(h/'assets/full-wrc-v147-ftw',d/'assets/full-wrc-v147-ftw',dirs_exist_ok=True)
html=(base/'dist/index.html').read_text();html=rep(html,'Oittila canopy: Meta / WRI CC BY 4.0</a></small>','Oittila canopy: Meta / WRI CC BY 4.0</a> · <a href="assets/full-wrc-v147-ftw/ATTRIBUTION.txt" target="_blank" rel="noopener" style="color:inherit">Finnish crop fields: Finnish Food Authority / FTW (CC BY 4.0)</a></small>')
(d/'index.html').write_text(html)
print(hashlib.sha256((d/'rally.js').read_bytes()).hexdigest(),hashlib.sha256((d/wnew).read_bytes()).hexdigest())
