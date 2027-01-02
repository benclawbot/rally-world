"""Apply V136 region-specific scenery and clean HUD to V135 runtime.
Run from the work directory with builder.js and builder-baseline.js next to this file.
"""
from pathlib import Path
import sys
src=Path(sys.argv[1] if len(sys.argv)>1 else 'baseline.js')
dst=Path(sys.argv[2] if len(sys.argv)>2 else 'rally-v136-candidate.js')
r=src.read_text();here=Path(__file__).parent
old=(here/'builder-baseline.js').read_text();b=(here/'builder.js').read_text()
assert r.count(old)==1
r=r.replace(old,b).replace('full-wrc-stage-worker-v135.js','full-wrc-stage-worker-v136.js')
def rep(a,c):
 global r
 if a.startswith('terrainStage'):
  st=r.index('function terrainMaterial(');end=r.index('function foliageColour(',st)
  f=r[st:end];assert f.count(a)==1,(a,f.count(a))
  r=r[:st]+f.replace(a,c)+r[end:]
 else:
  assert r.count(a)==1,(a[:70],r.count(a))
  r=r.replace(a,c)
rep('function terrainMaterial(k,fullWrc=false){','''function terrainMaterial(k,fullWrc=false,region="",mappedCover=false){
 const alpineDry=fullWrc&&k!=="alp"&&(region==="monte-carlo"||region==="corsica");
 const terrainKey=alpineDry?"sar":k;''')
rep("terrainStageBaseV129[k]","terrainStageBaseV129[terrainKey]")
for i in range(3):rep("terrainStageChoicesV129[k]["+str(i)+"]","terrainStageChoicesV129[terrainKey]["+str(i)+"]")
rep('const turf={\n  fir:', 'const turf=alpineDry?[[.115,.153,.075],[.35,.302,.166]]:{\n  fir:')
rep('const dirt={fin:', 'const dirt=alpineDry?[.466,.417,.342]:{fin:')
rep('  // V135 long-stage distance material:', '''  ${alpineDry?`
  // Exposed winter mountain mineral layers, never a generic green pasture.
  float strata136=smoothstep(.28,.70,.53*rwAtlasRock+.33*steep+.14*gr.b);
  vec3 paleStone136=rwPhotograph*vec3(.98,.96,.9)*(.87+.18*mineral);
  vec3 coldDuff136=mix(vec3(.177,.125,.077),vec3(.38,.32,.205),soilLum);
  c=mix(c,coldDuff136,.34*(1.-strata136)*faciesBank);
  c=mix(c,paleStone136,.78*faciesBank*strata136*${mappedCover?"(1.-.72*clamp(C.r,0.,1.))":"1."});
  `:""}
  // V135 long-stage distance material:''')
rep('terrainMaterial(k,!!stage?.fullWrc)','terrainMaterial(k,!!stage?.fullWrc,stage?.rallyId||"",!!stage?.landCoverV136)')
rep('function trackside(k){','function trackside(k,region=""){')
rep('  ${k==="ger"?`\n  // Native range block:', '  ${k==="ger"&&region!=="monte-carlo"&&region!=="corsica"?`\n  // Native range block:')
rep('${trackside(k)}','${trackside(k,stage?.rallyId||"")}')
rep('float field=rw135Noise(q/210.)*.68+rw135Noise(q/74.+vec2(9.,-4.))*.32;','float field=rw135Noise(q/320.)*.68+rw135Noise(q/109.+vec2(9.,-4.))*.32;')
rep('float canopyPatchV135=smoothstep(.31,.66,field);','float canopyPatchV135=${mappedCover?"1.-clamp(C.r,0.,1.)":"smoothstep(.31,.66,field)"};')
rep('  // Preserve individual leaf edges, mineral clusters and clumps at the near', '''  ${mappedCover&&k!=="swe"?`
   float mappedCanopy136=clamp(C.r,0.,1.)*faciesBank;
   vec3 forestBed136=mix(vec3(.095,.075,.040),vec3(.245,.205,.112),soilLum)*(.78+.39*detailLum);
   c=mix(c,forestBed136,mappedCanopy136*.58*(1.-steep*.85));
  `:""}
  // Preserve individual leaf edges, mineral clusters and clumps at the near''')
rep("""  let assets;
  if(typeof Worker==='function'&&typeof location!=='undefined'){""",'''  try{
   const path='assets/full-wrc-v136/manifest.json';rallyBootV85.seen(path);
   const response=await fetch(path,{signal:AbortSignal.timeout(8000)});if(response.ok){const list=await response.json(),item=list[stage.id];
    if(item?.path&&item?.sha256){payload.landCover=JSON.parse(new TextDecoder().decode(await unpack(await bytes(item.path,item.sha256))));}
   }
  }catch(error){console.warn('Land-cover classification unavailable:',error.message);}
  let assets;
  if(typeof Worker==='function'&&typeof location!=='undefined'){''')
rep('q/8.5+vec2(5.,21.)','q/13.5+vec2(5.,21.)')
rep('q/20.+vec2(-8.,6.)','q/37.+vec2(-8.,6.)')
rep('vec3 forest=cover*(.58+.68*crowns);','vec3 forest=cover*(.77+.35*crowns);')
rep('float rocky=smoothstep(.30,.75,.58*steep+.34*rwAtlasRock+.15*(field-.5));','float rocky=smoothstep(.30,.75,.58*steep+.34*rwAtlasRock+.15*(field-.5)+${alpineDry?".22":".0"})*${mappedCover?"(1.-.80*clamp(C.r,0.,1.))":"1."};')
rep('c=mix(c,mix(forest,exposedRock,rocky),rw135far*.92);','''c=mix(c,mix(forest,exposedRock,rocky),rw135far*.92);
   ${mappedCover?`
   // Mapped distant lakes are decorative surfaces; physical/route data unchanged.
   float mappedWater136=smoothstep(.48,.82,-C.r)*smoothstep(22.,55.,abs(uv.x))*(1.-smoothstep(.14,.46,steep));
   vec3 lake136=mix(vec3(.085,.165,.194),vec3(.19,.31,.35),.35+.65*crown2);
   c=mix(c,lake136,mappedWater136*.96);
   phMaterialWeight=max(phMaterialWeight,mappedWater136*.85);
   phMaterialRoughness=mix(phMaterialRoughness,.24,mappedWater136*.80);
   `:""}''')
start=r.index("function updateHUD(car,force=false){")
end=r.index("\n return {compounds",start)
r=r[:start]+'''function updateHUD(car,force=false){
  if(typeof document==='undefined')return;
  const e=document.getElementById('comp-hud');if(e)e.hidden=true;
 }'''+r[end:]
dst.write_text(r,newline='\n')
print('candidate',len(r),len(b))
