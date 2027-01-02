from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:]);s=a.read_text()
old='<label><input type="checkbox" id="visual124-weatherGrade"> Weather colour grade</label>'
assert s.count(old)==1
new=old+'<label title="Measured distant Alpine elevations, only Monte Carlo SS09. Restart the stage to enable."><input type="checkbox" id="visual124-horizon"> Measured Alpine horizon<small style="display:block;padding-left:1.35em">Monte Carlo SS09 only · restart stage</small></label>'
b.write_text(s.replace(old,new),encoding='utf8',newline='\n')
