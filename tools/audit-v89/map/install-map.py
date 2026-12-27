#!/usr/bin/env python3
"""Guarded, layout-only V89 motorsport-atlas shell on V87/V88 production."""
from pathlib import Path
import sys,re
base=Path(__file__).parent
p=Path(sys.argv[1]);h=Path(sys.argv[2]) if len(sys.argv)>2 else p.with_name('index.html');s=p.read_text();html=h.read_text()
if '/* RALLY_ATLAS_V89 */' in s:raise SystemExit('Atlas already integrated')
def sub(a,b):
 global s
 n=s.count(a)
 if n!=1:raise RuntimeError(f'{n} matches {a[:160]}')
 s=s.replace(a,b,1)
def ht(a,b):
 global html
 n=html.count(a)
 if n!=1:raise RuntimeError(f'{n} matches html {a[:160]}')
 html=html.replace(a,b,1)
# Preserve the actual six car choices and eight event options; move inputs, not recreate IDs.
start=html.index('<section id="world-map-panel"');end=html.index('</section>',start)+10;old=html[start:end]
def one(pattern):
 m=re.findall(pattern,old,re.S)
 if len(m)!=1:raise RuntimeError('Expected exactly one control: '+pattern)
 return m[0]
car=one(r'(<select id="world-map-car".*?</select>)');trial=one(r'(<select id="regional-trial-select".*?</select>)');mode=one(r'(<select id="regional-trial-mode".*?</select>)');diff=one(r'(<select id="regional-trial-difficulty".*?</select>)')
markup=(base/'atlas.html').read_text().replace('@@CAR@@',car).replace('@@TRIAL@@',trial).replace('@@MODE@@',mode).replace('@@DIFF@@',diff)
for i in re.findall(r'\bid="([^"]+)"',old):
 if len(re.findall(r'\bid="'+re.escape(i)+'"',markup))!=1:raise RuntimeError('Missing or duplicated control '+i)
ht(old,markup)
ht('</style></head>',(base/'atlas.css').read_text()+'\n</style></head>')
# A/B planner renders only in free drive; update actual route/controls unchanged.
sub('function overlay(canvas,view){\n  const c=canvas.getContext','function overlay(canvas,view,show=true){\n  const c=canvas.getContext')
sub('c.save();c.lineJoin=c.lineCap=\'round\';\n  if(plan){',"c.save();c.lineJoin=c.lineCap='round';\n  if(show&&plan){")
sub("mark(start,'A',gold);if(finish)mark(finish,'B',blue);","if(show){mark(start,'A',gold);if(finish)mark(finish,'B',blue);}")
# The map points are visible in both modes. Keep selected route amber only in race view.
sub('function render(canvas,view){if(!world)return;const o=stateForPick()','function render(canvas,view,showRoute=true){if(!world)return;const o=stateForPick()')
sub("if(chosen){ctx.beginPath();chosen.route.points", "if(showRoute&&chosen){ctx.beginPath();chosen.route.points")
sub('ctx.lineWidth=8;ctx.stroke();ctx.strokeStyle=\'#ffcf65\';ctx.lineWidth=4;ctx.stroke();',"ctx.lineWidth=7;ctx.stroke();ctx.strokeStyle='#ffcf65';ctx.lineWidth=3.6;ctx.stroke();")
sub('const [x,y]=xy(t.start);if(x<0||y<0||x>canvas.width||y>canvas.height)continue;pins.push({id:t.id,x,y});ctx.beginPath();ctx.arc(x,y,(t===chosen?11:9.5)*markerScale,0,Math.PI*2);ctx.fillStyle=t===chosen?', 'const [x,y]=xy(t.start);if(x<0||y<0||x>canvas.width||y>canvas.height)continue;const selected=showRoute&&t===chosen;pins.push({id:t.id,x,y});ctx.beginPath();ctx.arc(x,y,(selected?13:10.5)*markerScale,0,Math.PI*2);ctx.fillStyle=selected?')
sub("ctx.strokeStyle=t===chosen?'#fff0c7':'#d6f6ff';", "ctx.strokeStyle=selected?'#fff0c7':'#d6f6ff';")
sub("ctx.fillStyle=t===chosen?'#18223b':'#fff';", "ctx.fillStyle=selected?'#18223b':'#fff';")
sub('let p=null,nearest=14.5;', 'let p=null,nearest=18;')
# Draw a distinctive compact waypoint with actual flag geometry, not an emoji
# dependent on platform fonts. The point corresponds to the road coordinate.
sub("ctx.beginPath();ctx.arc(x,y,(selected?13:10.5)*markerScale,0,Math.PI*2);ctx.fillStyle=selected?'#ffcf65':'#087da4';ctx.fill();ctx.strokeStyle=selected?'#fff0c7':'#d6f6ff';ctx.lineWidth=1.5*markerScale;ctx.stroke();ctx.fillStyle=selected?'#18223b':'#fff';ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold '+(12*markerScale)+'px Arial';ctx.fillText(t.type==='Hill climb'?'▲':'T',x,y+markerScale*.7);", """ctx.save();ctx.translate(x,y);ctx.scale(markerScale,markerScale);const r=selected?13:11, cy=-5,fill=selected?'#ffcf65':t.surface==='gravel'?'#c95424':t.surface==='snow'?'#dfeaf1':'#087da4',ink=selected||t.surface==='snow'?'#142b3a':'#fff';ctx.beginPath();ctx.moveTo(0,12);ctx.bezierCurveTo(-3,6,-r,3,-r,cy);ctx.arc(0,cy,r,Math.PI,0,false);ctx.bezierCurveTo(r,3,3,6,0,12);ctx.closePath();ctx.fillStyle=fill;ctx.shadowColor='#030c1466';ctx.shadowBlur=selected?8:3;ctx.fill();ctx.shadowBlur=0;ctx.strokeStyle=selected?'#fff6d8':'#e2f5fc';ctx.lineWidth=1.6;ctx.stroke();ctx.fillStyle=ink;if(t.type==='Hill climb'){ctx.beginPath();ctx.moveTo(-5,-1);ctx.lineTo(0,-11);ctx.lineTo(6,-1);ctx.closePath();ctx.fill();}else{ctx.fillRect(-6,-11,1.8,12);ctx.fillRect(-3.7,-10,8.5,6.6);ctx.fillStyle=fill;ctx.fillRect(.55,-10,4.25,3.3);ctx.fillRect(-3.7,-6.7,4.25,3.3);}ctx.restore();""")
# Split data across game-like labels, not a row of tiny bookkeeping text.
sub("const condition=T.c.world&&current()?.trial===chosen?current().rules.condition:null;el('regional-trial-info').textContent=", "const condition=T.c.world&&current()?.trial===chosen?current().rules.condition:null;el('atlas-race-name').textContent=chosen.name;el('atlas-race-region').textContent=chosen.region.toUpperCase()+' / '+(chosen.type==='Hill climb'?'HILL CLIMB':'TIME TRIAL');el('atlas-race-distance').textContent=(chosen.length/1000).toFixed(2)+' km';el('atlas-race-surface').textContent=chosen.surface.toUpperCase();el('atlas-race-relief').textContent=(chosen.elevation>=0?'+':'')+Math.round(chosen.elevation)+' m';el('regional-trial-info').textContent=")
sub("(chosen.length/1000).toFixed(2)+' km · '+chosen.surface+' · '+(chosen.elevation>=0?'+':'')+Math.round(chosen.elevation)+' m · Closed course · T sprint / ▲ climb'+(condition?' · '+condition:'');}}", "'Closed course · No traffic'+(condition?' · '+condition:'');}}")
# Use a single stateful navigator with a visible controls list. Keyboard and pad
# retain original meanings; selection of a pin is never a launch event itself.
sub('const WorldMenu=(()=>{\n let cursor=null', '/* RALLY_ATLAS_V89 */\nconst WorldMenu=(()=>{\n let atlasMode="drive",atlasLastTrial=null,driveCursor=null;\n let cursor=null')
anchor=' function viewport(){const h=.5/zoom'
sub(anchor,''' function atlasHint(){V("map-pad-help").textContent=padCommandsV85?"D-pad browse · A select · B map":atlasMode==='race'?"Stick move · X choose pin · Y controls · A race":"Stick move · X place · Y controls · A drive";}
 function atlasTab(mode,redraw=true,keepCursor=false){
  if(mode==='race'&&atlasMode!=='race'){driveCursor=cursor&&{...cursor};atlasLastTrial=null;}
  if(mode==='drive'&&atlasMode!=='drive'&&!keepCursor&&driveCursor){cursor={...driveCursor};if(zoom>1)zoomCenter=RallyWorld.get().worldToMap(cursor.x,cursor.z);}
  atlasMode=mode;const isRace=mode==='race';V('atlas-drive-pane').hidden=isRace;V('atlas-race-pane').hidden=!isRace;V('atlas-tab-drive').setAttribute('aria-pressed',String(!isRace));V('atlas-tab-race').setAttribute('aria-pressed',String(isRace));V('world-map-panel').dataset.atlasMode=mode;V('atlas-map-mode').textContent=isRace?'REGIONAL RACES':'FREE DRIVE';atlasHint();if(redraw)draw();
 }
 function chooseCursor(){const w=RallyWorld.get(),q=w.worldToMap(cursor.x,cursor.z),v=viewport(),b=canvas.getBoundingClientRect();if(RegionalTrialsUI.pick(canvas,{clientX:b.left+(q.u-v.u)/v.size*b.width,clientY:b.top+(q.v-v.v)/v.size*b.height})){atlasTab('race',false);atlasLastTrial=null;draw();return;}atlasTab('drive',false,true);RallyNav.pick(cursor);draw();}
 function atlasGo(){if(atlasMode==='race'){if(!V('regional-trial-arm').disabled)V('regional-trial-arm').click();}else RallyNav.apply(spawn,close);}
'''+anchor)
sub('function draw(){if(!opened)return;const w=RallyWorld.get();globalThis.WorldGeography.drawMap(canvas,w,{selected:cursor,terrainImage});', '''function draw(){if(!opened)return;const w=RallyWorld.get();if(atlasMode==='race'){const id=V('regional-trial-select').value;if(id!==atlasLastTrial){const t=RallyRegionalTrials.get(w,id);if(t){cursor={x:t.start.x,z:t.start.z};if(zoom>1)zoomCenter=w.worldToMap(cursor.x,cursor.z);}atlasLastTrial=id;}}globalThis.WorldGeography.drawMap(canvas,w,{selected:cursor,terrainImage});''')
sub('RallyNav.overlay(canvas,viewport());RegionalTrialsUI.render(canvas,viewport());','RallyNav.overlay(canvas,viewport(),atlasMode===\'drive\');RegionalTrialsUI.render(canvas,viewport(),atlasMode===\'race\');')
sub('V("world-map-location").textContent=s.region+" · "+s.surface.toUpperCase()+" · "+Math.round(s.height)+" m";}', 'V("world-map-location").textContent=s.region+" · "+s.surface.toUpperCase()+" · "+Math.round(s.height)+" m";V("atlas-map-region").textContent=s.region.toUpperCase();V("atlas-map-elevation").textContent=Math.round(s.height)+" M";}')
sub('RallyNav.setup(w);RegionalTrialsUI.setup(w);RegionalTrialsUI.openMap();RallyNav.begin(cursor,draw);canvas.focus?.();draw();}', 'RallyNav.setup(w);RegionalTrialsUI.setup(w);RegionalTrialsUI.openMap();RallyNav.begin(cursor,draw);atlasMode="drive";atlasLastTrial=null;driveCursor={...cursor};atlasTab(RegionalTrialsUI.current()?"race":"drive",false);canvas.focus?.();draw();}')
# Focus order respects visible pane. Keep original free-drive command order for
# pad navigation; tab controls are themselves reachable via same command mode.
old='const c=[V("world-map-back"),V("nav-from"),V("nav-to"),V("nav-reset"),V("nav-snap"),V("world-map-home"),V("world-map-zoom-out"),V("world-map-zoom-in"),V("world-map-car"),canvas,V("gv-start"),...RegionalTrialsUI.ids.map(V),V("world-map-spawn")].filter(b=>!b.disabled&&!b.hidden)'
sub(old,'const c=[V("world-map-back"),V("world-map-home"),V("world-map-zoom-out"),V("world-map-zoom-in"),canvas,V("atlas-tab-drive"),V("atlas-tab-race"),V("world-map-car"),...atlasActionIds().map(V),V("gv-start")].filter(b=>!b.disabled&&!b.hidden)')
sub('else if(e.code==="Space"){RallyNav.pick(cursor);draw()}else RallyNav.apply(spawn,close);','else if(e.code==="Space"){chooseCursor()}else atlasGo();')
sub("function mapActionsV85(){return ['nav-from','nav-to','nav-reset','nav-snap','world-map-zoom-out','world-map-zoom-in','world-map-car','gv-start',...RegionalTrialsUI.ids,'world-map-spawn','world-map-back','world-map-home'].map(V).filter(e=>e&&!e.disabled&&!e.hidden)}", "function atlasActionIds(){return atlasMode==='race'?RegionalTrialsUI.ids:['nav-from','nav-to','nav-reset','nav-snap','world-map-spawn'];}\n function mapActionsV85(){return [...atlasActionIds(),'world-map-zoom-out','world-map-zoom-in','world-map-car','gv-start','world-map-back','world-map-home','atlas-tab-drive','atlas-tab-race'].map(V).filter(e=>e&&!e.disabled&&!e.hidden)}")
sub('V(\'map-pad-help\').textContent=padCommandsV85?\'Commands: D-pad moves • A selects • B returns to map\':\'Map: stick moves • X places • A drives • Y commands • triggers zoom\'','atlasHint()')
sub('function padFocusV85(dir=0){\n  if(!padCommandsV85){canvas?.focus?.();return}\n  const a=mapActionsV85();if(!a.length)return;const i=a.indexOf(document.activeElement);a[(i<0?dir<0?a.length-1:0:(i+dir+a.length)%a.length)]?.focus?.({preventScroll:true});\n }', "let atlasPadFocus=null;\n function padFocusV85(dir=0){\n  atlasPadFocus?.removeAttribute('data-atlas-focus');atlasPadFocus=null;\n  if(!padCommandsV85){canvas?.focus?.();return}\n  const a=mapActionsV85();if(!a.length)return;const i=a.indexOf(document.activeElement),n=a[(i<0?dir<0?a.length-1:0:(i+dir+a.length)%a.length)];atlasPadFocus=n;n?.setAttribute('data-atlas-focus','true');n?.focus?.({preventScroll:true});n?.scrollIntoView?.({block:'nearest',inline:'nearest'});\n }")
sub('function close(){if(!opened)return;opened=false;V("world-map-panel").hidden=true;', 'function close(){if(!opened)return;opened=false;atlasPadFocus?.removeAttribute("data-atlas-focus");atlasPadFocus=null;V("world-map-panel").hidden=true;')
sub('if(edges[0]){if(!padCommandsV85)RallyNav.apply(spawn,close);','if(edges[0]){if(!padCommandsV85)atlasGo();')
sub('if(edges[2]){if(padCommandsV85)toggle();RallyNav.pick(cursor);draw();return}', 'if(edges[2]){if(padCommandsV85)toggle();chooseCursor();return}')
sub('if(RegionalTrialsUI.pick(el,e)){draw();return;}const b=el.getBoundingClientRect();cursor=fromScreen', 'if(RegionalTrialsUI.pick(el,e)){atlasTab("race",false);atlasLastTrial=null;draw();return;}atlasTab("drive",false,true);const b=el.getBoundingClientRect();cursor=fromScreen')
# Decode the high-resolution map only when opened; WRC-only players never
# allocate the atlas texture. Subsequent map opens reuse the decoded image.
sub('function install(){if(typeof Image!=="undefined"&&globalThis.WorldGeography.loadMapTerrain)globalThis.WorldGeography.loadMapTerrain().then(im=>{terrainImage=im;if(opened)draw()}).catch(()=>{});V("drive").onclick=open;', 'let atlasTerrainJob=null;function ensureAtlasTerrain(){if(!terrainImage&&!atlasTerrainJob&&typeof Image!=="undefined"&&globalThis.WorldGeography.loadMapTerrain){atlasTerrainJob=globalThis.WorldGeography.loadMapTerrain().then(im=>{terrainImage=im;if(opened)draw()}).catch(()=>{}).finally(()=>{atlasTerrainJob=null;});}}function install(){V("drive").onclick=open;')
sub('function open(){if(opened)return;wasPaused=Se;', 'function open(){if(opened)return;ensureAtlasTerrain();wasPaused=Se;')
sub('RegionalTrialsUI.markup(draw,spawn,close);V("world-map-back").onclick=close;', 'RegionalTrialsUI.markup(draw,spawn,close);V("atlas-tab-drive").onclick=()=>atlasTab("drive");V("atlas-tab-race").onclick=()=>atlasTab("race");if(typeof ResizeObserver!=="undefined")new ResizeObserver(()=>{if(opened)draw()}).observe(V("world-map-canvas"));V("world-map-back").onclick=close;')
p.write_text(s);h.write_text(html);print('Integrated V89 atlas menu with existing map/navigation, safe focus, all regional starts and gamepad controls')
