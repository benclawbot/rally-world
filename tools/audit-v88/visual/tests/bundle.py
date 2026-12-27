from pathlib import Path
import zipfile,json,os
R=Path(__file__).resolve().parents[1];p=R/'V88-visual-correctness-evidence.zip';m=json.loads((R/'deliverable/native-comparison.json').read_text());ids={x['scene'] for x in m};print('paired comparisons',len(m),'unique',len(ids));
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for f in (R/'deliverable').glob('*'): z.write(f,f.name)
 for f in sorted((R/'tests').glob('*')):z.write(f,'tests/'+f.name)
 for f in sorted((R/'repro').glob('*')):z.write(f,'repro/'+f.name)
 for f in sorted((R/'frames').glob('*-tree-0000.png')):z.write(f,'native/'+f.name)
 for f in sorted((R/'frames').glob('*-shader-evidence.json')):z.write(f,'shader-probes/'+f.name)
 for f in sorted((R/'frames').glob('*-native.json')):z.write(f,'native-stats/'+f.name)
with zipfile.ZipFile(p) as z:assert z.testzip() is None;print('verified ZIP',p.stat().st_size,len(z.namelist()))
