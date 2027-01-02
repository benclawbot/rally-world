"""Build one immutable two-region pack, retaining the exact V141 White Ridge payload.
Old White Ridge asset remains unchanged as safe per-boot fallback."""
import json,hashlib,base64,struct,gzip
from pathlib import Path
p=Path(__file__).resolve().parent
old=p/'heightfield-white-ridge-v141.bin.gz'
white=gzip.decompress(old.read_bytes()); metaN,payloadN=struct.unpack('<II',white[8:16]); oldmeta=json.loads(white[16:16+metaN]); oldpayload=white[16+metaN:]
m1=json.loads((p/'prior-white-ridge-manifest.json').read_text());assert hashlib.sha256(white).hexdigest()==m1['rawSHA256'] and hashlib.sha256(old.read_bytes()).hexdigest()==m1['sha256']
assert len(oldpayload)==payloadN and oldmeta['regions'][0]['id']=='white-ridge'
r=json.loads((p/'heightfield-pilot.json').read_text());m=r['meta'];grid=base64.b64decode(r['deltaB64'],validate=True);far=base64.b64decode(r['farB64'],validate=True)
offset=len(oldpayload);reg={'id':'redstone','ox':m['ox'],'oz':m['oz'],'step':m['step'],'nx':m['nx'],'nz':m['nz'],'deltaOffset':offset,'deltaBytes':len(grid),'farOffset':offset+len(grid),'farCount':len(far)//6}
meta=json.dumps({'version':1,'seed':61,'baseSHA256':m['baseSHA256'],'regions':oldmeta['regions']+[reg]},separators=(',',':')).encode()
payload=oldpayload+grid+far
blob=b'RWHF141\0'+struct.pack('<II',len(meta),len(payload))+meta+payload
assert len(blob)<500000
assert payload[:len(oldpayload)]==oldpayload
gz=gzip.compress(blob,compresslevel=9,mtime=0)
manifest={'path':'assets/world/heightfield-white-ridge-redstone-v142.bin.gz','bytes':len(gz),'sha256':hashlib.sha256(gz).hexdigest(),'rawBytes':len(blob),'rawSHA256':hashlib.sha256(blob).hexdigest(),'baseSHA256':m['baseSHA256']}
(p/'heightfield-white-ridge-redstone-v142.bin.gz').write_bytes(gz)
(p/'manifest.json').write_text(json.dumps(manifest,indent=2))
(p/'pack-proof.json').write_text(json.dumps({'whiteRidgePriorCompressedSHA':m1['sha256'],'whiteRidgePriorRawSHA':m1['rawSHA256'],'whiteRidgeExactPayloadSHA':hashlib.sha256(oldpayload).hexdigest(),'whiteRidgeExactPayloadBytes':len(oldpayload),'whiteRidgeRegionMetadata':oldmeta['regions'][0],'redstoneRegionMetadata':reg,'combinedManifest':manifest,'newRawBytesVsOld':len(blob)-len(white),'newGzipBytesVsOld':len(gz)-old.stat().st_size},indent=2))
print(manifest)
