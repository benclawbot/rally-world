"""Reproduce V102 from the V101 immutable entry using four fail-closed editing steps."""
from pathlib import Path
import hashlib,tempfile,subprocess
ROOT=Path(__file__).resolve().parents[2];DIST=ROOT/'dist';TOOLS=Path(__file__).parent
BASE='e8f096ff53d451954535d3d9537e0cabc61b635b0040e5dac6485baced33d7ec'
old=DIST/('rally-'+BASE[:16]+'.js')
assert hashlib.sha256(old.read_bytes()).hexdigest()==BASE
with tempfile.TemporaryDirectory() as td:
 p=old
 for i,script in enumerate(['tarmac/apply-asphalt.py','warmup/apply.py','governor/patch_governor.py','water/apply-water.py']):
  q=Path(td)/f'{i}.js'
  subprocess.run(['python3',str(TOOLS/script),str(p),str(q)],check=True)
  p=q
 data=p.read_bytes()
digest=hashlib.sha256(data).hexdigest();entry='rally-'+digest[:16]+'.js'
html=DIST/'index.html';text=html.read_text()
if entry not in text:
 assert text.count(old.name)==1 and '<title>Rally World V101 ' in text
 text=text.replace(old.name,entry).replace('<title>Rally World V101 ','<title>Rally World V102 ')
else:assert text.count(entry)==1 and '<title>Rally World V102 ' in text
assert (DIST/'rally.js').read_bytes() in (old.read_bytes(),data)
(DIST/entry).write_bytes(data);(DIST/'rally.js').write_bytes(data);html.write_text(text)
print(entry,digest)
