from pathlib import Path
import re,hashlib,sys
d=Path(sys.argv[1])/'dist';r=(d/'rally.js').read_bytes();name='rally-'+hashlib.sha256(r).hexdigest()[:16]+'.js';(d/name).write_bytes(r)
html=(d/'index.html').read_text();html=re.sub(r'<script src="rally-[a-f0-9]{16}\.js"',f'<script src="{name}"',html);html=html.replace('pwa-v143.js','pwa-v144.js');(d/'index.html').write_text(html)
sw=(d/'sw-v143.js').read_text().replace('pwa-v143.js','pwa-v144.js').replace("p==='full-wrc-stage-worker-v143.js'","p==='full-wrc-stage-worker-v143.js'||p==='full-wrc-stage-worker-v144.js'").replace("p.includes('full-wrc-stage-worker-v143.js')","p.includes('full-wrc-stage-worker-v143.js')||p.includes('full-wrc-stage-worker-v144.js')")
(d/'sw-v144.js').write_text(sw)
(d/'pwa-v144.js').write_text((d/'pwa-v143.js').read_text().replace('sw-v143.js','sw-v144.js'))
print(name)
