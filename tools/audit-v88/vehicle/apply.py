#!/usr/bin/env python3
"""Guarded, idempotency-checking transform for isolated V86 / V87 source.
Usage: python apply.py SOURCE_ROOT OUTPUT_ROOT
Writes only dist/rally.js, dist/index.html; release supervisor must regenerate
immutable filename, service-worker manifest and snapshot after all patches.
No geometry packs or approved powertrain values changed.
"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
js=(src/'dist/rally.js').read_text();html=(src/'dist/index.html').read_text()
if '/* RALLY_WRC_RECORDS_V88 */' in js: raise SystemExit('Already applied')
def sub(a,b):
 global js
 n=js.count(a)
 if n!=1: raise RuntimeError(f'Expected unique JS anchor, got {n}: {a[:110]}')
 js=js.replace(a,b)
def hsub(a,b):
 global html
 n=html.count(a)
 if n!=1: raise RuntimeError(f'Expected unique HTML anchor, got {n}: {a[:100]}')
 html=html.replace(a,b)
helper=(here/'wrc-integrity.js').read_text()
sub('function Vl(){rallyTape?.seal(T);const full=RallyDamagePrototype.activeMode(T)==="full";',helper+'\nfunction Vl(){rallyTape?.seal(T);const full=RallyDamagePrototype.activeMode(T)==="full";')
sub(' let r=rallyDamageRecordKey(T.c,full?"full":"surface"),e=0;try{e=parseFloat(localStorage.getItem(r))||0,(!e||T.clock<e)&&localStorage.setItem(r,T.clock)}catch{}',
    ' if(!T.c.world){vlWrcResultV88();return;}\n let r=rallyDamageRecordKey(T.c,full?"full":"surface"),e=0;try{e=parseFloat(localStorage.getItem(r))||0,(!e||T.clock<e)&&localStorage.setItem(r,T.clock)}catch{}')
# Both terminal grounded and airborne paths. The actual result state / camera
# is frozen at line-crossing; finished velocity/RPM are real, not a brake or
# impulse. No run-out physics, clock debt or approximate replay footage.
sub('if(this.d>=this.c.length){this.done=true;this.vel=0;this.side=0;this.d=this.c.length}return;',
    'if(this.d>=this.c.length){this.done=true;this.d=this.c.length}return;')
sub('this.d>=this.c.length&&(this.done=!0,this.vel=0,this.side=0,this.d=this.c.length)}// A full six-face',
    'this.d>=this.c.length&&(this.done=!0,this.d=this.c.length)}// A full six-face')
sub('  const recordCourse={stage:it},recordMode=RallyDamagePrototype.getMode(),readPB=legacy=>{try{return Number(localStorage.getItem(rallyDamageRecordKey(recordCourse,recordMode,legacy)))||0}catch{return 0}},pb=readPB(false),legacyPB=readPB(true);\n  V("stage-pb").textContent=(pb>0?Di(pb)+" (fixed clock)":"Not set")+(legacyPB>0?" · legacy "+Di(legacyPB):"");',
    '  const recordCourse={stage:it},recordMode=RallyDamagePrototype.getMode();\n  V("stage-pb").textContent=RallyWRCRecordsV88.describe(recordCourse,recordMode,RallyStage.sedan.id);')
sub('Thread a chain of blind crests in the Finnish forest, pass a yellow farmhouse and brake for the farm junction.',
    'Thread blind Finnish forest crests. Brake before the yellow house brow: 75 km/h is the safer centreline approach. Then follow the farm junction.')
# Separate from V87 Regional Trials hooks in the shared frame loop. The
# HUD guide only reads current WRC state and uses the existing HUD visibility.
sub('}updateRoad(performance.now());',
    '}syncRallyCrestAdviceV88(T,Se||V("garage").open,!!rallyReplay);updateRoad(performance.now());')
hsub('</style>',(here/'crest.css').read_text()+'</style>')
hsub('<div id="toast" hidden></div></main>',
     '<div id="toast" hidden></div><aside id="rally-crest-advice-v88" hidden aria-label="Rally driving note"><b></b><span></span></aside></main>')
hsub('Recovery keeps your time. Brake assist','Recovery keeps your time, but WRC recovered runs have separate records. Brake assist')
hsub('<small>Personal best</small><strong id="stage-pb">','<small>Stage records · current car</small><strong id="stage-pb">')
# Patch authoring definition summary as well (metadata only) so a future
# generator pass cannot undo the documented safer approach.
for name,content in [('dist/rally.js',js),('dist/index.html',html)]:
 target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content)
definitions=src/'tools/stages/definitions.py'
if definitions.exists():
 old=definitions.read_text();new=old.replace('Thread a chain of blind crests in the Finnish forest, pass a yellow farmhouse and brake for the farm junction.','Thread blind Finnish forest crests. Brake before the yellow house brow: 75 km/h is the safer centreline approach. Then follow the farm junction.')
 target=out/'tools/stages/definitions.py';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(new)
print(f'Validated unique anchors; wrote isolated overlay: {out}')

