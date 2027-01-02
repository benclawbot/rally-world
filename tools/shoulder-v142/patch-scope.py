"""V142: opt in ONLY explicitly named native-verified non-snow WRC stages.
Leaves exact V141 helper and mountain call untouched; new scope's wrapper
never raises any shoulder vertex, preventing new pavement occlusion.
Usage: patch-scope.py input.js output.js stage-id [stage-id ...]"""
from pathlib import Path
import sys,json
src,dst=map(Path,sys.argv[1:3]);ids=sys.argv[3:]
assert ids and all(x.startswith(('portugal-','germany-','spain-','wales-','finland-','estonia-')) for x in ids)
s=src.read_text()
anchor=' const foldRepair=foldRepairV141(rows,terrain,base,mountain&&kind!=="swe");'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
 // V142 opt-in list from the locked native hairpin audit, not a map-wide
 // automatic change. The existing V141 fold mask still limits the edits to
 // actual folded inner strips. New routes may only LOWER shoulder geometry:
 // for each unchanged XY/triangle, its upper surface cannot move onto
 // previously exposed asphalt/gravel. Original mountain behavior is exact.
 const scopedFoldV142=!foldRepair&&kind!=="swe"&&'''+json.dumps(ids,separators=(',',':'))+'''.includes(stage.id)?foldRepairV141(rows,terrain,base,true):null;
 const editFoldV142=scopedFoldV142?{edit(v,i){
  const z=v[i+2],changed=scopedFoldV142.edit(v,i);
  if(changed)v[i+2]=Math.min(z,v[i+2]);
  return changed;
 }}:foldRepair;''')
old='  if(foldRepair)for(let k=nr*12;k<geo.length;k+=12)foldRepair.edit(geo,k);'
assert s.count(old)==1
s=s.replace(old,'  if(editFoldV142)for(let k=nr*12;k<geo.length;k+=12)editFoldV142.edit(geo,k);')
dst.write_text(s)
