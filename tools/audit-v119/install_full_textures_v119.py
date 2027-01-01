#!/usr/bin/env python3
"""Generate the exact marked V119 runtime patch against root's current bundle.
Only touches asset decoder, Low texture selection, and atlas coordinate math."""
from pathlib import Path
import hashlib,json,sys
own=Path(__file__).resolve().parents[2]
dst=own/'dist/assets/full-v119';rows=json.loads((own/'docs/audit-v119/full-delivery-manifest.json').read_text())
chunk=dst/'chunks';chunk.mkdir(exist_ok=True)
for row in rows:
 p=dst/Path(row['file']).name;raw=p.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==row['sha256']
 row['parts']=[]
 for i in range(0,len(raw),5_000_000):
  b=raw[i:i+5_000_000];name=f'{p.name}.part-{i//5_000_000:03d}';(chunk/name).write_bytes(b)
  row['parts'].append({'file':'full-v119/chunks/'+name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(own/'docs/audit-v119/full-delivery-manifest.json').write_text(json.dumps(rows,indent=2)+'\n')
maps={}
old={'worn_asphalt':'worn_asphalt-b3806a37d4c7cd.jpg','gravel_road':'gravel_road-3876f62cee93e7.jpg','gravelly_sand':'gravelly_sand-76adbb7f6c2122.jpg','rocky_trail_02':'rocky_trail_02-9ccf4592ef94ac.jpg','snow_04':'snow_04-8961135a63822c.jpg','brown_mud_rocks_01':'brown_mud_rocks_01-c45abe0b8ceddc.jpg','leaves_forest_ground':'leaves_forest_ground-93e26a4cdb258c.webp','dry_ground_rocks':'dry_ground_rocks-93b2e436351d10.webp','snow_03':'snow_03-32f93f1a0835c1.webp','mossy_rock':'stone-6a65085fccd80e.webp','rock_ground_02':'shingle-3f5f5cf461f030.webp'}
for row in rows:
 if isinstance(row['source'],str):key='scenery/'+old[row['source']]
 elif row['file'].endswith('macro-ground-1k.webp'):key='openworld/world-macro-ground-v110.webp'
 else:key='openworld/world-surfaces-cc0-v66.webp'
 maps[key]={k:row[k] for k in ['file','sha256','size','bytes','parts']}
p=Path(sys.argv[1]) if len(sys.argv)>1 else own/'dist/rally.js';s=p.read_text()
if 'FULL_TEXTURE_V119_BEGIN' in s:raise RuntimeError('Already applied')
module=(own/'tools/audit-v119/full-texture-runtime-v119.js').read_text().replace('/*V119_MANIFEST*/',json.dumps(maps,separators=(',',':')))
oldlow='function lowTextureEntryV69(r){return globalThis.GraphicsSettings?.level?.()===0?lowTextureTierV69[r]||null:null;}'
assert oldlow in s;s=s.replace(oldlow,module+'\nfunction lowTextureEntryV69(r){return lowSelectionV119()?lowTextureTierV69[r]||null:null;}',1)
anchor='try {let a=await kl(n,RallyStage.sedan,boot);'
assert anchor in s;s=s.replace(anchor,'try {let a=await tryFullTextureV119(n,boot)||await kl(n,RallyStage.sedan,boot);',1)
a='async function Vs(r,residentCourseV95=null,boot=null){'
assert a in s;s=s.replace(a,a+'\n beginFullTexturePhaseV119(boot);',1)
a='const visual=[...new Set(Object.values(RallyStage.maps(world?{...selected,world:true}:selected)))];'
assert a in s;s=s.replace(a,a[:-1]+'.sort((a,b)=>fullTexturePriorityV119(a)-fullTexturePriorityV119(b));',1)
a='(globalThis.GraphicsSettings?.level?.()===0&&small&&!selected)'
assert a in s;s=s.replace(a,'(lowSelectionV119()&&small&&!selected)',1)
# GLSL keeps the same roadScan sampler and all physical UV repeats. Atlas
# size indicates which verified decoded asset the renderer actually uploaded.
world=next(r for r in rows if 'tiles' in r)
cases='\n'.join('  case %d:return vec3(%d.,%d.,%d.);'%(i,*v) for i,v in enumerate(world['tiles']))
a='vec4 worldScan4(vec2 p,int tile){\n vec2 cell=vec2(float(tile%6),float(tile/6)),atlas=vec2(3072.,2560.);\n vec2 span=vec2(496.)/atlas,q=(cell*512.+8.+fract(p)*496.)/atlas;'
b='''// FULL_TEXTURE_V119_ATLAS: only the five near-road charts gain texels;
 // all other source PBR charts retain their original exact pixels.
vec3 worldScanChartV119(int tile){
 switch(tile){
'''+cases+'''
 default:return vec3(8.,8.,496.);
 }
}
vec4 worldScan4(vec2 p,int tile){
 vec2 cell=vec2(float(tile%6),float(tile/6)),atlas=vec2(textureSize(roadScan,0));
 vec3 chart=atlas.x>4000.?worldScanChartV119(tile):vec3(cell*512.+8.,496.);
 vec2 span=vec2(chart.z)/atlas,q=(chart.xy+fract(p)*chart.z)/atlas;'''
assert a in s;s=s.replace(a,b,1)
# Exact periodic chart coordinates for old 1024 and new 2080 macro atlases.
a='vec2 q=(cell*512.+8.+fract(p)*496.)/1024.;'
b='vec2 atlasSize=vec2(textureSize(groundMap,0));float spanPx=atlasSize.x*.5-16.;\n vec2 q=(cell*atlasSize.x*.5+8.+fract(p)*spanPx)/atlasSize;'
assert a in s;s=s.replace(a,b,1)
a='gx*(496./1024.)*k,gy*(496./1024.)*k'
assert a in s;s=s.replace(a,'gx*(spanPx/atlasSize.x)*k,gy*(spanPx/atlasSize.x)*k',1)
# Four WRC stages use same macro atlas; normalize by actual texture dimensions.
a='(vec2(8.)+fract(rwGroundP)*496.)/1024.,dFdx(rwGroundP)*(.484375),dFdy(rwGroundP)*(.484375)'
b='(vec2(8.)+fract(rwGroundP)*(float(textureSize(groundMap,0).x)*.5-16.))/float(textureSize(groundMap,0).x),dFdx(rwGroundP)*(.5-16./float(textureSize(groundMap,0).x)),dFdy(rwGroundP)*(.5-16./float(textureSize(groundMap,0).x))'
assert a in s;s=s.replace(a,b,1)
a='(vec2(520.,8.)+fract(rwDetailP)*496.)/1024.,dFdx(rwDetailP)*(.484375),dFdy(rwDetailP)*(.484375)'
b='vec2(.5,0.)+(vec2(8.)+fract(rwDetailP)*(float(textureSize(groundMap,0).x)*.5-16.))/float(textureSize(groundMap,0).x),dFdx(rwDetailP)*(.5-16./float(textureSize(groundMap,0).x)),dFdy(rwDetailP)*(.5-16./float(textureSize(groundMap,0).x))'
assert a in s;s=s.replace(a,b,1)
a='(vec2(520.,8.)+fract(P.xy*.12)*496.)/1024.'
b='vec2(.5,0.)+(vec2(8.)+fract(P.xy*.12)*(float(textureSize(groundMap,0).x)*.5-16.))/float(textureSize(groundMap,0).x)'
assert s.count(a)>=2;s=s.replace(a,b)
p.write_text(s);print('Runtime patched',p,'maps',len(maps),'chunk files',sum(len(r['parts']) for r in rows))
