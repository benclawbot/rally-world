"""Build the V99 release identities from the exact V98 immutable files. No deploy."""
import hashlib,re
from pathlib import Path
root=Path(__file__).resolve().parents[2];d=root/'dist';sha=lambda b:hashlib.sha256(b).hexdigest()
oldr=d/'rally-cfb335d48d91ed8f.js';oldw=d/'assets/rally-audio-4ff254a4801ba00c.js'
assert sha(oldr.read_bytes())=='cfb335d48d91ed8f10e7168be262e7308c0861a33f843bba9a5eebd6403085ab'
assert sha(oldw.read_bytes())[:16]=='4ff254a4801ba00c'
prefix='  const landingSerial=bounded(data.landingSerial,0,1e12,0);\n'
guard="""  // A muted/paused/seek baseline is telemetry, NOT an audible gear change or impact.
  // Keep continuous oscillator/filter histories for the normal soft master fade. Disarm
  // all event comparisons; the first active frame establishes the new timeline.
  if(data.active===false){
   this.gear=null;this.serial=serial;this.landingSerial=landingSerial;
   this.gateArmed=false;return;
  }
"""
wb=oldw.read_text();assert wb.count(prefix)==1;wb=wb.replace(prefix,prefix+guard,1).encode()
neww=d/'assets'/('rally-audio-'+sha(wb)[:16]+'.js')
rb=oldr.read_bytes();assert rb.count(oldw.name.encode())==1
rb=rb.replace(oldw.name.encode(),neww.name.encode(),1);newr=d/('rally-'+sha(rb)[:16]+'.js')
h=(d/'index.html').read_text()
if newr.name not in h:
 assert h.count(oldr.name)==1 and h.count('<title>Rally World V98 ')==1
 h=h.replace(oldr.name,newr.name).replace('<title>Rally World V98 ','<title>Rally World V99 ',1)
else:
 assert h.count(newr.name)==1 and h.count('<title>Rally World V99 ')==1
canonical=root/'tools/audio_worklet_source.js'
assert canonical.read_bytes() in (oldw.read_bytes(),wb),'Refusing to overwrite unrelated worklet source changes'
canonical.write_bytes(wb)
neww.write_bytes(wb);newr.write_bytes(rb);(d/'rally.js').write_bytes(rb);(d/'index.html').write_text(h)
print('V99',newr.name,sha(rb),neww.name,sha(wb))
