#!/usr/bin/env python3
"""Guarded co-driver feature patch for a release candidate after V89. No publishing/hashing.
Run from anywhere: python patch.py <candidate-repository-root>.
"""
from pathlib import Path
import sys,json,hashlib,shutil
base=Path(__file__).parent.resolve();root=Path(sys.argv[1]);files={}
content=json.loads((base/'content/pace-notes-v1.json').read_text());asset=content['asset'];relative='assets/pace-notes-v1/'+asset;atlas=(base/'content'/asset).read_bytes();assert hashlib.sha256(atlas).hexdigest()==content['assetSha256'] and len(atlas)<450000
# Keep provenance in a small JSON sidecar; embed only required runtime fields.
data={'asset':relative,'sampleRate':content['sampleRate'],'phrases':{i:{k:v for k,v in x.items() if k in ['duration','sampleOffset']} for i,x in content['phrases'].items()},'stages':{i:[{k:v for k,v in n.items() if k in ['id','at','lastAt','end','priority','text','clip','events']} for n in st['notes']] for i,st in content['stages'].items()}}
# Event details for suffix fallbacks need just the in-game station, clip and text.
for notes in data['stages'].values():
 for n in notes:n['events']=[{k:v for k,v in e.items() if k in ['at','end','priority','text','clip']} for e in n['events']]
module=(base/'pace-runtime.js').read_text().replace('__PACE_DATA__',json.dumps(data,separators=(',',':'),ensure_ascii=False))
def rep(f,a,b):
 s=files.setdefault(f,(root/f).read_text());n=s.count(a)
 if n!=1:raise RuntimeError(f'{f}: expected 1 anchor, found {n}: {a[:110]}')
 files[f]=s.replace(a,b,1)
j='dist/rally.js';h='dist/index.html';sw='dist/sw.js'
rep(j,'var Rn=class{',module+'\nvar Rn=class{')
rep(j,'this.data=null;this.wasInterrupted=false;this.pageMuted=false;', 'this.data=null;this.wasInterrupted=false;this.pageMuted=false;this.pace=new RallyPaceGuideV92(this);this.paceDucked=false;')
rep(j,"addEventListener('pagehide',()=>{this.pageMuted=true;this.send();this.level();});", "addEventListener('pagehide',()=>{this.pageMuted=true;this.pace.gate(false);this.pace.caption(null);this.send();this.level();});")
rep(j,'''  if(!this.node||!this.data)return;
  const d={...this.data,active:this.active(),limiting:this.atLimit};''','''  this.pace.gate(this.active());if(!this.node||!this.data)return;
  const d={...this.data,active:this.active(),limiting:this.atLimit};''')
rep(j,'''  const v=this.active()?.54:0;if(!force&&v===this.volume)return;
  this.volume=v;const c=this.ctx,p=this.gain.gain,now=c.currentTime;
  p.setTargetAtTime(v,now,v?.030:.018);''','''  const active=this.active(),speaking=active&&this.pace.speaking();
  const v=active?.54*(speaking?1-.42*Math.sqrt(this.pace.volume):1):0;if(!force&&v===this.volume)return;
  const duckChange=speaking!==this.paceDucked;this.paceDucked=speaking;
  this.volume=v;const c=this.ctx,p=this.gain.gain,now=c.currentTime;
  p.setTargetAtTime(v,now,v?(duckChange?.075:.030):.018);''')
rep(j,'this.gain.connect(guard);guard.connect(c.destination);this.live=false;this.volume=undefined;', 'this.gain.connect(guard);guard.connect(c.destination);this.pace.attach(c,guard);this.live=false;this.volume=undefined;this.paceDucked=false;')
rep(j,"if(c.state==='interrupted'||c.state==='suspended'){this.wasInterrupted=true;return;}", "if(c.state==='interrupted'||c.state==='suspended'){this.wasInterrupted=true;this.pace.gate(false);return;}")
# Later sound toggles halt voice independently of the caption UI.
rep(j,'''  this.muted=!this.muted;
  this.send();''','''  this.muted=!this.muted;if(this.muted)this.pace.gate(false);
  this.send();''')
rep(j,'''const tyres=e.c?.stage&&rallyStageTyres(e.c.stage,e.d);if(tyres)this.data.tyres=tyres;rallySceneState(this.data,e);
  if(this.live)this.send();this.level();''','''const tyres=e.c?.stage&&rallyStageTyres(e.c.stage,e.d);if(tyres)this.data.tyres=tyres;rallySceneState(this.data,e);
  this.pace.update(e,!!paused||this.pageMuted||document.hidden,!this.muted);
  if(this.live)this.send();this.level();''')
# Cues start fresh on restart; replay seek/reset baseline flows through Rn.update.
rep(j,'if(rallyReplay)replayExit(false);T.reset(r);rallyTape=', 'if(rallyReplay)replayExit(false);T.reset(r);ee.pace.reset();rallyTape=')
rep(j,'function Ce(){let r=T.demo,replaying=!!rallyReplay;syncCameraPanel();syncDamageUI();', 'function Ce(){let r=T.demo,replaying=!!rallyReplay;syncCameraPanel();syncDamageUI();ee.pace.syncUI(!!T.c.world);')
rep(j,'installReplayUI();installCameraPanel();installHandlingSettings();installGraphicsUI();', 'installReplayUI();installCameraPanel();installHandlingSettings();installGraphicsUI();ee.pace.installUI();')
rep(j,'"damage-pause","steering-sensitivity","handling-balance","handling-reset"]', '"damage-pause","pace-enabled-v92","pace-volume-v92","steering-sensitivity","handling-balance","handling-reset"]')
# This one original voice atlas is included only in WRC explicit saved-drive manifests.
rep(j,r'/^world-geometry-worker-[\da-f]+\.js$/.test(p)?u.href:null;',r'/^world-geometry-worker-[\da-f]+\.js$/.test(p)||/^assets\/pace-notes-v1\/pace-voice-[a-f0-9]{16}\.ogg$/.test(p)?u.href:null;')
rep(j,'''   if(RallyWorld.enabled()){const worker=url(rallyGeometryWorkerFileV85);if(worker)shared=Array.from(new Set([...shared,worker]))}
   const urls=''','''   if(RallyWorld.enabled()){const worker=url(rallyGeometryWorkerFileV85);if(worker)shared=Array.from(new Set([...shared,worker]))}
   else{const voice=url("'''+relative+'''");if(voice)shared=Array.from(new Set([...shared,voice]))}
   const urls=''')
rep(sw,'no unrelated tour stages, audio, or third-party content.', 'no unrelated tour stages, arbitrary audio, or third-party content.')
rep(sw,r'/^world-geometry-worker-[a-f0-9]{16}\.js$/.test(p))',r'/^world-geometry-worker-[a-f0-9]{16}\.js$/.test(p)||/^assets\/pace-notes-v1\/pace-voice-[a-f0-9]{16}\.ogg$/.test(p))')
# Compact caption stays separate from existing vehicle HUD and authored crest advice.
rep(h,'/* V89 RALLY ATLAS — one immersive map, one purposeful driving panel. */','''#rally-pacenote-v92{position:absolute;top:clamp(72px,13vh,124px);left:50%;transform:translateX(-50%);width:max-content;max-width:min(86vw,440px);padding:7px 15px;text-align:center;background:#101b22d9;border:1px solid #ffffff2a;border-left:3px solid #8cc9df;color:#fff;border-radius:4px;box-shadow:0 4px 12px #0005;pointer-events:none;z-index:3;font:700 clamp(13px,1.35vw,18px)/1.22 Arial,sans-serif}
#rally-pacenote-v92 b{display:block;color:#a6d9e8;font:700 9px var(--mono);letter-spacing:.13em;margin-bottom:3px}#rally-pacenote-v92[data-caution="true"]{border-left-color:#ffd255;background:#2c251bdc}#rally-pacenote-v92[data-caution="true"] b{color:#ffd255}
#rally-crest-advice-v88:not([hidden])+#rally-pacenote-v92{top:calc(clamp(75px,15vh,145px) + 60px)}
#pace-settings-v92{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:0 0 6px;padding:0;border:0;min-width:0}#pace-settings-v92[hidden]{display:none}#pace-settings-v92 button{min-height:37px;font-size:12px;background:#1b252d}#pace-settings-v92 button:disabled{opacity:.5}#pace-settings-v92 small{grid-column:1/-1;color:#c5d1d6;font-size:10px;line-height:1.2}
@media(max-height:500px){#rally-pacenote-v92{top:48px;padding:5px 10px}#rally-crest-advice-v88:not([hidden])+#rally-pacenote-v92{top:112px}#pace-settings-v92 button{min-height:30px}}
/* V89 RALLY ATLAS — one immersive map, one purposeful driving panel. */''')
rep(h,'<aside id="rally-crest-advice-v88" hidden aria-label="Rally driving note"><b></b><span></span></aside></main>', '<aside id="rally-crest-advice-v88" hidden aria-label="Rally driving note"><b></b><span></span></aside><aside id="rally-pacenote-v92" hidden aria-label="Co-driver pace note"><b>CO-DRIVER</b><span></span></aside></main>')
rep(h,'        <fieldset class="handling-settings"><legend>03 / Handling</legend>', '''        <fieldset id="pace-settings-v92" hidden aria-label="Co-driver settings"><button class="secondary" id="pace-enabled-v92" type="button" aria-pressed="true">Co-driver: On</button><button class="secondary" id="pace-volume-v92" type="button">Voice: 75%</button><small>Spoken notes + captions. 1 = tight, 6 = fast. Voice 0% keeps captions only.</small></fieldset>
        <fieldset class="handling-settings"><legend>03 / Handling</legend>''')
# Source/docs and compact audio asset, no original raw PCM published.
for f,s in files.items():(root/f).write_text(s)
adir=root/'dist/assets/pace-notes-v1';adir.mkdir(parents=True,exist_ok=True);(adir/asset).write_bytes(atlas)
(root/'docs').mkdir(exist_ok=True);shutil.copyfile(base/'content/pace-notes-v1.json',root/'docs/pace-notes-v1.json')
t=root/'tools/pace-notes';t.mkdir(parents=True,exist_ok=True);shutil.copyfile(base/'build_notes.py',t/'build_notes.py');shutil.copyfile(base/'pace-runtime.js',t/'pace-runtime.js')
for test in ['test-notes.cjs','drive-notes.cjs','test-offline-voice.cjs','native-voice.cjs']:shutil.copyfile(base/test,t/test)
if (base/'CONTENT-SOURCES.md').exists():shutil.copyfile(base/'CONTENT-SOURCES.md',t/'CONTENT-SOURCES.md')
print('Patched',', '.join(files),relative,len(atlas),'bytes')
