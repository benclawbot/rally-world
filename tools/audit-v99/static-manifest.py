"""Hash staged files, measure a real uncompressed tar and, optionally, write the receipt."""
from pathlib import Path
import argparse,hashlib,json,tarfile
p=argparse.ArgumentParser()
p.add_argument('staging',type=Path)
p.add_argument('--write',type=Path)
args=p.parse_args();d=args.staging.resolve()
assert (d/'index.html').is_file() and not (d/'.git').exists(),'Expected a staged static release'
paths=sorted(d.rglob('*'))
assert not any(x.is_symlink() for x in paths),'Static releases contain no symlinks'
def filehash(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
a=[{'path':p.relative_to(d).as_posix(),'bytes':p.stat().st_size,'sha256':filehash(p)} for p in paths if p.is_file()]
class Counter:
 def __init__(self):self.n=0
 def write(self,buf):self.n+=len(buf);return len(buf)
sink=Counter()
with tarfile.open(fileobj=sink,mode='w|',format=tarfile.GNU_FORMAT) as t:
 for p in paths:t.add(p,p.relative_to(d).as_posix(),recursive=False)
cap=256*1024*1024;raw=sum(x['bytes'] for x in a);assert sink.n<cap,(sink.n,cap)
v={'format':'rally-world-static-files-v1','game':'Rally World V99','bytes':raw,'files':len(a),'cap':cap,'headroomBytes':cap-raw,'gnuTarWithDirectories':sink.n,'tarHeadroomBytes':cap-sink.n,'ordering':'relative path, lexicographic on path components','entries':a}
if args.write:args.write.write_text(json.dumps(v,indent=2)+'\n')
print(f'{len(a)} files; {raw:,} raw bytes; {sink.n:,} uncompressed tar; {cap-sink.n:,} byte tar headroom.')
