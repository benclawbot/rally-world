import json,sys
from pathlib import Path
for name in sys.argv[1:]:
 p=Path(name)
 j=json.loads(p.read_text());n=0
 with open(p.with_suffix('.bin'),'ab') as f:
  for row in j['commands']:
   if row[0] in ('texImage3D','texSubImage3D') and isinstance(row[-1],dict) and 'b' not in row[-1]:
    d=row[-1]; data=bytes(d[str(i)] for i in range(len(d)));row[-1]={'b':f.tell(),'n':len(data)};f.write(data);n+=1
 p.write_text(json.dumps(j,separators=(',',':')))
 print(name,n)
