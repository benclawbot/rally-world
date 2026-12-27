#!/usr/bin/env python3
"""Compile original pace calls from Rally World's actual packed centerlines.
Offline renderer: FFmpeg/libflite CMU RMS voice. No external audio or model downloads.
Usage: python build_notes.py <repo-with-dist> <output-directory>
"""
import argparse, gzip, hashlib, json, math, pathlib, re, struct, subprocess, wave, itertools
import numpy as np

NUMBER=['zero','one','two','three','four','five','six']
# Caution and surface changes reflect authored course metadata, not historic WRC notes.
SURFACE={
 'fir-pass':('wet tarmac',[]),
 'ouninpohja':('gravel',[]),
 'fafe':('gravel', [('tarmac', 'back to gravel')]),
 'monte-lerno':('rough gravel',[]),
 'turini-entrevaux':('tarmac',[('caution ice','back to tarmac')]),
 'vargasen':('snow',[('caution ice','back to snow')]),
 'panzerplatte':('tarmac',[('grip improves','slippery tarmac')]),
 'sweet-lamb':('wet gravel',[('caution water splash','back to gravel')]),
}
AUTHORED={
 'ouninpohja':{170:'caution crest',565:'caution crest slow'},
 'fafe':{1763:'caution jump'}, 'monte-lerno':{825:'caution jump'},
 'vargasen':{985:'caution crest'},'sweet-lamb':{620:'caution jump'},
}

def sha(x):return hashlib.sha256(x).hexdigest()
def get_stages(dist):
 src=(dist/'rally.js').read_text();cat=json.loads(re.search(r'const catalogue=(\[\{.*?\}\]);',src).group(1));assets=dist/'assets';f=assets/'course.json';b=f.read_bytes();c=json.loads(b);yield 'fir-pass',c,{'id':'fir-pass','typ':'fir','zones':[],'marks':[]},sha(b)
 for st in cat:
  f=assets/'stage-tour'/st['pack'];b=f.read_bytes();assert sha(b)==st['sha'],st['id'];r=gzip.decompress(b);n=struct.unpack_from('<I',r,8)[0];c=json.loads(r[20:20+n])['course'];yield st['id'],c,st,sha(b)

def build_stage(id,course,stage,source_hash):
 road=np.array(course['road']);L=course['length'];assert road.shape[0]>=L+100
 heading=np.unwrap(road[:,3]);z=road[:,2];# 12m centered derivative, smooths 1m jitter without changing geometry.
 ks=(heading[12:]-heading[:-12])/12;k=np.pad(ks,(6,6),mode='edge');kz=np.pad((z[24:]-2*z[12:-12]+z[:-24])/144,(12,12),mode='edge')
 # Hysteresis via fixed sign/entry threshold; same-sign short breaks stay one corner.
 sign=np.where(k>0.0034,1,np.where(k<-0.0034,-1,0));runs=[];d=0
 while d<L:
  side=int(sign[d+50]);
  if side==0:d+=1;continue
  a=d;b=d;d+=1;gap=0
  while d<L:
   v=int(sign[d+50]);
   if v==side:b=d;gap=0
   elif v==-side:break
   else:
    gap+=1
    if gap>10:break
   d+=1
  if b-a<10:continue
  delta=heading[b+50]-heading[a+50];local=np.abs(k[a+50:b+51]);p90=float(np.quantile(local,.90));peak=float(local.max());
  if abs(delta)<.16 or p90<.0044 or np.sign(delta)!=side:continue
  # In-world rating, 1 tight -> 6 fast, based on actual smoothed curvature.
  grade=next((i+1 for i,t in enumerate([.036,.025,.0175,.012,.007]) if p90>=t),6)
  apex=a+int(np.argmax(local));direction='right' if side>0 else 'left';hairpin=abs(delta)>2.04 and p90>.023
  head=f'hairpin {direction}' if hairpin else f'{direction} {NUMBER[grade]}'
  # Opening turns/tightening sections deserve truthful warning only with sustained change.
  third=max(4,len(local)//3);start=float(np.quantile(local[:third],.80));late=float(np.quantile(local[third:],.92));
  tightens=(not hairpin and grade<=4 and late>start*1.65 and late-start>.009 and b-a>=36 and apex>a+third)
  speech=head+(' tightens' if tightens else '')
  runs.append(dict(at=a,end=b,apex=apex,text=speech,type='turn',grade=0 if hairpin else grade,direction=direction,delta=round(float(delta),5),curvature=round(p90,6),tightens=tightens,priority=2 if hairpin or grade<=2 else 1))
 # Explicit hazards where author marked jumps/crests, plus measured local convex relief.
 warnings=[]
 for at,text in AUTHORED.get(id,{}).items():
  warnings.append(dict(at=at,end=at+6,apex=at,text=text,type='crest',priority=3,verticalCurvature=round(float(kz[at+50]),6),source='authored mark'))
 for idx in range(50,L+50):
  at=idx-50
  if kz[idx]>-.0065 or kz[idx]>min(kz[max(0,idx-20):idx+21]):continue
  if any(abs(at-w['at'])<45 for w in warnings):continue
  warnings.append(dict(at=at,end=at+6,apex=at,text='caution crest' if kz[idx]<-.012 else 'crest',type='crest',priority=3 if kz[idx]<-.012 else 2,verticalCurvature=round(float(kz[idx]),6),source='measured relief'))
 surface,changes=SURFACE[id];zones=stage.get('zones',[])
 for i,(a,b,f) in enumerate(zones):
  if not changes:continue
  enter,leave=changes[min(i,len(changes)-1)]
  short=(b-a)<72 and ('ice' in enter or 'water' in enter)
  if short and 'ice' in enter:enter+=f' for {int(round((b-a)/10)*10)} meters'
  warnings.append(dict(at=a,end=b if short else a+f,apex=a,text=enter,type='surface',priority=3 if enter.startswith('caution') else 2,source='authored grip zone'))
  if not short:warnings.append(dict(at=b-f,end=b,apex=b-f,text=leave,type='surface',priority=2,source='authored grip zone'))
 # A stage start information note and final flying-finish call, not part of live preview.
 events=[dict(at=0,end=0,apex=0,text=surface,type='start',priority=1,source='stage metadata'),*runs,*warnings,dict(at=L,end=L,apex=L,text='finish',type='finish',priority=2,source='stage finish')]
 events.sort(key=lambda e:(e['at'],-e['priority']))
 # Combine tightly spaced call entrances, chronological sequence. Keep at most 3 events
 # per group; very short third events are reconsidered by the runtime urgency planner.
 groups=[]
 for e in events:
  if groups and len(groups[-1])<3 and e['at']-groups[-1][0]['at']<=38 and e['type']!='finish' and groups[-1][0]['type']!='start':groups[-1].append(e)
  else:groups.append([e])
 # Generate repeated complete phrases, not stitched words. Long straight distances are
 # based on the end of one corner to the next entrance; omit misleading intermediate hazards.
 out=[]
 for i,g in enumerate(groups):
  if len(g)>=2:
   join=' into ' if all(x['type']=='turn' for x in g) else ', '
   text=join.join(x['text'] for x in g)
  else:text=g[0]['text']
  # Distances after a plain corner: only add on clear long gaps, round to 20m.
  gap=(groups[i+1][0]['at']-max(x['end'] for x in g)) if i+1<len(groups) else 0
  if len(g)==1 and g[0]['type']=='turn' and gap>=90:
   distance=min(400,int(round(gap/20)*20));text+=f', {distance} meters'
  out.append(dict(id=i,at=g[0]['at'],lastAt=g[-1]['at'],end=max(x['end'] for x in g),priority=max(x['priority'] for x in g),text=text,events=g))
 return dict(id=id,length=L,sourceSha256=source_hash,notes=out)

def synthesize(phrase, scratch):
 # Full utterance synthesis enables prosody across combinations; no reused third-party voice clips.
 textfile=scratch/'phrase.txt';out=scratch/'phrase.wav';textfile.write_text(phrase+'\n')
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i',f'flite=textfile={textfile}:voice=rms','-af','atempo=1.12,highpass=f=105,lowpass=f=5200,acompressor=threshold=0.16:ratio=2.2:attack=4:release=90','-ac','1','-ar','16000','-c:a','pcm_s16le',str(out)],check=True)
 with wave.open(str(out),'rb') as w:assert w.getnchannels()==1 and w.getframerate()==16000 and w.getsampwidth()==2;x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
 # Trim long synthesis padding but retain 35ms shoulders; 6ms edge fades avoid clicks.
 a=np.flatnonzero(np.abs(x)>.006);assert len(a)>0,phrase;lo=max(0,int(a[0])-560);hi=min(len(x),int(a[-1])+561);x=x[lo:hi].copy();rms=float(np.sqrt(np.mean(x*x)));peak=float(np.max(np.abs(x)));gain=min(.75/max(.001,peak),.135/max(.001,rms));x*=gain;n=min(96,len(x)//2);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);return np.round(x*32767).astype('<i2')

def main():
 p=argparse.ArgumentParser();p.add_argument('repository',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--notes-only',action='store_true');args=p.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
 stages={i:build_stage(i,c,s,h) for i,c,s,h in get_stages(args.repository/'dist')};phrases=sorted({t for st in stages.values() for n in st['notes'] for t in [n['text'],*(e['text'] for e in n['events'])]});data={'version':1,'gradeLegend':'1 tightest, 6 fastest, hairpin separate. Original fictional in-game route calls, not real WRC roadbooks.','sampleRate':16000,'voice':'CMU Flite RMS (offline synthetic), FFmpeg mono intercom EQ','stages':stages,'phrases':{}}
 for st in stages.values():
  for n in st['notes']:
   n['clip']=phrases.index(n['text'])
   for e in n['events']:e['clip']=phrases.index(e['text'])
 if not args.notes_only:
  scratch=out/'scratch';scratch.mkdir(exist_ok=True);samples=[];offset=0;pad=np.zeros(640,dtype='<i2')
  for i,t in enumerate(phrases):
   x=synthesize(t,scratch);data['phrases'][str(i)]={'text':t,'sampleOffset':offset,'samples':len(x),'duration':round(len(x)/16000,6),'rms':round(float(np.sqrt(np.mean((x.astype(np.float32)/32768)**2))),6),'peak':round(float(np.max(np.abs(x.astype(np.float32)/32768))),6)};samples.extend([x,pad]);offset+=len(x)+len(pad)
  atlas=out/'pace-voice-v1.wav';with_wave=wave.open(str(atlas),'wb');with_wave.setnchannels(1);with_wave.setsampwidth(2);with_wave.setframerate(16000);with_wave.writeframes(np.concatenate(samples).tobytes());with_wave.close();packed=out/'pace-voice-v1.ogg';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(atlas),'-map_metadata','-1','-c:a','libopus','-b:a','32k','-vbr','constrained','-application','voip','-frame_duration','20','-fflags','+bitexact',str(packed)],check=True);raw=packed.read_bytes();data['assetSha256']=sha(raw);data['assetBytes']=len(raw);data['asset']='pace-voice-'+data['assetSha256'][:16]+'.ogg';data['codec']='Opus mono 32 kb/s, 16k source';packed.rename(out/data['asset']);atlas.rename(scratch/'atlas-uncompressed.wav')
 (out/'pace-notes-v1.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
 for id,st in stages.items():print(id,len(st['notes']),'notes',sum(x['priority']>=3 for x in st['notes']),'cautions')
 print('Unique utterances',len(phrases),'packed bytes',data.get('assetBytes'))
if __name__=='__main__':main()
