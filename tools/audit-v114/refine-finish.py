from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
for a,b in [
('shot.mode==="finish"?[.45,1.3,2.3,3.5,4.6]:low?','shot.mode==="finish"?[.45,1.3,2.3,3.5,4.6,6.2,8.2,10.2,-.20]:low?'),
('for(const out of extra)for(const height of (low?[.96,1.38,1.90]:head?[1.50,2.20,3.05]:[1.35,1.90,2.55])){','for(const out of extra)for(const height of (shot.mode==="finish"?[.96,1.38,1.90,2.65,3.60,4.8]:low?[.96,1.38,1.90]:head?[1.50,2.20,3.05]:[1.35,1.90,2.55])){'),
('const nominal=Math.min(5.8,64/Math.max(11,speed),end);','const nominal=Math.min(6.4,64/Math.max(10,speed),end);')]:
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
Path(sys.argv[2]).write_text(s)
