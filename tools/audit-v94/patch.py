#!/usr/bin/env python3
"""Guarded V94 voice-only replacement on a disposable candidate; never publish.
No route, cue, collision, camera, physics, or menu-music changes.
"""
from pathlib import Path
import json,sys,hashlib,re,shutil
base=Path(__file__).parent.resolve();root=Path(sys.argv[1]);packed=base/'packed-final';doc=root/'docs/pace-notes-v1.json';src=root/'dist/rally.js';old=json.loads(doc.read_text());new=json.loads((packed/'pace-notes-v1.json').read_text());assert len(old['phrases'])==len(new['phrases'])==60 and old['stages']==new['stages'] and sum(len(s['notes'])for s in new['stages'].values())==138
assert all(old['phrases'][k]['text']==new['phrases'][k]['text']for k in old['phrases']);old_file=root/'dist/assets/pace-notes-v1'/old['asset'];new_file=root/'dist/assets/pace-notes-v1'/new['asset'];payload=(packed/new['asset']).read_bytes();assert hashlib.sha256(payload).hexdigest()==new['assetSha256'] and len(payload)==new['assetBytes'];assert hashlib.sha256(old_file.read_bytes()).hexdigest()==old['assetSha256'] and old_file!=new_file
s=src.read_text();pattern=r'const RallyPaceDataV92=(\{[^\n]+\});\nconst rallyPaceClipV92';m=re.search(pattern,s);assert m,'pace data block not found';assert len(re.findall(pattern,s))==1;data=json.loads(m.group(1));old_path='assets/pace-notes-v1/'+old['asset'];new_path='assets/pace-notes-v1/'+new['asset'];assert data['asset']==old_path and data['sampleRate']==old['sampleRate'];assert s.count(old_path)==2,'unexpected voice paths';stage_data=data['stages'];data['asset']=new_path;data['sampleRate']=new['sampleRate'];data['phrases']={k:{'duration':v['duration'],'sampleOffset':v['sampleOffset']}for k,v in new['phrases'].items()};assert data['stages']==stage_data
s=s[:m.start(1)]+json.dumps(data,separators=(',',':'),ensure_ascii=False)+s[m.end(1):];assert s.count(old_path)==1;s=s.replace(old_path,new_path,1);assert s.count(new_path)==2 and old_path not in s
# Longer/conversational hazard phrases reserve 350ms more before a routine call.
# Deterministic stage sweep preserves all 138 calls at <=90km/h and improves the
# worst 90km/h critical post-speech margin (1.954s old -> 2.027s new).
for before,after in [("const prep=duration(n)+busy+(i===this.index?0:duration(earliest))+.8;","const prep=duration(n)+busy+(i===this.index?0:duration(earliest))+1.15;"),("duration(note)+this.active.until-time+.8))","duration(note)+this.active.until-time+1.15))")]:
 assert s.count(before)==1,"unexpected pace scheduler anchor"
 s=s.replace(before,after,1)
# Guard all original metadata/asset identity before any changes. New content-addressed audio only.
src.write_text(s);doc.write_text(json.dumps(new,ensure_ascii=False,separators=(',',':'))+'\n');new_file.write_bytes(payload) # retain old immutable asset for cached previous runtime
tools=root/'tools/pace-notes';tools.mkdir(parents=True,exist_ok=True)
for name in ['synthesize_voicebox.py','pack_voicebox.py','qa_asr.py','repair-map.json','voicebox-environment.txt','VOICEBOX-GENERATION.md','VOICEBOX-PROVENANCE.json','flite-baseline-manifest.json','test-notes.cjs']:
 p=base/name
 if p.exists():shutil.copyfile(p,tools/name)
# Preserve historical V92 origin attribution, explicitly identify current voice.
notice=tools/'CONTENT-SOURCES.md';prior=notice.read_text();assert 'CMU Flite RMS' in prior;notice.write_text('# V94 voice replacement (current)\n\n'+(base/'VOICEBOX-CURRENT-SOURCE.md').read_text()+'\n\n---\n\n# Earlier V92 voice (historical, replaced)\n\n'+prior)
print('Updated only pace voice timing/asset + provenance, previous immutable atlas retained (not referenced by new runtime). New:',new['asset'],len(payload),new['assetSha256'])
