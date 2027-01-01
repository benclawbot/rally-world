"""Widen ONLY horizontal touchscreen steering neutral zone from 7.5% to 20%."""
from pathlib import Path
import hashlib,re,sys
d=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
p=d/'rally.js';s=p.read_text()
old='const v=Math.min(1,Math.max(0,(Math.abs(value)-.075)/.925));'
new='const v=Math.min(1,Math.max(0,(Math.abs(value)-.20)/.80));'
assert s.count(old)==1
s=s.replace(old,new)
p.write_text(s)
name='rally-'+hashlib.sha256(p.read_bytes()).hexdigest()[:16]+'.js'
(d/name).write_bytes(p.read_bytes())
h=d/'index.html';html=h.read_text()
assert html.count('<title>Rally World V133')==1
html=html.replace('<title>Rally World V133','<title>Rally World V134')
html,n=re.subn(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',html)
assert n==1
h.write_text(html)
print(name)
