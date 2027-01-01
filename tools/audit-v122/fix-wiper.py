#!/usr/bin/env python3
"""Only actual water particles clear with the authored windshield blade."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b,1)
# Track the actual angle extrema, including a direction reversal between two
# low-rate frames. No extra substep or independent phase clock.
rep('function rallyWiperContacts(d,a,r,previous,current){', '''// RW_WIPER_CONTACT_V122: actual motor interval, including end-of-stroke reversal.
function rallyWiperBoundsV122(m,t0,t1){
 const p=rallyWiperPoseV85(m,t0),q=rallyWiperPoseV85(m,t1);
 let lo=Math.min(p.angle,q.angle),hi=Math.max(p.angle,q.angle);
 if(m&&t1>t0&&m.mode!=='parked'){
  const start=m.dynamic?m.start:0,half=rallyWiperPeriod*.5;
  if(Number.isFinite(start)){
   const a=Math.max(t0,start),b=Math.min(t1,m.end);
   if(b>a){const first=Math.ceil((a-start)/half-1e-9),last=Math.floor((b-start)/half+1e-9);
    if(last-first>=1){lo=rallyWiperPark;hi=rallyWiperFar;}
    else if(first===last){if(first&1)hi=rallyWiperFar;else lo=rallyWiperPark;}
   }
  }
 }
 return {lo,hi,active:hi-lo>1e-7};
}
function rallyWiperTouchesV122(d,a,r,lo,hi){
 if(d<.065)return false;
 const pad=(.004+r)/d;
 if(a<lo-pad||a>hi+pad)return false;
 const ext=rallyWiperExtension(a);
 return d>=rallyWiperRubberInner+ext-r&&d<=rallyWiperRubberOuter+ext+r;
}
function rallyWiperContacts(d,a,r,previous,current){''')
rep('let i=rallyWiperPoseV85(motor,this.t),s=this.prev;','let i=rallyWiperPoseV85(motor,this.t),s=this.prev,bounds=rallyWiperBoundsV122(motor,this.t-e,this.t);')
rep('if(Math.abs(i.angle-s.angle)>1e-7&&rallyWiperContacts(b,S,touchRadius,s,i)){','if(bounds.active&&rallyWiperTouchesV122(b,S,touchRadius,bounds.lo,bounds.hi)){')
rep('const dt=elapsed>2*Ti?elapsed/count:Ti;','const dt=elapsed/count;')
# On a 90/120Hz display the scene blade can move between 60Hz solver steps.
# Hide only actual beads touched in this residual segment, without advancing
# the fluid or changing stored water. The next solver step clears them normally.
rep('let i=this.buffer,s=0;for(let a of this.beads){let o=', '''let i=this.buffer,s=0;
 const residual=e-this.t,contact=residual>1e-7&&this.beads.length?rallyWiperBoundsV122(motorFor(this,motion,e),this.t,e):null;
 for(let a of this.beads){
  if(contact?.active&&!a.side){const d=Math.hypot(a.x,a.y),r=a.r*(1+Math.min(1.35,Math.abs(a.dy)*2.6+Math.abs(a.dx)*1.1));if(rallyWiperTouchesV122(d,Math.atan2(a.x,a.y),r,contact.lo,contact.hi))continue;}
  let o=''')
a=s.index('var Bs=`#version 300 es');b=s.index('`;var zs=',a);g=s[a:b]
# Remove entire unrelated analytic brightness/fringe wedge. The same actual
# particle raster provides drop/rivulet refraction, caustics and runoff.
x=g.index('// In sync with the physical pantograph');y=g.index('vec2 project(vec2 p)',x);g=g[:x]+g[y:]
x=g.index(' float t=rwGlassWetV120.w;');y=g.index(' // Radial shutter,',x)
g=g[:x]+''' // RW_PHYSICAL_GLASS_V122: particles are the only wetness signal. The
 // rubber's visual sweep is NOT a separate lighting mask or animation.
 float a=atan(w.x,w.y),len=length(w);
 vec4 bead=rwGlassWetV120.y>0.?texture(drops,(rainCoord+vec2(.89,.073))/vec2(2.56,.86)):vec4(.5,.5,0.,0.);
 vec2 nn=bead.rg*2.-1.;
 float amount=sat(bead.a);
 vec2 center=uv;
'''+g[y:]
g=g.replace(' c+=vec3(.065,.071,.074)*(.325+scratches*.57+wipe*.38)*fresh;\n c+=wetSweep*(.021*(1.-inside)+.017*scratches);\n','')
g=g.replace('if(amount>.024||fringe>.06){','if(amount>.024){').replace('  c+=vec3(.228,.254,.277)*fringe*(.56+.44*sign(ridge));\n','')
# Composite the real blade after glass lenses, so the blade cannot be hidden by
# droplets it physically removed; retain the existing motion blur of the mesh.
x=g.index(' // Shutter integration of the moving 3D wiper');y=g.index(' // Each drop works',x);blade=g[x:y];g=g[:x]+g[y:];x=g.index(' // A thin ceramic dot border');g=g[:x]+blade+g[x:]
assert 'wetSweep' not in g and 'fract(phase' not in g and 'float fresh' not in g
s=s[:a]+g+s[b:];p.write_text(s)
