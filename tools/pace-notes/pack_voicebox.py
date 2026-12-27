#!/usr/bin/env python3
"""Replace only pace-note voice data, preserve every route/caption/cue index.
Inputs are WAVs from official Voicebox backend. No downloaded music.
"""
import argparse,json,hashlib,pathlib,wave,subprocess,re,shutil
import numpy as np
from scipy.signal import butter,sosfiltfilt
SR=24000

def read(p):
 with wave.open(str(p),'rb')as f:
  assert f.getframerate()==SR and f.getnchannels()==1 and f.getsampwidth()==2
  return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(np.float32)/32768

def process(x):
 # Warm speech rather than synthetic radio grit: light rumble removal, keep upper consonants.
 x=sosfiltfilt(butter(2,[80,7500],btype='bandpass',fs=SR,output='sos'),x).astype(np.float32)
 # Keep 60ms shoulders outside the detectable speech, not a cut through weak consonants.
 win=240;rms=np.array([np.sqrt(np.mean(x[i:i+win]**2))for i in range(0,len(x),win)]);active=np.flatnonzero(rms>.0028);assert len(active)>0
 lo=max(0,active[0]*win-1440);hi=min(len(x),(active[-1]+1)*win+1440);x=x[lo:hi].copy()
 # Light 1.65:1 compression at -18dBFS, short peak protection, no pitch shift/time stretch.
 # 5ms attack and 85ms release envelope preserve words. Float before final PCM quantization.
 env=0.;aa=1-np.exp(-1/(.005*SR));ar=1-np.exp(-1/(.085*SR));threshold=.125;ratio=1.65
 for i,s in enumerate(x):
  amp=abs(float(s));env+=(amp-env)*(aa if amp>env else ar)
  if env>threshold:x[i]*=(threshold/env)**(1-1/ratio)
 peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)));gain=min(3.2,.132/max(.001,rms));x*=gain
 # Rare plosive peaks get a smooth knee, not full-phrase volume loss.
 mag=np.abs(x);hot=mag>.60;x[hot]=np.sign(x[hot])*(.60+.16*np.tanh((mag[hot]-.60)/.16))
 n=min(len(x)//2,120);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);return np.rint(x*32767).astype('<i2')

def wav(p,x,sr=SR):
 with wave.open(str(p),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(x.astype('<i2').tobytes())

def mp3(p,x):
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','s16le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','80k',str(p)],input=x.astype('<i2').tobytes(),check=True)

def main():
 p=argparse.ArgumentParser();p.add_argument('--manifest',type=pathlib.Path,required=True);p.add_argument('--raw',type=pathlib.Path,required=True);p.add_argument('--options',type=pathlib.Path,required=True);p.add_argument('--repairs',type=pathlib.Path);p.add_argument('--repair-map',type=pathlib.Path);p.add_argument('--flite-atlas',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--bitrate',default='32k');p.add_argument('--headroom-db',type=float,default=-2.0);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 data=json.load(open(a.manifest));original=json.loads(json.dumps(data));phrases=data['phrases'];assert len(phrases)==60;repairs=json.load(open(a.repair_map)) if a.repair_map else {};voice='bm_lewis';processed=a.out/'processed'/voice;processed.mkdir(parents=True,exist_ok=True);samples=[];offset=0;pad=np.zeros(round(.040*SR),dtype='<i2');bank=[]
 for i in range(60):
  q=phrases[str(i)];source=(a.repairs if str(i) in repairs and a.repairs else a.raw)/voice/f'{i:03d}.wav';assert source.exists(),source;y=np.rint(process(read(source)).astype(np.float32)*10**(a.headroom_db/20)).astype('<i2');wav(processed/f'{i:03d}.wav',y);text=q['text'];x=y.astype(np.float32)/32768;q.update({'sampleOffset':offset,'samples':len(y),'duration':round(len(y)/SR,6),'rms':round(float(np.sqrt(np.mean(x*x))),6),'peak':round(float(np.max(np.abs(x))),6)});q['spokenText']=repairs.get(str(i),text);q['rawSha256']=hashlib.sha256(source.read_bytes()).hexdigest();samples.extend([y,pad]);offset+=len(y)+len(pad);bank.append(y)
 assert all(data['phrases'][str(i)]['text']==original['phrases'][str(i)]['text']for i in range(60));assert data['stages']==original['stages'] and sum(len(s['notes'])for s in data['stages'].values())==138
 raw=a.out/'voicebox-working.wav';wav(raw,np.concatenate(samples));packed=a.out/'voicebox-encoded.ogg';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(raw),'-map_metadata','-1','-c:a','libopus','-b:a',a.bitrate,'-vbr','constrained','-application','voip','-frame_duration','20','-fflags','+bitexact',str(packed)],check=True);b=packed.read_bytes();data.update({'sampleRate':SR,'voice':'Voicebox Kokoro 82M preset Lewis (bm_lewis), British English neural speech; original game pace calls','assetSha256':hashlib.sha256(b).hexdigest(),'assetBytes':len(b),'codec':f'Opus mono {a.bitrate}b/s, 24k source','encodeHeadroomDb':a.headroom_db,'voiceboxCommit':'3448b18eb769349bf64a1e54737aa368a1446678','voiceboxBackend':'backend.backends.kokoro_backend.KokoroTTSBackend.generate','model':'hexgrad/Kokoro-82M','modelRevision':'f3ff3571791e39611d31c381e3a41a3af07b4987','modelSha256':'496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4','preset':'bm_lewis','presetSha256':'b5204750dcba01029d2ac9cec17aec3b20a6d64073c579d694a23cb40effbd0e','modelLicense':'Apache-2.0','localeAdapter':'en-gb→b; official Voicebox backend generate unchanged','torch':'2.10.0+cpu','seed':314159})
 data['asset']='pace-voice-'+data['assetSha256'][:16]+'.ogg';packed.rename(a.out/data['asset']);(a.out/'pace-notes-v1.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
 # Identical comparison script, equal processing/padding. Original Flite clips are project-owned speech.
 texts=['left six','caution jump','crest','hairpin right, 100 meters','left three, crest, right four','caution ice for 50 meters'];ids=[next(int(i)for i,q in phrases.items()if q['text']==t)for t in texts];gap=np.zeros(round(.34*SR),dtype='<i2');prefix=np.zeros(round(.10*SR),dtype='<i2');old_sr=original['sampleRate'];old_audio=np.frombuffer(subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(a.flite_atlas),'-f','s16le','-ac','1','-ar',str(SR),'pipe:1']),'<i2');old=[old_audio[round(original['phrases'][str(i)]['sampleOffset']*SR/old_sr):round((original['phrases'][str(i)]['sampleOffset']+original['phrases'][str(i)]['samples'])*SR/old_sr)]for i in ids]
 def sequence(parts):return np.concatenate([prefix,*[s for clip in parts for s in (clip,gap)]])
 before=sequence(old);after=sequence([bank[i]for i in ids]);mp3(a.out/'Flite-original.mp3',before);mp3(a.out/'Voicebox-Lewis.mp3',after);mp3(a.out/'Before-After-CoDriver.mp3',np.concatenate([before,np.zeros(round(.8*SR),dtype='<i2'),after]))
 for other in ['bm_george','bm_daniel']:
  parts=[process(read(a.options/other/f'{i:03d}.wav'))for i in ids];mp3(a.out/f'Voicebox-{other.split("_")[1].title()}.mp3',sequence(parts))
 (a.out/'sample-transcript.txt').write_text('Before: existing Flite. After: selected actual Voicebox Kokoro Lewis. Same cue meaning and order; short Crest is spoken Crest ahead for clarity.\n'+'\n'.join(texts)+'\n')
 print(json.dumps({'asset':data['asset'],'bytes':len(b),'utterances':len(phrases),'liveNotes':sum(len(s['notes'])for s in data['stages'].values()),'maxDuration':max(x['duration']for x in phrases.values()),'minRms':min(x['rms']for x in phrases.values()),'maxPeak':max(x['peak']for x in phrases.values()),'totalAtlasSeconds':offset/SR,'repairs':repairs}),flush=True)
if __name__=='__main__':main()
