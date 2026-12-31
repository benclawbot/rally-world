#!/usr/bin/env python3
"""Recreate the Rally World compact CC0 diffuse atlas from the source manifest.
Usage: python rebuild_ground_atlas.py terrain-credits.json ./world-macro-ground-v110.webp
Requires Pillow, NumPy and curl. All inputs verified before atlas generation.
"""
from pathlib import Path
import hashlib,json,subprocess,sys,io
from PIL import Image
import numpy as np
manifest=json.loads(Path(sys.argv[1]).read_text())
atlas=Image.new('RGB',(1024,1024))
for material in manifest['materials']:
 raw=subprocess.check_output(['curl','-fsSL','--retry','2',material['download']])
 assert hashlib.md5(raw).hexdigest()==material['md5'] and hashlib.sha256(raw).hexdigest()==material['sha256'],material['asset']
 rgb=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB').resize((496,496),Image.Resampling.LANCZOS))
 i=material['tile'];atlas.paste(Image.fromarray(np.pad(rgb,((8,8),(8,8),(0,0)),mode='wrap')),((i%2)*512,(i//2)*512))
out=Path(sys.argv[2]);atlas.save(out,'WEBP',quality=88,method=6)
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
