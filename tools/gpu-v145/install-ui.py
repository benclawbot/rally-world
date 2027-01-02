"""Optional pilot UI, only if using full optional installer. Independently apply before hashing HTML."""
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:3]);s=a.read_text()
anchor='<small>Optional · may reduce FPS.</small></details>'
extra='''<hr style="border:0;border-top:1px solid #59636b;margin:9px 0"><p style="font-size:12px;margin:2px 0;color:#ffcf81"><strong>Experimental GPU assets (restart required)</strong></p><div style="display:grid;gap:7px;padding:6px 0"><label><input type="checkbox" id="gpu-v143-gpuCodec"> Compressed bark and exact traffic geometry (online only)</label><label><input type="checkbox" id="gpu-v143-coverageMips"> Coverage-corrected foliage mipmaps</label></div><small>Original assets are the fallback. These trials can alter fine foliage detail or loading time. Apply to restart, or Cancel to leave unchanged.</small>'''
assert s.count(anchor)==1;s=s.replace(anchor,'<small>Optional · may reduce FPS.</small>'+extra+'</details>')
b.write_text(s)
