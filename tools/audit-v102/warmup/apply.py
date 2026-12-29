"""Rally World V102: reuse completed PC vegetation warmup plans.
Usage: python3 apply.py <runtime.js> [<output.js>]; no assets/dependencies.
Only the Open World prefetch scheduler changes. Does not warm shaders twice.
"""
from pathlib import Path
import sys

def patch(s):
    if "pcPlanSettledV102" in s:
        raise ValueError("already patched")
    changes=[
        ("pcTodo=[],pcVisible=[];\n const pcReady=", "pcTodo=[],pcVisible=[],pcPlanSettledV102=false;\n const pcReady="),
        (" function pcPlan(){\n  pcTodo=[];pcVisible=[];", " function pcPlan(){\n  pcPlanSettledV102=false;pcTodo=[];pcVisible=[];"),
        ("if(pcDirty||Math.hypot(cx-pcLastX,cz-pcLastZ)>=28)pcPlan();\n  const canWorker=", "if(pcDirty||Math.hypot(cx-pcLastX,cz-pcLastZ)>=28)pcPlan();\n  // Once the full prefetch ring is resident, its visible subset is also ready.\n  // pcPlan invalidates this proof before every tile/position/eviction replan.\n  if(!boot&&pcPlanSettledV102)return;\n  const canWorker="),
        ("  const until=pcTick()+(boot?4.5:1.2);", "  if(!boot&&!pcJobs.size){pcPlanSettledV102=true;return;}\n  const until=pcTick()+(boot?4.5:1.2);"),
        ("function pcVisualReady(){\n  if(!pcActive||pcBootMode)return true;let missing=0;", "function pcVisualReady(){\n  if(!pcActive||pcBootMode||(pcPlanSettledV102&&!pcDirty))return true;let missing=0;"),
    ]
    for a,b in changes:
        if s.count(a)!=1:
            raise ValueError(f"Missing or nonunique V101 warmup anchor {a[:72]!r}")
        s=s.replace(a,b)
    return s

if __name__=="__main__":
    p=Path(sys.argv[1]); q=Path(sys.argv[2]) if len(sys.argv)>2 else p
    with p.open("r",encoding="utf-8",newline="") as f: old=f.read()
    with q.open("w",encoding="utf-8",newline="") as f: f.write(patch(old))
