#!/usr/bin/env python3
"""Install V81 field and near particles before the shared compositor."""
import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text();d=Path(__file__).parent
assert 'RALLY_EXTREME_TORNADO_V81' not in s
def once(a,b):
 global s
 n=s.count(a);assert n==1,(n,a[:130]);s=s.replace(a,b)
once('const RallyWorldExtreme=(()=>{',(d/'vortex.js').read_text()+'\n'+(d/'particles.js').read_text()+'\nconst RallyWorldExtreme=(()=>{')
once('local=strength*(1-smooth(200,880,r)),vr=r<core?r/core:Math.pow(core/Math.max(core,r),.76),influence=local;\n  const tangent=64*vr*influence,inflow=21*vr*influence,ux=dx/Math.max(1,r),uz=dz/Math.max(1,r);\n  const tornado={x:cx,z:cz,base,height,radius:core,strength,local,wind:[-uz*tangent-ux*inflow+8*local,ux*tangent-uz*inflow+1.8*local]};','local=strength*(1-smooth(200,880,r)),vr=r<core?r/core:Math.pow(core/Math.max(core,r),.76),influence=local;\n  const tangent=64*vr*influence,inflow=21*vr*influence,ux=dx/Math.max(1,r),uz=dz/Math.max(1,r);\n  const tornado={x:cx,z:cz,base,height,radius:core,strength,local,wind:[-uz*tangent-ux*inflow+8*local,ux*tangent-uz*inflow+1.8*local]};\n  if(globalThis.RallyExtremeV81Requested){tornado.phase=q;tornado.wind=globalThis.RallyExtremeTornadoV81.groundWind(tornado,x,z);}')
p.write_text(s)
print('Installed V81 tornado physical field + local material particles')
