from pathlib import Path
import sys,re,hashlib,shutil
h=Path(__file__).resolve().parent;base=Path(sys.argv[1]);out=Path(sys.argv[2]);wnew=sys.argv[3] if len(sys.argv)>3 else 'full-wrc-stage-worker-v145.js'
d=out/'dist';d.mkdir(parents=True,exist_ok=True);s=(base/'dist/rally.js').read_text()
old=re.search(r"new URL\('(full-wrc-stage-worker-v[^']+\.js)',location.href\)",s)[1]
anchor='  // Non-collidable existing tags only: 34 direction board, 37 reflector,'
def rep(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b)
def patch(s):return rep(s,anchor,(h/'osm-regional-kit-v145.js').read_text()+'\n'+anchor)
w=patch((base/'dist'/old).read_text());s=patch(s).replace(old,wnew)
s=rep(s,' }else if(tag==44){',' }else if(tag==44||tag==49){') # visual-only alias of existing scanned stucco shader
s=rep(s,'  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm,canopy]);',"""  const osmRegional=['germany-ss17','monte-carlo-ss10','spain-ss03','wales-ss13'].includes(stage.id)?sidecarV137(stage,'assets/full-wrc-v145-osm/manifest.json','Mapped regional scenery'):null;
  const results=await Promise.allSettled([route,houses,visuals,cover,finer,osm,canopy,osmRegional]);""")
s=rep(s,'osmVineyardV143,canopyV143]=results.map','osmVineyardV143,canopyV143,osmRegionalV145]=results.map')
s=rep(s,'  let assets;\n  if(typeof Worker===\'function\'','  if(osmRegionalV145)payload.osmRegionalV145=osmRegionalV145;\n  let assets;\n  if(typeof Worker===\'function\'')
(d/'rally.js').write_text(s);(d/wnew).write_text(w)
for f in (base/'dist').iterdir():
 if f.name in ['rally.js',wnew,'index.html','assets']:continue
 if not (d/f.name).exists():(d/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
(d/'assets').mkdir(exist_ok=True)
for f in (base/'dist/assets').iterdir():
 if f.name=='full-wrc-v145-osm':continue
 if not (d/'assets'/f.name).exists():(d/'assets'/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
shutil.copytree(h/'assets/full-wrc-v145-osm',d/'assets/full-wrc-v145-osm',dirs_exist_ok=True)
html=(base/'dist/index.html').read_text();html=rep(html,'<p id="rally-data-note" hidden></p>','<p id="rally-data-note" hidden></p><small style="font-size:10px;color:#bac5c9"><a href="assets/full-wrc-v145-osm/ATTRIBUTION.txt" target="_blank" rel="noopener" style="color:inherit">Mapped regional scenery: © OpenStreetMap contributors (ODbL)</a></small>')
(d/'index.html').write_text(html)
print(hashlib.sha256((d/'rally.js').read_bytes()).hexdigest(),hashlib.sha256((d/wnew).read_bytes()).hexdigest())
