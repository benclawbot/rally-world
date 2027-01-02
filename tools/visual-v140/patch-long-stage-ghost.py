"""Keep real full-length rally ghosts within the existing bounded sample count."""
import sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);s=src.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
rep('g.time>2000||!Array.isArray(g.rows)','g.time>Math.max(2000,Math.min(21600,length/3+600))||!Array.isArray(g.rows)')
rep('last:.0,cls,groupKey:','last:.0,captureInterval:.2,cls,groupKey:')
rep('if(r.rows.length&&r.rows[r.rows.length-1][0]===row[0])r.rows[r.rows.length-1]=row;else if(r.rows.length<limit)r.rows.push(row);else r.overflow=true;\n  r.next=car.clock+.2;', '''if(r.rows.length&&r.rows[r.rows.length-1][0]===row[0])r.rows[r.rows.length-1]=row;
  else{
   // Full WRC stages can take longer than the original short-course 33min
   // sample window. Compact uniformly in-place, preserving first and final
   // poses and the existing storage cap; no per-frame array allocation.
   if(r.rows.length>=limit){
    let keep=1;for(let read=2;read<r.rows.length;read+=2)r.rows[keep++]=r.rows[read];
    r.rows.length=keep;r.captureInterval*=2;
   }
   r.rows.push(row);
  }
  r.next=car.clock+r.captureInterval;''')
dst.write_text(s)
