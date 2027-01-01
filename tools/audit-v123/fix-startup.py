#!/usr/bin/env python3
from pathlib import Path
import sys,hashlib,re
p=Path(sys.argv[1] if len(sys.argv)>1 else 'dist/rally.js');s=p.read_text();old='''   src=src.replace("float amount=sat(bead.a);","fresh=0.;fringe=0.;streak=vec2(0.);float amount=0.;")
     .replace("c+=.021*(1.-inside)+.017*scratches;","c+=.004*scratches;");'''
new='''   // V123: V122 removed the independent analytic wipe variables. Dry WRC
   // variants must only suppress actual water, never inject obsolete symbols.
   src=src.replace("float amount=sat(bead.a);","float amount=0.;");'''
assert s.count(old)==1;s=s.replace(old,new,1);p.write_text(s)
