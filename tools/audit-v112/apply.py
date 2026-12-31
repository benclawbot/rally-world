from pathlib import Path
import sys
root=Path(sys.argv[1])
base=Path(__file__).parent
css='''/* V112: motorsport roadbook pictograms — no dashboard toast. */
#rally-pacenote-v92{position:absolute;top:clamp(65px,11vh,102px);left:50%;transform:translateX(-50%);display:flex;align-items:flex-start;gap:5px;pointer-events:none;z-index:3;isolation:isolate;font-family:Arial,sans-serif}
#rally-pacenote-v92[hidden]{display:none!important}
.pace-sign{--ink:#fff;--accent:#e7a632;position:relative;display:grid;grid-template-columns:1fr auto;align-items:center;gap:0 2px;width:clamp(50px,6.8vw,78px);height:clamp(46px,5.8vw,66px);padding:4px 5px;color:var(--ink);background:#152129f2;border:1.5px solid var(--accent);border-bottom-width:4px;border-radius:4px;box-shadow:0 2px 5px #0008;flex:none;box-sizing:border-box}
.pace-sign svg{display:block;width:100%;height:100%;min-width:0;max-height:50px;overflow:visible}
.pace-sign .pace-grade{font:bold clamp(19px,3vw,29px)/1 Arial,sans-serif;font-variant-numeric:tabular-nums;align-self:end;padding-bottom:1px}
.pace-sign .pace-grade:empty{display:none}
.pace-sign[data-grade="HP"] .pace-grade,.pace-sign[data-grade="SQ"] .pace-grade{font-size:clamp(11px,1.5vw,15px);padding-bottom:2px}
.pace-sign:has(.pace-grade:empty){grid-template-columns:1fr}
.pace-sign[data-grade="1"],.pace-sign[data-grade="2"],.pace-sign[data-grade="HP"],.pace-sign[data-grade="SQ"]{--accent:#ff795a;background:#56251ef5}
.pace-sign[data-grade="3"],.pace-sign[data-grade="4"]{--accent:#ffc34b;background:#51401cf5}
.pace-sign[data-grade="5"],.pace-sign[data-grade="6"]{--accent:#79e3c2;background:#174b3ef5}
.pace-sign[data-kind="hazard"]{--accent:#ffbf48;background:#4b3319f5}
.pace-sign[data-kind="surface"]{--accent:#94d9ec;background:#183d4bf5}
.pace-sign[data-kind="finish"]{--accent:#fff;background:#222b32f5}
.pace-sign[data-next="true"]{width:clamp(50px,5.4vw,65px);height:clamp(41px,4.9vw,57px);opacity:.92}
.pace-sign[data-next="true"] .pace-grade{font-size:clamp(17px,2.6vw,23px)}
.pace-distance{position:relative;display:grid;place-items:center;align-self:stretch;min-width:33px;padding:0 5px;background:#12212bee;border:1px solid #dbe5eab0;border-radius:3px;color:#fff;font:900 clamp(13px,1.8vw,20px)/1 Arial,sans-serif;text-shadow:0 1px 2px #000}
#rally-crest-advice-v88:not([hidden])+#rally-pacenote-v92{top:calc(clamp(75px,15vh,145px) + 60px)}
@media(max-height:500px){#rally-pacenote-v92{top:43px}.pace-sign{height:44px;width:55px}.pace-sign[data-next="true"]{height:39px;width:50px}#rally-crest-advice-v88:not([hidden])+#rally-pacenote-v92{top:112px}}
'''
js=(base/'signs.js').read_text()
def patchRuntime(f):
 s=f.read_text()
 old="caption(cue){const el=this.element();if(!el)return;if(!cue||!this.enabled){el.hidden=true;return;}const text=cue.note.text[0].toUpperCase()+cue.note.text.slice(1);const span=el.querySelector?.('span');if(span&&span.textContent!==text)span.textContent=text;el.setAttribute?.('data-caution',String(cue.note.priority===3));el.hidden=false;}"
 assert s.count(old)==1
 s=s.replace(old,"caption(cue){const el=this.element();if(!el)return;if(!cue||!this.enabled){el.hidden=true;return;}if(el.dataset?.note!==cue.note.text){el.innerHTML=rallyPaceSignsV112(cue.note);el.setAttribute?.('data-note',cue.note.text);el.setAttribute?.('aria-label',cue.note.text);}el.hidden=false;}")
 assert s.count('class RallyPaceGuideV92{')==1
 s=s.replace('class RallyPaceGuideV92{',js+'\nclass RallyPaceGuideV92{')
 f.write_text(s)
patchRuntime(root/'dist/rally.js')
if (root/'tools/pace-notes/pace-runtime.js').exists(): patchRuntime(root/'tools/pace-notes/pace-runtime.js')
f=root/'dist/index.html';s=f.read_text()
a=s.index('#rally-pacenote-v92{'); b=s.index('#pace-settings-v92{',a)
s=s[:a]+css+s[b:]
s=s.replace('@media(max-height:500px){#rally-pacenote-v92{top:48px;padding:5px 10px}#rally-crest-advice-v88:not([hidden])+#rally-pacenote-v92{top:112px}#pace-settings-v92 button{min-height:30px}}','@media(max-height:500px){#pace-settings-v92 button{min-height:30px}}')
old='<aside id="rally-pacenote-v92" hidden aria-label="Co-driver pace note"><b>CO-DRIVER</b><span></span></aside>'
assert s.count(old)==1
s=s.replace(old,'<aside id="rally-pacenote-v92" hidden role="status" aria-live="polite" aria-atomic="true" aria-label="Co-driver pace note"></aside>')
f.write_text(s)
