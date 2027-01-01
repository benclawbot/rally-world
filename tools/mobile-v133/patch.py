"""Touch-only ergonomic correction for Rally World V133."""
from pathlib import Path
import hashlib, re, sys
d=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
p=d/'rally.js';s=p.read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
swap('''function rallyTouchVector(dx,dy){
 // Independent axes preserve full throttle while steering sharply.
 return {x:rallyTouchAxis(dx),y:rallyTouchAxis(dy)};
}''','''function rallyTouchSteerV133(value){
 // A small linear floor prevents a numb centre; the cubic expo gives fine
 // control through the middle while retaining full steering lock at +/-1.
 const v=Math.min(1,Math.max(0,(Math.abs(value)-.075)/.925));
 return Math.sign(value)*(.18*v+.82*v*v*v);
}
function rallyTouchVector(dx,dy){
 // Steering and pedals stay independent: diagonal full gas/brake + lock.
 // Only horizontal touch input is changed; pedal response is V103 exact.
 return {x:rallyTouchSteerV133(dx),y:rallyTouchAxis(dy)};
}''')
swap('''  e.preventDefault();const r=stick.getBoundingClientRect(),radius=Math.max(1,Math.min(r.width,r.height)*.34);
  const dx=(e.clientX-r.left-r.width*.5)/radius,dy=(e.clientY-r.top-r.height*.5)/radius;
  const v=rallyTouchVector(dx,dy);rallyTouchV103.x=v.x;rallyTouchV103.y=v.y;
  const norm=Math.max(1,Math.hypot(dx,dy));
  stick.style.setProperty("--stick-x",dx/norm*radius+"px");stick.style.setProperty("--stick-y",dy/norm*radius+"px");''','''  e.preventDefault();const r=stick.getBoundingClientRect(),size=Math.max(1,Math.min(r.width,r.height));
  // Longer horizontal travel makes small thumb displacements less sensitive.
  // Keep the familiar physical throttle/brake ratio, even in diagonal drags.
  const dx=(e.clientX-r.left-r.width*.5)/(size*.44),dy=(e.clientY-r.top-r.height*.5)/(size*.34);
  const v=rallyTouchVector(dx,dy);rallyTouchV103.x=v.x;rallyTouchV103.y=v.y;
  const norm=Math.max(1,Math.hypot(dx,dy)),visual=size*.29;
  stick.style.setProperty("--stick-x",dx/norm*visual+"px");stick.style.setProperty("--stick-y",dy/norm*visual+"px");''')
p.write_text(s)
name='rally-'+hashlib.sha256(p.read_bytes()).hexdigest()[:16]+'.js'
(d/name).write_bytes(p.read_bytes())
html=d/'index.html';h=html.read_text()
assert h.count('#hud{--touch-size:clamp(100px,24vw,150px);')==1
h=h.replace('#hud{--touch-size:clamp(100px,24vw,150px);','#hud{--touch-size:clamp(126px,32vw,166px);')
old='left:max(15px,env(safe-area-inset-left));right:max(15px,env(safe-area-inset-right));display:flex;align-items:flex-end;justify-content:space-between;pointer-events:none;z-index:4'
new='left:max(clamp(28px,7.2vw,96px),calc(env(safe-area-inset-left,0px) + 22px));right:max(15px,env(safe-area-inset-right));display:flex;align-items:flex-end;justify-content:space-between;pointer-events:none;z-index:4'
assert h.count(old)==1;h=h.replace(old,new)
assert h.count('--touch-size:clamp(84px,27vh,120px)')==1
h=h.replace('--touch-size:clamp(84px,27vh,120px)','--touch-size:clamp(102px,33vh,148px)')
# Reduce visual knob radius while leaving more space for the stick labels.
assert h.count('width:42%;height:42%;border:2px solid #fff9')==1
h=h.replace('width:42%;height:42%;border:2px solid #fff9','width:36%;height:36%;border:2px solid #fff9')
h=h.replace('<title>Rally World V131','<title>Rally World V133')
h,n=re.subn(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',h)
assert n==1
h=h.replace('Touch joystick: up = throttle, down = brake / reverse, left / right = steering.','Touch joystick: up = throttle, down = brake / reverse, left / right = progressive steering.')
html.write_text(h)
print(name)
