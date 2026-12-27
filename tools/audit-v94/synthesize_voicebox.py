#!/usr/bin/env python3
"""Synthesize Rally World original pace notes with actual jamiepine Voicebox Kokoro backend.
Use official Voicebox repo + CPU Torch, never an external TTS service.
"""
import argparse,asyncio,json,hashlib,time,pathlib,os,sys,re,wave
import numpy as np
import torch
# The actual upstream backend only maps en -> American phonemizer. For its built-in
# British voices, the adapter passes correct en-gb -> b; no model/backend code replaced.
from backend.backends.kokoro_backend import KokoroTTSBackend,LANG_CODE_MAP,KOKORO_VOICES
LANG_CODE_MAP['en-gb']='b'

NUMBERS={'50':'fifty','60':'sixty','100':'one hundred','120':'one hundred twenty','140':'one hundred forty','160':'one hundred sixty','180':'one hundred eighty'}
def read_text(t):
 return re.sub(r'\b(50|60|100|120|140|160|180)\b',lambda m: NUMBERS[m.group(0)],t[0].upper()+t[1:],flags=0).replace('crest slow','crest, slow')+'.'
def wav(path,y,sr):
 with wave.open(str(path),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(np.rint(np.clip(y,-1,1)*32767).astype('<i2').tobytes())

def stats(y,sr):
 y=np.asarray(y,dtype=np.float32);assert y.ndim==1 and len(y)>sr*.14 and np.all(np.isfinite(y));v=np.abs(y);peak=float(v.max());rms=float(np.sqrt(np.mean(y*y)));assert peak>.01 and rms>.002
 # Estimate speech-bearing interval and pause structure, not subjective voice quality.
 n=round(sr*.02);w=np.array([np.sqrt(np.mean(y[i:i+n]**2))for i in range(0,len(y)-n+1,n)]);nz=np.flatnonzero(w>.009);assert len(nz)
 return dict(samples=len(y),rate=sr,duration=len(y)/sr,rms=rms,peak=peak,leadingQuietMs=int(nz[0]*20),trailingQuietMs=int((len(w)-1-nz[-1])*20),nonQuietFraction=float(np.mean(w>.009)))

async def main():
 p=argparse.ArgumentParser();p.add_argument('--manifest',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--voices',nargs='+',default=['bm_george','bm_lewis','bm_daniel']);p.add_argument('--all',action='store_true');p.add_argument('--ids',nargs='+',type=int);p.add_argument('--overrides',type=pathlib.Path);args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
 d=json.load(open(args.manifest));overrides=json.load(open(args.overrides)) if args.overrides else {};choices={v[0] for v in KOKORO_VOICES};assert set(args.voices)<=choices
 texts=['left six','caution jump','crest','ice','finish','caution ice for 50 meters','hairpin right, 100 meters','left three, crest, right four','right five, caution crest slow','wet tarmac']
 ids=args.ids or ([int(i)for i in d['phrases']] if args.all else [int(i)for i,x in d['phrases'].items()if x['text'] in texts]);
 # One short standalone 'ice' test outside shipped bank to challenge known Kokoro limitation.
 if not args.all and 999 not in ids:ids.append(999)
 torch.set_num_threads(3);torch.set_num_interop_threads(1);b=KokoroTTSBackend();assert b.__class__.__module__=='backend.backends.kokoro_backend' and b.device=='cpu';await b.load_model();print('loaded official backend',b.__class__.__module__,b.device,flush=True)
 results=[]
 for voice in args.voices:
  target=args.out/voice;target.mkdir(exist_ok=True)
  for i in ids:
   t='ice' if i==999 else d['phrases'][str(i)]['text'];script=overrides.get(str(i),read_text(t));start=time.perf_counter();y,sr=await b.generate(script,{'voice_type':'preset','preset_engine':'kokoro','preset_voice_id':voice},language='en-gb',seed=314159);q=stats(y,sr);f=target/f'{i:03d}.wav';wav(f,y,sr);r={'voice':voice,'id':i,'caption':t,'spokenText':script,'wallSeconds':time.perf_counter()-start,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),**q};results.append(r);print(json.dumps(r),flush=True)
 (args.out/'synthesis.json').write_text(json.dumps({'backend':'backend.backends.kokoro_backend.KokoroTTSBackend.generate','locale':'en-gb→b','seed':314159,'results':results},indent=2))
if __name__=='__main__':asyncio.run(main())
