from pathlib import Path
import json,hashlib,re,sys,shutil
root=Path(sys.argv[1]);dist=root/'dist';out=root/'build';old=json.load(open(sys.argv[2]));m={x['path']:x for x in old['entries']};sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
name=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',(dist/'index.html').read_text())[1]
assert sha(dist/name)==sha(dist/'rally.js');assert name[6:-3]==sha(dist/name)[:16]
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
for k in retired:m.pop(k)
for k,v in m.items():
 if k!='index.html':assert (dist/k).is_file() and sha(dist/k)==v['sha256'],k
for k in ['index.html',name]:
 p=dist/k;m[k]={'path':k,'sha256':sha(p),'bytes':p.stat().st_size}
assert not out.exists() or not any(out.iterdir())
for k,v in m.items():
 p=out/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dist/k,p)
dirs={str(Path(k).parent) for k in m};dirs|={str(p) for x in list(dirs) for p in Path(x).parents};dirs.discard('.')
estimated=((sum(512+((v['bytes']+511)//512)*512 for v in m.values())+512*(len(dirs)+1)+1024+10239)//10240)*10240
assert estimated<256*1024**2
data={'entry':name,'entrySHA256':sha(dist/name),'files':len(m),'bytes':sum(v['bytes'] for v in m.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[m[k] for k in sorted(m)]}
Path(sys.argv[3]).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');print(name,estimated,data['headroom'])
