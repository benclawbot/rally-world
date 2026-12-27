"""Install V91 actual network data into game and active geometry worker.
Usage: python install.py PATH/TO/CHECKOUT/dist/rally.js
Guarded original anchors; writes content-addressed shared worker sibling.
"""
import json,re,hashlib,sys
from pathlib import Path
geoOnly=sys.argv[1]=='--geo-only'
p=Path(sys.argv[2] if geoOnly else sys.argv[1]);here=Path(__file__).parent
plan=(here/'road-plan.json').read_text();shader=(here/'road-network.js').read_text()
assert shader.count('/*V91_PLAN*/null')==1
insert=shader.replace('/*V91_PLAN*/null','/*V91_PLAN*/'+plan)
earth=(here/'earthworks.js').read_text()
def once(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a))
 return s.replace(a,b)
def geo(s):
 assert 'const authoredEdgesV91=' not in s
 s=once(s,' function nodeArms(n){',insert+'\n function nodeArms(n){')
 # Preserve all original coastline/radius constraints: added connections
 # avoid shore, and cannot change the legacy baked shape.
 s=once(s,'roads=querySegments(l.x-reach,l.z-reach,l.x+reach,l.z+reach),scale=1;','roads=querySegments(l.x-reach,l.z-reach,l.x+reach,l.z+reach).filter(s=>!s.edge.v91Connector),scale=1;')
 # Add an optional old-road-only filter without touching nearest-road default.
 s=once(s,'function nearestRoad(x,z,maxDistance=Infinity){','function nearestRoad(x,z,maxDistance=Infinity,kindV91=0){')
 a=s.index('function nearestRoad(x,z,maxDistance=Infinity,kindV91=0){');b=s.index(' // Continuous star-shaped shoreline polygons',a)
 t=s[a:b];t=once(t,'if(!(s.maxX>=minX&&s.minX<=maxX&&s.maxZ>=minZ&&s.minZ<=maxZ))continue;','if(kindV91&&!!s.edge.v91Connector!==(kindV91>0))continue;if(!(s.maxX>=minX&&s.minX<=maxX&&s.maxZ>=minZ&&s.minZ<=maxZ))continue;');s=s[:a]+t+s[b:]
 s=once(s,'function geomorphMaskedV66(x,z,l,r,reach){','function geomorphMaskedV66(x,z,l,r,reach,oldOnlyV91=false){')
 s=once(s,'if(!r&&reach<135)r=nearestRoad(x,z,135);','if(!r&&reach<135)r=nearestRoad(x,z,135,oldOnlyV91?-1:0);')
 a=s.index(' function terrainHeight(x,z,r=undefined,h=undefined){');b=s.index(' // Common material weights',a)
 t=s[a:b];t=once(t,'function terrainHeight(x,z,r=undefined,h=undefined){','function originalTerrainHeightV91(x,z,r=undefined,h=undefined,oldOnlyV91=false){')
 t=once(t,'r=nearestRoad(x,z,reach+6);','r=nearestRoad(x,z,reach+6,oldOnlyV91?-1:0);')
 assert t.count('geomorphMaskedV66(x,z,lake,r,reach)')==2
 t=t.replace('geomorphMaskedV66(x,z,lake,r,reach)','geomorphMaskedV66(x,z,lake,r,reach,oldOnlyV91)')
 s=s[:a]+t+earth+s[b:]
 s=once(s,'nodes,edges,junctions,junctionAt,regions,settlements,lakes,surfaceInfo:SURFACES','nodes,edges,authoredEdge:authoredEdgeV91,junctions,junctionAt,regions,settlements,lakes,surfaceInfo:SURFACES')
 return s
src=p.read_text()
if geoOnly:
 p.write_text(geo(src));print('Updated shared geography source',p);raise SystemExit(0)
oldname=re.search(r"const rallyGeometryWorkerFileV85='([^']+)';",src).group(1)
oldworker=p.parent/oldname
assert oldworker.is_file()
w=oldworker.read_text()
m=re.search(r"'use strict';const fingerprint='([0-9a-f]{64})';let world=null,assets=\{\};",w);assert m
oldfinger=m.group(1)
newfinger=hashlib.sha256((oldfinger+insert+earth).encode()).hexdigest()
w=geo(w);w=once(w,oldfinger,newfinger)
newname='world-geometry-worker-'+hashlib.sha256(w.encode()).hexdigest()[:16]+'.js'
(p.parent/newname).write_text(w)
s=geo(src)
s=once(s,oldfinger,newfinger)
s=once(s,"const rallyGeometryWorkerFileV85='"+oldname+"';","const rallyGeometryWorkerFileV85='"+newname+"';")
# Protected race/grid/rival stationing uses original immutable authored edge,
# even where physical road graph has a newly connected crossing on it.
s=once(s,'const edge=world.edges[spec.edge],sign=Math.sign(spec.to-spec.from)','const edge=world.authoredEdge?.(spec.edge)||world.edges[spec.edge],sign=Math.sign(spec.to-spec.from)')
s=once(s,'const edge=world.edges[trial.edge],sign=Math.sign(trial.to-trial.from)','const edge=world.authoredEdge?.(trial.edge)||world.edges[trial.edge],sign=Math.sign(trial.to-trial.from)')
s=once(s,'const world=car?.c?.world,edge=world?.edges[trial?.edge],g=grid?.rival;','const world=car?.c?.world,edge=world?.authoredEdge?.(trial?.edge)||world?.edges[trial?.edge],g=grid?.rival;')
p.write_text(s)
print(json.dumps({'runtime':str(p),'worker':newname,'workerSha':hashlib.sha256(w.encode()).hexdigest(),'fingerprint':newfinger,'planBytes':len(plan)},indent=2))
