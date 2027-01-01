"""Integrate the route archive into the existing runtime; leave legacy packs intact."""
from pathlib import Path
import sys,json,gzip,re,hashlib,shutil
import numpy as np
root=Path(__file__).resolve().parents[2];d=root/'dist';tools=Path(__file__).parent
data=Path(sys.argv[1]);base=Path(sys.argv[2]);out=Path(sys.argv[3])
src=base.read_text()
original=json.loads(re.search(r'const catalogue=(\[.*?\]);\n const fir=',src,re.S)[1]);by={x['typ']:x for x in original}
manifest=json.loads((data/'full-wrc-rallies.json').read_text())
dest=d/'assets/full-wrc-v132';dest.mkdir(parents=True,exist_ok=True)
def packed(name,content):
 blob=gzip.compress(content,compresslevel=8,mtime=0);p=dest/name;p.write_bytes(blob);return 'assets/full-wrc-v132/'+name,hashlib.sha256(blob).hexdigest()
houses=np.load(root/'tools/stages/house-models.npz')
house_names={'fin':'finland_yellow_farm','swe':'sweden_red_stuga','por':'portugal_minho_farm','alp':'alpine_chalet','ger':'german_half_timber','wal':'welsh_stone_cottage','sar':'sardinia_stazzo'}
house_assets={k:packed(f'house-{k}.raw.gz',houses[v].astype('<f4').tobytes()) for k,v in house_names.items()}
items=[]
for rally in manifest['rallies']:
 for st in rally['stages']:
  rid=rally['id'];id=st['id'];path=data/st['routeFile'];p=json.loads(path.read_text());assert id==p['id'];sfc=st['surface'].lower()
  if rid=='monte-carlo':typ='alp' if st.get('ss',1)<=2 else 'ger'
  elif rid in ('finland','estonia'):typ='fin'
  elif rid=='sweden':typ='swe'
  elif rid=='portugal':typ='por'
  elif rid in ('spain','catalonia'):typ='ger' if any(x in sfc for x in ('asphalt','tarmac')) and 'gravel' not in sfc else 'por'
  elif rid in ('corsica','france','germany'):typ='ger'
  elif rid=='wales':typ='wal'
  else:typ={'alpine':'alp','snow':'swe','forest':'fin','mediterranean':'por'}.get(rally.get('biome'),'ger' if 'asphalt' in sfc else 'fin')
  template=by[typ];pack,sha=packed(id+'.json.gz',json.dumps(p,separators=(',',':'),ensure_ascii=False).encode())
  palette=template['palette'];grip=template['grip']
  if typ=='ger':grip=.94
  if typ=='wal':grip=.70
  if rid in ('corsica','france') or (rid=='spain' and typ=='ger'):palette=by['por']['palette'];palette=[by['ger']['palette'][0],*palette[1:]]
  surface={'asphalt':'Tarmac','gravel':'Gravel','snow':'Snow / ice','mixed':'Mixed surface'}.get(sfc,st['surface'].title())
  rain=typ=='wal'; condition={'alp':'Night / alpine','ger':'Daylight','fin':'Forest daylight','wal':'Wet / overcast','por':'Dry daylight','swe':'Winter daylight','sar':'Dry daylight'}[typ]
  pts=p['points'];length=round(p['lengthKm']*1000);xy=[[q[0],q[1]] for q in pts[::max(1,len(pts)//300)]];xy.append(pts[-1][:2]);lo=[min(q[k] for q in xy)for k in (0,1)];hi=[max(q[k]for q in xy)for k in (0,1)];sc=min(102/max(1,hi[0]-lo[0]),47/max(1,hi[1]-lo[1]));pathstr=' '.join(f'{60+(x-(lo[0]+hi[0])/2)*sc:.2f},{29-(y-(lo[1]+hi[1])/2)*sc:.2f}' for x,y in xy)
  profile=st.get('profile') or [pts[round(i*(len(pts)-1)/120)][2] for i in range(121)]
  if isinstance(profile[0],list):profile=[q[-1] for q in profile]
  house,hsha=house_assets['alp' if rid=='monte-carlo' else 'por' if rid in ('corsica','france','spain') else typ]
  items.append(dict(id=id,name=st['name'],country=rally['country'],event=rally['name'],rallyId=rid,rallyName=rally['name'],rallyYear=rally['year'],ss=st.get('ss'),repeatSs=st.get('repeatSs'),length=length,lengthKm=p['lengthKm'],officialLengthKm=st.get('officialLengthKm'),typ=typ,surface=surface,condition=condition,grip=grip,rain=rain,palette=palette,zones=[],marks=[],preview=0,width=3.3 if typ=='alp' else 3.45 if typ=='ger' else 3.25,summary='Full route reconstructed from the archived rally itinerary. Scenery and road cross-section are illustrative.',fullWrc=True,fullPack=pack,fullSha=sha,houseFile=house,houseSha=hsha,path=pathstr,profile=profile,elevationSource=p['elevationSource'],routeSource=p['routeSource'],maxGapM=st['maxGapM'],sourceVertices=st['sourceVertices'],reconstruction=st['reconstruction']))
assert len(items)==(int(sys.argv[4]) if len(sys.argv)>4 else 80) and len({s['id']for s in items})==len(items)
def replace(a,b):
 global src
 assert src.count(a)==1,(a[:80],src.count(a));src=src.replace(a,b)
replace('var RallyStage=(()=>{',(tools/'builder.js').read_text()+'\n'+(tools/'runtime.js').read_text()+'\nvar RallyStage=(()=>{')
replace('const all=[fir,...catalogue], files=', 'const fullRalliesV132='+json.dumps(items,separators=(',',':'),ensure_ascii=False)+';\n const all=[fir,...catalogue,...fullRalliesV132], files=')
replace('async function fetchPack(stage){','async function fetchPack(stage){\n  if(stage.fullWrc)return RallyFullWRCV132.fetchStage(stage);')
replace('function prepareBackdrop(a){\n if(a["course.json"]?.world)return;', '''function prepareBackdrop(a){
 if(a["course.json"]?.fullWrc){
  const c=a["course.json"];RallyBarriers.prepare(a);RallyBarriers.finishTerrain(c);
  cineSceneAssets.set(c,Object.fromEntries(["grove.raw","grove.json","forest.json","plants.json"].map(k=>[k,a[k]])));return;
 }
 if(a["course.json"]?.world)return;''')
replace('return stage?.world?RallyWorldLightingV63.maps(selectedMaps):selectedMaps;', 'if(stage?.fullWrc)selectedMaps.skyMap="openworld/world-skylight-five-v63.png";return stage?.world?RallyWorldLightingV63.maps(selectedMaps):selectedMaps;')
replace('E=RallyStage.shade(x,E,e["course.json"]?.stage);','E=RallyStage.shade(x,E,e["course.json"]?.stage);E=RallyFullWRCV132.sky(E,e["course.json"]?.stage);')
replace('function groundCover(assets,groups){','function groundCover(assets,groups){\n if(assets["course.json"]?.fullWrc)return new Float32Array(0);')
replace('if(next.t>last||boundary||car.done)this.append(next);','if(this.course.fullWrc&&!boundary&&!car.done&&next.t-last<1/30-1e-6)return;\n  if(next.t>last||boundary||car.done)this.append(next);')
# Include the selected route and geometry worker in verified offline bundles.
replace('||/^world-geometry-worker-[\\da-f]+\\.js$/.test(p)', '||p==="full-wrc-stage-worker-v132.js"||/^world-geometry-worker-[\\da-f]+\\.js$/.test(p)')
replace('else{const voice=url("assets/pace-notes-v1/pace-voice-538d408466876a15.ogg");','else{if(RallyStage.active().fullWrc){const worker=url("full-wrc-stage-worker-v132.js");if(worker)shared=Array.from(new Set([...shared,worker]));}const voice=url("assets/pace-notes-v1/pace-voice-538d408466876a15.ogg");')
replace('function wrcSurfaceBufferV65(raw,stage){','function wrcSurfaceBufferV65(raw,stage){\n if(stage?.fullWrc)return raw;')
replace('program=course&&!course.world?RallyPaceDataV92.stages[id]:null;','program=course&&!course.world?(course.fullWrc?RallyFullWRCV132.notes(course):RallyPaceDataV92.stages[id]):null;')
# For new stage, GPU pages are restricted by spatial distance: near terrain
# and tree geometry stay present, out-of-corridor ahead scenery is already resident.
# Existing multi-draw behavior and physics unchanged.
out.write_text(src)
shutil.copy2(tools/'builder.js',d/'full-wrc-stage-worker-v132.js')
(dest/'manifest.json').write_text(json.dumps({'version':132,'rallies':len(manifest['rallies']),'stages':items,'sources':manifest['sources']},separators=(',',':'),ensure_ascii=False))
print(len(items),round(sum(x['length'] for x in items)/1000,2),'km, payload',sum(x.stat().st_size for x in dest.iterdir()))
