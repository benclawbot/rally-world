"""Apply V103 mobile controls to the verified immutable V102 runtime."""
from pathlib import Path
import hashlib,re
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'dist';P=Path(__file__).parent
BASE='183dbc94bdb47efe7a75dc24e4058cd61b34179dfa8cc55bf4282bfb4b459475'
old=D/('rally-'+BASE[:16]+'.js')
assert hashlib.sha256(old.read_bytes()).hexdigest()==BASE
s=old.read_text()
def swap(a,b):
 global s
 assert s.count(a)==1, (a[:100],s.count(a))
 s=s.replace(a,b)
swap('function Zs(){', (P/'touch.js').read_text()+'\nfunction Zs(){')
# Merge independent analogue touch input only after physical gamepad intent has been evaluated.
swap('return{turn:i,gas:t,brake:n,slide:a,back:s,auto:Be,brakeAssist,...handlingSettings};','if(rallyTouchMode()){const q=rallyTouchRead();if(Math.abs(q.turn)>Math.abs(i))i=q.turn;t=Math.max(t,q.gas);n=Math.max(n,q.brake);a=Math.max(a,q.slide)}\n return{turn:i,gas:t,brake:n,slide:a,back:s,auto:rallyEffectiveAuto(),brakeAssist,...handlingSettings};')
swap('se("touch",Pn&&!r&&!ke),se("recover",!r),V("mode").textContent=Be?"AUTO":"MANUAL",V("mode-pause").textContent=Be?"Gearbox: auto":"Gearbox: manual"', 'se("touch",rallyTouchMode()&&!r&&!Se&&!T.done&&!replaying&&!RegionalTrialsUI.loading()),se("recover",!r),document.body?.classList?.toggle("touch-drive-v103",rallyTouchMode()),!rallyTouchAllowed()&&rallyTouchReset(),V("mode").textContent=rallyEffectiveAuto()?"AUTO":"MANUAL",V("mode-pause").textContent=rallyEffectiveAuto()?"Gearbox: auto":"Gearbox: manual"')
swap('function toggleGearbox(){Be=!Be;', 'function toggleGearbox(){if(rallyTouchMode()){st("Touch controls use automatic gears");return}Be=!Be;')
swap('gearbox:Be?\'auto\':\'manual\'', 'gearbox:rallyEffectiveAuto()?\'auto\':\'manual\'')
swap('function bt(r=!1){T.contextPracticeV95=false;', 'function bt(r=!1){rallyTouchReset();T.contextPracticeV95=false;')
# No stuck steering or handbrake when a session is restarted, paused, recovered, replayed or interrupted.
swap('Se=r,fe.clear(),Tt=performance.now()', 'Se=r,fe.clear(),rallyTouchReset(),Tt=performance.now()')
swap('rallyTape?.capture(T,true),fe.clear(),Se&&rt(!1)', 'rallyTape?.capture(T,true),fe.clear(),rallyTouchReset(),Se&&rt(!1)')
# Avoid retired cockpit paddle taps on touch layout; physical keyboard/gamepad unchanged.
swap('r.pointerType==="touch"&&!Pn&&(Pn=!0,ke=!1,Ce())', 'r.pointerType==="touch"&&(!Pn||ke)&&(Pn=!0,ke=!1,Ce())')
swap('let e=Ei(Cn,r.clientX,r.clientY);e&&!T.demo?wt(e):Ce()', 'let e=r.pointerType==="touch"&&rallyTouchMode()?null:Ei(Cn,r.clientX,r.clientY);e&&!T.demo?wt(e):Ce()')
swap('let e=T.demo||rallyReplay?null:Ei(Cn,r.clientX,r.clientY)', 'let e=T.demo||rallyReplay||r.pointerType==="touch"&&rallyTouchMode()?null:Ei(Cn,r.clientX,r.clientY)')
# Old data-key buttons no longer exist; invoke the independent touch installer.
start=s.index('for(let r of document.querySelectorAll("[data-key]"))')
end=s.index('/* RALLY_V85_FIXED_CLOCK */',start)
assert s[start:end].endswith('}}}')
s=s[:start]+'installRallyTouchV103()}'+s[end:]
# Keep QA state consistent with the actual auto setting.
swap('view:cameraName(),auto:Be,brakeAssist','view:cameraName(),auto:rallyEffectiveAuto(),brakeAssist')
data=s.encode();digest=hashlib.sha256(data).hexdigest();entry='rally-'+digest[:16]+'.js'
html=D/'index.html';h=html.read_text()
if '<title>Rally World V102 ' in h:
 assert h.count(old.name)==1
 h=h.replace(old.name,entry).replace('<title>Rally World V102 ','<title>Rally World V103 ')
 h,n=re.subn(r'<div id="touch" hidden>.*?</div>\s*<footer>',(P/'touch.html').read_text()+'<footer>',h,count=1,flags=re.S);assert n==1
 h=h.replace('</style>','\n'+(P/'touch.css').read_text()+'</style>',1)
 h=h.replace('<div class="pause-label">Command reference', '<p class="mobile-control-note">Touch joystick: up = throttle, down = brake / reverse, left / right = steering. Hold HB to lock the rear wheels. Automatic gears.</p><div class="pause-label">Command reference',1)
else: assert '<title>Rally World V103 ' in h and h.count(entry)==1
(D/entry).write_bytes(data);(D/'rally.js').write_bytes(data);html.write_text(h)
print(entry,digest)
