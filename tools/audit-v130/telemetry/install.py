#!/usr/bin/env python3
"""Apply standalone telemetry/UI edits to a Rally World runtime and HTML. No terrain or physics changes."""
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('runtime');p.add_argument('html');p.add_argument('--out-runtime');p.add_argument('--out-html');a=p.parse_args()
here=Path(__file__).resolve().parent
r=Path(a.runtime).read_text();h=Path(a.html).read_text()
def rep(s,x,y,count=1):
    n=s.count(x)
    if n!=count: raise ValueError(f'expected {count}, got {n}: {x[:130]}')
    return s.replace(x,y)
def segment(s,begin,end,repl):
    i=s.index(begin);j=s.index(end,i+len(begin));return s[:i]+repl+s[j:]
r=segment(r,' function openAnalysis(){',' function download(){',(here/'telemetry-functions.js').read_text())
r=rep(r,'dialog.innerHTML=\'<small>STAGE / SESSION ANALYSIS</small><h2 id="rw124-analysis-title">Telemetry</h2><p id="rw124-analysis-summary"></p><canvas id="rw124-analysis-chart" width="620" height="195" aria-label="Speed, accelerator and brake traces"></canvas><div class="rw124-key"><span style="color:#ffcc62">SPEED</span><span style="color:#62e6e0">THROTTLE</span><span style="color:#ff7674">BRAKE</span></div><p id="rw124-analysis-note"></p><p><small>Browser CSV export only; no network or UDP stream.</small></p><div class="rw124-actions"><button id="rw124-telemetry-download" type="button">Export CSV</button><button id="rw124-analysis-close" type="button">Close</button></div>\';document.body.appendChild(dialog);stopDialogKeys(dialog);get("rw124-telemetry-download").onclick=download;get("rw124-analysis-close").onclick=()=>dialog.close();', 'dialog.innerHTML=`'+(here/'telemetry-markup.html').read_text().strip()+'`;document.body.appendChild(dialog);stopDialogKeys(dialog);installAnalysisUI();get("rw124-telemetry-download").onclick=download;get("rw124-analysis-close").onclick=()=>dialog.close();')
r=rep(r,'#rw124-telemetry-overlay canvas{display:block;width:100%;height:auto;margin:4px 0}', '#rw124-telemetry-overlay canvas{position:static;inset:auto;display:block;width:100%;height:auto;margin:4px 0}')
r=rep(r,'@media(max-width:680px){#rw124-telemetry-overlay{width:146px;top:64px;left:8px;padding:5px}.rw124-key{font-size:9px;gap:4px}}','@media(max-width:680px){#rw124-telemetry-overlay{width:146px;top:64px;left:8px;padding:5px}.rw124-key{font-size:9px;gap:4px}}\n'+(here/'telemetry.css').read_text())
r=rep(r,'if(scope==="telemetry-v124")return ["rw124-telemetry-download","rw124-analysis-close"].map(V).filter(b=>b&&!b.hidden&&!b.disabled);','if(scope==="telemetry-v124")return ["rw124-analysis-close","rw124-analysis-scrub","rw124-telemetry-download"].map(V).filter(b=>b&&!b.hidden&&!b.disabled&&(typeof b.getClientRects!=="function"||b.getClientRects().length>0));')
r=rep(r,'else if(x&&padMenu.focus?.id?.startsWith("comp-")&&padMenu.focus.options?.length)', 'else if(x&&scope==="telemetry-v124"&&padMenu.focus?.id==="rw124-analysis-scrub"){const el=padMenu.focus;el.value=String(Y(Number(el.value)+Math.sign(x)*Math.max(1,Math.round(Number(el.max)/120)),Number(el.min),Number(el.max)));el.dispatchEvent?.(new Event("input",{bubbles:true}));}\n  else if(x&&padMenu.focus?.id?.startsWith("comp-")&&padMenu.focus.options?.length)')
r=rep(r,'else if(scope==="pause"&&handlingIds.includes(padMenu.focus?.id))','else if(scope==="telemetry-v124"&&padMenu.focus?.id==="rw124-analysis-scrub")showPadFocus(movePadFocus(items,"down"),scope);\n  else if(scope==="pause"&&handlingIds.includes(padMenu.focus?.id))')
r=rep(r,'("ADVANCED CHAMPIONSHIP · "+text+(current?" · Reserved: "+setNames[current]:"")+". Mode and tyre set fixed for this stage.")','("Tyres · "+text+(current?" · Reserved: "+setNames[current]:""))')
r=rep(r,'("Campaign allocation · "+text):("Advanced championship allocation · "+allocationLine({allocation:initialSets})+". Auto selects suitable tyres; allocation is used only after a completed stage.")','("Tyres · "+text):("Championship tyres · "+allocationLine({allocation:initialSets}))')
r=rep(r,'stage.condition+" · authored starting conditions"','stage.condition')
r=rep(r,'"Next 3 min · rain "+range("rain")+" · snow "+range("snow")+" · "+forecast.start.phase+" · indicative moisture intensity"','"3 min · Rain "+range("rain")+" · Snow "+range("snow")+" · "+forecast.start.phase')
r=rep(r,'<p>Calibrate any compatible controller exposed by your browser. Your device is identified locally; keyboard and standard gamepads retain their normal mappings when wheel mode is disabled.</p>','')
r=rep(r,'<p><small>Wheel/accelerator/brake input requires browser Gamepad API support. Native HID force commands and arbitrary directional force feedback are not supported. Road feedback uses an exposed rumble actuator only. Mouse or keyboard can navigate menus.</small></p>','')
r=rep(r,'Browser rumble actuator exposed; native directional force feedback is not provided.','Rumble available · no native force feedback')
r=rep(r,'No browser rumble actuator exposed. Native directional force feedback is not provided.','Rumble unavailable · no native force feedback')
r=rep(r,'Select a device and begin the guided wheel + pedal calibration.','Select a controller to calibrate.')
h=rep(h,'<p id="stage-summary"></p>','<p id="stage-summary" hidden></p>')
h=rep(h,'<small>Advanced mode models tyre condition, brakes, engine heat, water and setup. Two spare wheels per run. Enable Full damage for collision-induced punctures.</small>','<small>2 spare wheels · Full damage enables punctures.</small>',2)
h=rep(h,'<legend>Advanced vehicle setup (next run)</legend>','<legend>Next run setup</legend>',2)
h=rep(h,'<p>Take a breath. Tune the car. Return to the road.</p>','')
h=rep(h,'<p class="pause-advice"><b>Driver notes</b><span>Auto allows shift overrides. Hold the brake alone at a stop to reverse; after launch revving, reverse waits briefly. In manual, shift down from 1st and use throttle. Recovery keeps your time, but WRC recovered runs have separate records. Brake assist modulates pressure; off gives direct braking and wheel lock.</span></p>','')
h=rep(h,'<p>Free roam or race the clock.</p>','')
h=rep(h,'<p class="home-setup-hint">Change driving settings before starting a run.</p>','')
h=rep(h,'<small>576 km² · Explore &amp; race rivals</small>','<small>576 km² · Free drive</small>')
h=rep(h,'<small>8 stages · Recce &amp; championship</small>','<small>8 stages · Championship</small>')
h=rep(h,'<div class="atlas-side-kicker">01 / EXPLORE</div><h2>Make your own road.</h2><p class="atlas-pane-copy">Pick any starting point. Add a destination or just see where the road takes you.</p>','<h2>Route</h2>')
h=rep(h,'<small>Spoken notes + captions. 1 = tight, 6 = fast. Voice 0% keeps captions only.</small>','<small>Voice 0% · captions only.</small>')
h=rep(h,'Left: slower steering / more understeer. Right: quicker / more oversteer.<span class="pause-pad-tip"> Joypad: ← / → adjust, ↑ / ↓ move.</span>','Less ← · → More<span class="pause-pad-tip"> · D-pad adjusts</span>')
h=rep(h,'<small>Optional effects may reduce FPS. Auto leaves heavy passes off; use settings to choose them individually.</small>','<small>Optional · may reduce FPS.</small>')
h=rep(h,'Record a 2-minute normal-play performance test. Nothing is uploaded.','2-minute performance test · local only')
h=rep(h,'<small>Saved for this view</small>','')
h=rep(h,'<small>Stage records · current car</small>','<small>Personal best</small>')
# Retain all existing control IDs and stateful elements. Group original HTML
# into four mutually exclusive panes without duplicating or cloning controls.
import re
i=h.index('<div id="menu" hidden role="dialog"')
j=h.index('<section id="finish-cinema"',i)
block=h[i:j]
def cut(x,y):
    st=block.index(x);en=block.index(y,st+len(x));return block[st:en]
race=cut('<div class="actions pause-race">','<section id="career-recce-controls"').strip()
essential=[]
for id in ["resume","recover","restart","regional-trial-exit"]:
    m=re.search(r'<button[^>]*id="'+id+r'"[^>]*>.*?</button>',race,re.S)
    assert m,id
    essential.append(m[0]);race=race.replace(m[0],"")
recce=cut('<section id="career-recce-controls"','<section id="career-ghost-controls"')
ghost=cut('<section id="career-ghost-controls"','<div class="pause-label">Setup')
setup=cut('<div class="actions pause-setup">','</section>\n      <section class="pause-reference"')
reference=cut('<section class="pause-reference"','</section>\n    </div>\n  </article>')+'</section>'
tabs=''.join('<button type="button" id="pause-tab-'+k+'" aria-pressed="'+str(k=="race").lower()+'" aria-controls="pause-pane-'+k+'">'+label+'</button>' for k,label in [("race","Race"),("setup","Car setup"),("data","Race data"),("controls","Controls")])
new='''<div id="menu" hidden role="dialog" aria-modal="true" aria-labelledby="pause-title">
<article class="pause-shell">
<div class="pause-heading"><div><div class="stamp">RALLY WORLD</div><h1 id="pause-title">Paused<span aria-hidden="true">.</span></h1></div><span id="pause-context-v130"></span></div>
<div class="actions pause-essential">'''+''.join(essential)+'''</div>
<nav class="pause-tabs-v130" aria-label="Pause categories">'''+tabs+'''</nav>
<div class="pause-columns"><section class="pause-main" aria-label="Pause menu options">
<section class="pause-pane-v130" id="pause-pane-race" aria-label="Race">
<div class="pause-label">Race &amp; world</div>'''+race+recce+'''</section>
<section class="pause-pane-v130" id="pause-pane-setup" aria-label="Car setup" hidden>
<div class="pause-label">Driving &amp; graphics</div>'''+setup+'''</section>
<section class="pause-pane-v130" id="pause-pane-data" aria-label="Race data" hidden>
<div class="pause-label">Telemetry &amp; ghost</div><div class="actions" id="pause-data-actions"></div>'''+ghost+'''</section>
<section class="pause-pane-v130" id="pause-pane-controls" aria-label="Controls" hidden>
<div class="pause-label">Input</div><div class="actions" id="pause-control-actions"></div>'''+reference+'''</section>
</section></div></article></div>
'''
h=h[:i]+new+h[j:]
r=rep(r,'const pause=document.querySelector(".pause-setup"),preview=', 'const pause=get("pause-data-actions"),controls=get("pause-control-actions"),preview=')
r=rep(r,'addButton(pause,"rw124-wheel-pause","Wheel setup",openWheel);','addButton(controls,"rw124-wheel-pause","Wheel setup",openWheel);')
r=rep(r,'function Hl(){RallyInputTelemetryV124.install();','function Hl(){RallyInputTelemetryV124.install();installPauseTabsV130();')
r=rep(r,'function rt(r){if(!r&&rallyContextV95.active)return;', (here/'pause-functions.js').read_text()+'\nfunction rt(r){if(r&&!Se)setPauseTabV130("race");if(!r&&rallyContextV95.active)return;')
r=rep(r,'scope==="pause"?["resume","rw124-wheel-pause",','scope==="pause"?["resume","recover","restart","regional-trial-exit",...pauseTabsV130.map(k=>"pause-tab-"+k),"rw124-wheel-pause",')
# Avoid duplicate ID references in gamepad navigation.
r=rep(r,'"rw124-analysis-pause","recover","restart","regional-trial-exit","watch"','"rw124-analysis-pause","watch"')
# The existing getClientRects gate excludes hidden tab ancestors in real browsers.
# Append presentation rules to the main stylesheet, not a secondary isolated block.
at=h.index('</style>');h=h[:at]+'\n'+(here/'menu.css').read_text()+'\n'+(here/'pause.css').read_text()+'\n'+h[at:]
Path(a.out_runtime or a.runtime).write_text(r);Path(a.out_html or a.html).write_text(h)
print('Telemetry chart, modal and concise menu copy updated; physics and terrain untouched.')
