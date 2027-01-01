"""Verify the manifest matching the actual shipped entry, not an old build recipe."""
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parents[2];dist=root/'dist';fingerprint=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)"', (dist/'index.html').read_text()).group(1)
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(dist/fingerprint)==sha(dist/'rally.js') and sha(dist/fingerprint).startswith(fingerprint[6:-3])
ledgers=[(p,json.loads(p.read_text())) for p in (root/'docs').glob('audit-v*/static-manifest.json')]
matching=[(p,m) for p,m in ledgers if m.get('entry')==fingerprint];assert matching,f'no static ledger for {fingerprint}'
p,m=matching[-1];assert m['entrySHA256']==sha(dist/fingerprint)
for item in m['entries']:
 f=dist/item['path'];assert f.is_file() and f.stat().st_size==item['bytes'] and sha(f)==item['sha256'],item['path']
assert m['estimatedTarBytes']<256*1024*1024
print(f'PASS {fingerprint}: {len(m["entries"])} exact release assets, {m["headroom"]} bytes package headroom.')
