#!/usr/bin/env python3
"""Local Whisper tiny.en is a QA-only recognizer, not speech generation.
Checks short first/last words, numeral normalization and complete note transcripts.
"""
import argparse,json,pathlib,re,subprocess,wave,math,sys
import numpy as np
import torch
from scipy.signal import resample_poly
from transformers import WhisperProcessor,WhisperForConditionalGeneration
PARSER=argparse.ArgumentParser();PARSER.add_argument('--dir',required=True,type=pathlib.Path);PARSER.add_argument('--manifest',required=True,type=pathlib.Path);PARSER.add_argument('--model',required=True,type=pathlib.Path);PARSER.add_argument('--flite-atlas',type=pathlib.Path);PARSER.add_argument('--out',required=True,type=pathlib.Path);PARSER.add_argument('--ids',nargs='+',type=int);PARSER.add_argument('--overrides',type=pathlib.Path);a=PARSER.parse_args();overrides=json.load(open(a.overrides)) if a.overrides else {}
num={'50':'fifty','60':'sixty','100':'one hundred','120':'one hundred twenty','140':'one hundred forty','160':'one hundred sixty','180':'one hundred eighty','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six'}
def norm(t):
 t=t.lower().replace('metres','meters').replace('metre','meter');t=re.sub(r'\b(50|60|100|120|140|160|180|[1-6])\b',lambda m:num[m[0]],t);t=re.sub(r'\b(?:and)\b',' ',t);t=re.sub(r'\b(?:write|rite)\b','right',t);t=re.sub(r'\bhair\s+pin\b','hairpin',t);t=re.sub(r'\b(left|right) (?:to|too)\b',r'\1 two',t);t=re.sub(r'\b(left|right) (?:for|fore)\b',r'\1 four',t);t=re.sub(r'\b(left|right) won\b',r'\1 one',t);t=re.sub(r'\b(?:meters?|m)\b','meters',t);t=re.sub('[^a-z ]',' ',t);return t.split()
def distance(a,b):
 d=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  nd=[i]
  for j,y in enumerate(b,1):nd.append(min(nd[-1]+1,d[j]+1,d[j-1]+(x!=y)))
  d=nd
 return d[-1]
def load_wav(p):
 with wave.open(str(p),'rb')as f:
  x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(np.float32)/32768;rate=f.getframerate()
 if rate!=16000:x=resample_poly(x,16000,rate).astype(np.float32)
 return x
model=WhisperForConditionalGeneration.from_pretrained(a.model,local_files_only=True,use_safetensors=True).eval();processor=WhisperProcessor.from_pretrained(a.model,local_files_only=True);torch.set_num_threads(3);torch.set_num_interop_threads(1)
manifest=json.load(open(a.manifest));results=[]
# Avoid whisper's free-form dialogue prompting; plain scripted ASR on padded speech.
def transcribe(x):
 x=np.pad(x,(round(.20*16000),round(.32*16000)));features=processor(x,sampling_rate=16000,return_tensors='pt').input_features
 with torch.inference_mode():tokens=model.generate(features,max_new_tokens=48,do_sample=False)
 return processor.batch_decode(tokens,skip_special_tokens=True)[0].strip()
for d in sorted(a.dir.iterdir()):
 if not d.is_dir():continue
 for f in sorted(d.glob('*.wav')):
  i=int(f.stem)
  if a.ids and i not in a.ids:continue
  thought=overrides.get(str(i),'ice' if i==999 else manifest['phrases'][str(i)]['text']);x=load_wav(f);r=transcribe(x);e,q=norm(thought),norm(r);row={'voice':d.name,'id':i,'expected':thought,'recognized':r,'edits':distance(e,q),'words':len(e),'first':bool(q and e[0]==q[0]),'last':bool(q and e[-1]==q[-1])};results.append(row);print(json.dumps(row),flush=True)
if a.flite_atlas:
 raw=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(a.flite_atlas),'-f','s16le','-ac','1','-ar','16000','pipe:1']);audio=np.frombuffer(raw,'<i2').astype(np.float32)/32768
 ids=set(x['id'] for x in results if x['id']<999)
 for i in sorted(ids):
  m=manifest['phrases'][str(i)];start=m['sampleOffset'];x=audio[start:start+m['samples']];r=transcribe(x);e,q=norm(m['text']),norm(r);row={'voice':'flite_original','id':i,'expected':m['text'],'recognized':r,'edits':distance(e,q),'words':len(e),'first':bool(q and e[0]==q[0]),'last':bool(q and e[-1]==q[-1])};results.append(row);print(json.dumps(row),flush=True)
summary={}
for voice in sorted(set(x['voice']for x in results)):
 v=[x for x in results if x['voice']==voice];summary[voice]={'utterances':len(v),'exact':sum(x['edits']==0 for x in v),'wordErrors':sum(x['edits'] for x in v),'words':sum(x['words'] for x in v),'firstLastExact':sum(x['first'] and x['last'] for x in v)}
a.out.write_text(json.dumps({'model':a.model.parent.parent.name.replace('models--','').replace('--','/')+' @'+a.model.name+', local QA only','summary':summary,'results':results},indent=2));print(json.dumps(summary),flush=True)
