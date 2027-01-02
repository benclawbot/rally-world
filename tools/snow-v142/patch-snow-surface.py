#!/usr/bin/env python3
from pathlib import Path
import sys
def patch(s):
    def rep(a,b,count=1):
        nonlocal s
        if s.count(a)!=count:raise ValueError(f"Expected {count} anchors, got {s.count(a)}: {a[:100]}")
        s=s.replace(a,b)
    # Shared Open World (not WRC) winter road shader, preserves climate inputs.
    rep(""" float shoulder=smoothstep(width*.77,width*1.01,lateral+.19*(wear-.5));
 float powder=smoothstep(.12,.83,.42+.52*wear+.32*(chip-.5)+.32*shoulder-.61*bed);""",""" float shoulder=smoothstep(width*.77,width*1.01,lateral+.19*(wear-.5));
 // V142: swept carriageway and junction aprons retain compacted, granular
 // snow even on a sunny freezing day. Only the verge remains deep powder.
 float churn=smoothstep(.24,.78,.61*chip+.39*wear);
 float powder=smoothstep(.20,.96,.27+.46*wear+.30*(chip-.5)+.38*shoulder*apron-.70*bed);
 if(!verge)powder*=.46+.24*apron;""")
    rep(""" vec3 fresh=vec3(.86,.91,.95)*(.91+.20*chip+.08*(wear-.5));
 vec3 compressed=mix(vec3(.59,.65,.69),vec3(.79,.83,.86),.20+.73*wear);
 vec3 ice=mix(vec3(.41,.50,.57),vec3(.68,.75,.80),chip);
 vec3 dirty=mix(vec3(.275,.238,.195),vec3(.57,.55,.51),wear)*(.86+.28*chip);
 vec3 snowy=mix(compressed,fresh,powder);""",""" // Preserve the scan's micro relief and base variation in the snow itself.
 // Bounded encoded diffuse values leave headroom for the real sunny light;
 // do not turn either road or powder into a clipped white emissive plane.
 float grain=clamp(.50+.86*(chip-.5)+.34*(landLuma(base)-.72),0.,1.);
 vec3 fresh=vec3(.755,.80,.84)*(.82+.32*grain+.12*(wear-.5));
 vec3 compressed=mix(vec3(.46,.50,.53),vec3(.65,.70,.74),.20+.60*churn);
 compressed*=.86+.28*grain;
 vec3 ice=mix(vec3(.37,.45,.50),vec3(.57,.64,.69),chip);
 vec3 dirty=mix(vec3(.275,.238,.195),vec3(.55,.53,.49),wear)*(.86+.28*chip);
 vec3 snowy=mix(compressed,fresh,powder);
 snowy=mix(snowy,mix(compressed,ice,.36),bed*.36);""")
    # Road sample reuses the existing packed scan read for true snow.
    rep(" float chip=worldScan(q*.53,1).g;",""" float chip=snow>.5?worldScan(landCross*q*.67+vec2(.23*sin(q.y*.073+q.x*.037),.19*sin(q.x*.083-q.y*.031)),5).g:worldScan(q*.53,1).g;""")
    rep("  int tile=asphalt>.5?0:(snow>.5?4:(worldRoadB.x>.5?2:(worldRoadA.w>.5?10:1)));",
        "  int tile=asphalt>.5?0:(snow>.5?(C.r<0.?23:4):(worldRoadB.x>.5?2:(worldRoadA.w>.5?10:1)));")
    rep("  vec2 coords=landTurn*q*(asphalt>.5?.52:.41)+vec2(.095*wearMask,-.063*chip);",
        """  vec2 coords=landTurn*q*(asphalt>.5?.52:.41)+vec2(.095*wearMask,-.063*chip);
  // Fresh powder's real normal atlas has no wheel channels; use only on
  // snow aprons (negative width identifies junction mesh). The existing
  // compacted road's normal atlas stays on actual road lanes.
  if(snow>.5&&C.r<0.)coords=landCross*q*.63+vec2(.16*sin(q.y*.063),.19*sin(q.x*.081));""")
    rep("  c*=1.+rwMatCoverV85*(pack.g-.5)*(asphalt*.62+.48);",
        "  c*=1.+rwMatCoverV85*(snow>.5&&C.r<0.?chip-.5:pack.g-.5)*(asphalt*.62+.48);")
    rep("snow>.5?vec3(1.20,1.27,1.30)","snow>.5?vec3(.96,1.00,1.03)")
    # Near and far exposed powder: real CC0 snow atlas, not bright procedural wash.
    rep("""  vec3 scoured=rwNaturalGround(landCross*q*.059+bend*.28,3);
  vec3 winter=mix(vec3(.78,.85,.91)*(.85+.25*mottling),scoured*vec3(1.36,1.44,1.46),.43);""","""  vec3 scoured=rwNaturalGround(landCross*q*.174+bend*.28,3);
   // Mineral/granular relief is already in these scans. Keep light-dependent
   // snow depth and windsite mottling, instead of brightening away texture.
   float crystal=clamp(landLuma(scoured),.17,.97);
   vec3 winter=mix(vec3(.71,.77,.82)*(.79+.26*mottling+.16*microSite),
      scoured*vec3(.94,1.015,1.055),.52);
   winter*=.84+.28*crystal+.08*(mask-.5);""")
    rep("tile==22?vec3(1.18,1.29,1.32)","tile==22?vec3(.94,1.015,1.055)")
    return s
if __name__=="__main__":
    Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
