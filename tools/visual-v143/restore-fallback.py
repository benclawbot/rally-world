"""Reconstruct omitted original Open World atlas from exact repository parts."""
from pathlib import Path
import hashlib,os
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'tools/visual-v143/asset-restore'
dst=ROOT/'dist/assets/openworld/world-surfaces-cc0-v66.webp'
want='5075c914ab5a44ca458593b3af2ebd356df57225f384cc784c0b785f1fff9ea9'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
if dst.exists() and sha(dst)==want: print('Existing atlas verified.');raise SystemExit(0)
parts=[src/f'world-surfaces-cc0-v66.webp.part{i:02d}' for i in range(4)]
tmp=dst.with_suffix('.webp.reconstruct')
with tmp.open('wb') as out:
 for part in parts:out.write(part.read_bytes())
assert tmp.stat().st_size==15022762 and sha(tmp)==want,'Atlas integrity failed'
os.replace(tmp,dst)
print('Reconstructed original atlas, exact SHA256',want)
