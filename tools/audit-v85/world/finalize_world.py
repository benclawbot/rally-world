#!/usr/bin/env python3
"""Regenerate the immutable worker from actual merged code. Optionally install
validated rebakes. Produces a standalone staging directory (never edits input).
  python3 finalize_world.py --runtime merged/dist/rally.js --template BASE/dist/world-geometry-worker-a434a1b3da09fec7.js --out work/out/dist [--lakes work/bakes/dist/assets/openworld]
Hashes bind body + all extracted modules. The old worker protocol/filename remain
available to previously installed clients; update the service worker cache separately.
"""
import argparse,hashlib,re,gzip,json,shutil
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--runtime',required=True,type=Path);p.add_argument('--template',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--lakes',type=Path)
a=p.parse_args()
assert a.runtime.resolve()!=(a.out/'rally.js').resolve()
s=a.runtime.read_text();old=a.template.read_text()
def rx(pattern,s):
 m=list(re.finditer(pattern,s));assert len(m)==1,(pattern,len(m));return m[0]
def sub(old,new,s):
 assert s.count(old)==1,old[:80];return s.replace(old,new,1)
def digest(b):return hashlib.sha256(b).hexdigest()
def module(s,key):
 assert s.count(key)==1,(key,s.count(key))
 j=s.index(key);a=s.rfind('(function(root,factory)',0,j);b=s.index('\n});',j)+4
 assert 0<=a<j<b and 'return ' in s[a:b] and b-a>2000,(key,a,b)
 return s[a:b]
def iife(s,t):
 assert s.count(t)==1;t0=s.index(t);t1=s.index('\n})();',t0)+6
 return s[t0:t1]
if a.lakes:
 m=json.loads((a.lakes/'lake-bakes-v1.json').read_text())
 assert m['format']==1 and m['seed']==61 and sorted(map(int,[x['id'] for x in m['lakes']]))==list(range(12))
 srcs=[]
 for e in m['lakes']:
  destname='lake-v1-'+e['sha256'][:20]+'.bin.gz';assert destname==e['file']
  src=a.lakes/destname
  assert src.stat().st_size==e['bytes'] and digest(gzip.decompress(src.read_bytes()))==e['sha256']
  srcs.append(src)
 index={e['id']:[e['n'],e['bytes'],e['sha256'],e['shape']] for e in m['lakes']}
 b=rx(r'const bakedLakeIndex=\{[^\n]+?\},\s*bakedCode=\d+;',s)
 s=s[:b.start()]+'const bakedLakeIndex='+json.dumps(index,separators=(',',':'))+',bakedCode='+str(m['codeKey'])+';'+s[b.end():]
 lakeout=a.out/'assets'/'openworld';lakeout.mkdir(parents=True,exist_ok=True)
 for src in srcs+[a.lakes/'lake-bakes-v1.json']:shutil.copy2(src,lakeout/src.name)
keys=['root.WorldGeography=','root.WorldEcology=','root.WorldUnderstory=','root.WorldLake=','root.WorldGeologyV65=','root.WorldVerge=','root.WorldRoadside=','root.WorldProps=','root.WorldRender=api;']
w=old
for k in keys:w=sub(module(old,k),module(s,k),w)
for k in ['var RallyWorldAssets=(()=>{','var WorldShoreAssets=(()=>{']:w=sub(iife(old,k),iife(s,k),w)
event=iife(s,'const Greenvale=(()=>{')
event=re.sub(r"const active=typeof location!==.*?;",'const active=!!globalThis.__rallyEvent;',event,count=1)
event=event.replace('const Greenvale=(()=>{','function initEvent(){return (()=>{',1)+'}'
j=w.index('function initEvent(){');k=w.index('let Greenvale;',j)
w=w[:j]+event+'\n'+w[k:]
oldfp=rx(r"const fingerprint='([0-9a-f]{64})';",w).group(1)
token=rx(r"const fingerprint='([0-9a-f]{64})';",s).group(1)
names=re.findall(r"['\" ](world-geometry-worker-[0-9a-f]{16}\.js)['\"]",s)
assert len(names) in (1,2) and len(set(names))==1,('ambiguous worker manifest references',names)
oldname=names[0]
w=sub(oldfp,'__FP__',w);fp=digest(w.encode());w=sub('__FP__',fp,w)
worker='world-geometry-worker-'+digest(w.encode())[:16]+'.js'
s=sub("const fingerprint='"+token+"';","const fingerprint='"+fp+"';",s)
assert s.count(oldname)==len(names)
s=s.replace(oldname,worker)
a.out.mkdir(parents=True,exist_ok=True);(a.out/worker).write_text(w);(a.out/'rally.js').write_text(s)
print(json.dumps({'worker':worker,'workerProtocolDigest':fp,'workerBodySHA256':digest(w.encode()),'runtimeSHA256':digest(s.encode()),'installedLakeCount':12 if a.lakes else 0},indent=2))

