#!/usr/bin/env python3
"""Patch GraphicsSettings in a passed V101-derived runtime. Does not touch a repo.
Usage: python3 patch_governor.py input.js output.js . Compatible with other disjoint patches.
"""
from pathlib import Path
import argparse

GUARD = """ // V102: measure an ordinary desktop Auto scale cut before keeping it.
 // Use frame pacing, not a claim about CPU/GPU attribution. Reuse the already
 // sorted 9-frame history: the trimmed mean sees repeated missed vsyncs without
 // letting one upload/OS spike dominate. No timing query or new sample array.
 function verifyScaleCut(state,next,p,ordered,ms,urgent){
  const from=state.scale,cut=next.scale<from;
  let g=state.scaleTrial;
  if(urgent)return next; // Never delay or reverse the legacy emergency response.
  if(g?.phase&&g.at!==from)g=null; // External scale/reset invalidates an old trial.
  if(!g&&!cut)return next;
  const clock=(g?state.scaleClock||0:0)+Math.min(ms,100);
  function cost(){const last=ordered.length-1;let total=0;for(let i=1;i<last;i++)total+=ordered[i];return total/Math.max(1,last-1);}
  function keep(watch){next.scaleTrial=watch;next.scaleClock=clock;return next;}
  function trial(base,at,baseline,backoff,phase){
   return {phase,base,at,baseline,backoff,skip:8,start:0,n:0,sum:0,first:0};
  }
  if(g&&!g.phase){
   if(next.scale>from)return next; // Stable headroom can still raise quality.
   if(!cut)return keep(g);
   // Original slow/missed-frame trigger is necessary too; one spike never
   // unlocks a trial. A materially worse workload deserves a fresh check.
   if(clock<g.until&&cost()<g.baseline*1.28){
    next.scale=from;next.cooldown=0;return keep(g);
   }
  }
  if(!g||!g.phase){
   if(!cut||next.msaa!==state.msaa)return next;
   return keep(trial(from,next.scale,cost(),g?.backoff||60000,1));
  }
  if(next.scale!==from)next.cooldown=0; // The proposed resize never happened.
  next.scale=from; // No ordinary second cut or raise before the A/B is complete.
  if(g.skip>0)return keep({...g,skip:g.skip-1,start:clock});
  const n=g.n+1,sum=g.sum+cost();
  if(n<16||clock-g.start<800)return keep({...g,n,sum});
  const recent=sum/n;
  if(!g.first)return keep({...g,n:0,sum:0,first:recent,start:clock});
  const observed=Math.max(g.first,recent);
  // A linear scale step buys less pixel work at higher scales. Preserve a
  // smaller but stable gain there, or a transition all the way to the target.
  const share=Math.min(.08,Math.max(.035,.35*(1-(from/g.base)**2)));
  if(observed<=g.baseline-Math.max(.75,g.baseline*share)||
    (g.baseline>p.target*1.04&&observed<=p.target*1.025))return next;
  // A GPU missing every other vblank can remain at 33ms after one small cut.
  // Probe one extra bounded step on that plateau before calling it no gain.
  const vblank=2*p.target,repeat=Math.abs(g.baseline-vblank)<1.7&&
   Math.abs(g.first-vblank)<1.7&&Math.abs(recent-vblank)<1.7;
  const lower=Math.max(p.min,Math.round((from-.08)*100)/100);
  if(g.phase===1&&repeat&&lower<from){
   next.scale=lower;next.cooldown=90;return keep(trial(g.base,lower,g.baseline,g.backoff,2));
  }
  next.scale=g.base;next.cooldown=90;next.slow=next.fast=next.severe=next.repeatMiss=0;
  return keep({phase:0,baseline:g.baseline,until:clock+g.backoff,backoff:Math.min(480000,g.backoff*2)});
 }
"""
def patch(text):
    start=text.index('globalThis.GraphicsSettings=(()=>{')
    stop=text.index('\n})();',start)
    s=text[start:stop]
    if 'function verifyScaleCut(' in s:
        raise ValueError('V102 scale guard already present')
    old=' function step(state,ms,visible=true){'
    urgent='  severe=sample>p.target*2.7?severe+1:0;'
    ret='  return{scale,avg,slow,fast,severe,msaa,cooldown,rawHistory,repeatMiss};'
    for token in (old,urgent,ret):
        if s.count(token)!=1:
            raise ValueError('V101 graphics guard anchor missing/ambiguous: '+token)
    s=s.replace(old,GUARD+old).replace(urgent,urgent+'\n  const urgent=severe>=3;')
    s=s.replace(ret,'  const next={scale,avg,slow,fast,severe,msaa,cooldown,rawHistory,repeatMiss};\n  return p.boost?verifyScaleCut(state,next,p,ordered,sample,urgent):next;')
    return text[:start]+s+text[stop:]
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path);parser.add_argument('output',type=Path)
    a=parser.parse_args()
    a.output.write_text(patch(a.input.read_text()))
