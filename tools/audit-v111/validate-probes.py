import json,base64,math
from pathlib import Path
from PIL import Image
import numpy as np

def decode(p):
    c=base64.b64decode(p['data']); buf=bytearray(); i=0
    while i<len(c):
        s=c[i]; i+=1
        if s>=128: buf.extend(bytes([c[i]])*((s&127)+3));i+=1
        else: n=s+1;buf.extend(c[i:i+n]);i+=n
    assert len(buf)==p['bytes']==math.ceil(p['NX']*p['NZ']/2)
    b=np.frombuffer(buf,dtype=np.uint8);r=np.empty(len(b)*2,dtype=np.uint8);r[::2]=b&15;r[1::2]=b>>4; r=r[:p['NX']*p['NZ']].reshape(p['NZ'],p['NX']);assert np.count_nonzero(r)==p['occupied'];return r

def sample(p,r,x,z):
    u=(x-p['origin'][0])/p['step'];v=(z-p['origin'][1])/p['step'];i=int(u);j=int(v);s=u-i;t=v-j
    return float(((r[j,i]*(1-s)+r[j,i+1]*s)*(1-t)+(r[j+1,i]*(1-s)+r[j+1,i+1]*s)*t)/15)

p=json.loads(Path('wrc-probes.json').read_text());w=Path('world-probes.json');
if w.exists():p['world']=json.loads(w.read_text())
for k,v in p.items():
    r=decode(v);assert 2+.42*r.max()/15<2.5 and 1-.42*r.max()/15>.5
    print(k,r.shape,'occupancy',np.mean(r>0),'packed',v['packedBytes'],'quantized peak',r.max())
    if k=='world':
        # All tiles share the same global 8m lattice (256m is divisible by 8m).
        assert 256%v['step']==0
        print('world station neighborhood visibility loss:')
        for z in [-2632,-2616,-2600,-2584,-2568]:print([round(sample(v,r,x,z),2) for x in [-11282,-11266,-11250,-11234,-11218]])
        assert any(sample(v,r,x,z)>.01 for x in range(-11300,-11200,8) for z in range(-2650,-2550,8))
