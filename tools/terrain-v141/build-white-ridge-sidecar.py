import json,hashlib,gzip,base64,struct
from pathlib import Path
p=Path(__file__).resolve().parent
b=json.loads((p/'heightfield-pilot.json').read_text());m=b['meta']
rawgrid=base64.b64decode(b['deltaB64']);far=base64.b64decode(b['farB64'])
reg={'id':'white-ridge','ox':m['ox'],'oz':m['oz'],'step':m['step'],'nx':m['nx'],'nz':m['nz'],'deltaOffset':0,'deltaBytes':len(rawgrid),'farOffset':len(rawgrid),'farCount':len(far)//6}
meta=json.dumps({'version':1,'seed':61,'baseSHA256':m['baseSHA256'],'regions':[reg]},separators=(',',':')).encode()
blob=b'RWHF141\0'+struct.pack('<II',len(meta),len(rawgrid)+len(far))+meta+rawgrid+far
assert len(blob)<500000
gz=gzip.compress(blob,compresslevel=9,mtime=0)
manifest={'path':'assets/world/heightfield-white-ridge-v141.bin.gz','bytes':len(gz),'sha256':hashlib.sha256(gz).hexdigest(),'rawBytes':len(blob),'rawSHA256':hashlib.sha256(blob).hexdigest(),'baseSHA256':m['baseSHA256']}
(p/'heightfield-white-ridge-v141.bin.gz').write_bytes(gz)
(p/'manifest.json').write_text(json.dumps(manifest,indent=2))
print(manifest)
