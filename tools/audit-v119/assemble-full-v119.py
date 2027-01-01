"""Offline reconstruct the exact HQ assets from committed repo-safe chunks."""
from pathlib import Path
import hashlib,json,os
root=Path(__file__).resolve().parents[2];assets=root/'dist/assets';man=root/'docs/audit-v119/full-delivery-manifest.json'
def sha(b):return hashlib.sha256(b).hexdigest()
for row in json.loads(man.read_text()):
 raw=bytearray()
 for p in row['parts']:
  b=(assets/p['file']).read_bytes()
  assert len(b)==p['bytes'] and sha(b)==p['sha256'],p
  raw.extend(b)
 assert len(raw)==row['bytes'] and sha(raw)==row['sha256'],row['file']
 dest=assets/row['file'];tmp=dest.with_suffix('.tmp')
 if not dest.exists() or sha(dest.read_bytes())!=row['sha256']:
  tmp.write_bytes(raw);os.replace(tmp,dest)
 print(row['file'],len(raw),row['size'])
