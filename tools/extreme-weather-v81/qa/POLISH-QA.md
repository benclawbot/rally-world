# Rally World V81 polished extreme weather independent QA
Baseline V80 SHA 33ea156c3991f474d5c39f8f4445c26ef128f9050e1cbcf8e567ac6ef2bf3d1c; earlier attached-canopy V81 8fa2bc019e391460934bf2d475f3fc1f80760bbe2b0934b6f24b9a56898c2290; exact polished opt-in V81 1410bdd57dc4d30f4627bc8c28487f276c9040012675aa38b48c293ce566364a. All candidate frames in new polished comparison use 1410; earlier haboob panels labelled 7b1/3faf where captured (haboob implementation retained by 8fa2 prior). Old V80 remains untouched. Preview query extremeV81=1.

## Actual visual evidence
- Same actual Greenvale meadow viewpoint, 2.4 km distant, native adaptive square roof camera. V80 isolated dark funnel; prior 8fa2 compact oval parent cap; polished 1410 much broader asymmetrical layered attached grey storm canopy with subtle billowing internal strata and still-readable tapered funnel below. No clear repeated stripe artifact observed in wide crop; still soft/approximated, not full photorealistic meteorology. Native 28 programs / 12,444 commands / no GL errors. Reduced-resolution alpha nonzero 9,839 pixels (prior 3,649), max255, no full-res scene change.
- Same real haboob outside front at +949m, t1290. Prior introduced warm rolling dust ridges behind hills; polished has richer large-scale turbulent texture and restores warm purple/amber reflected light on the same blue hood, rather than V80 flat orange global wash. Native28/9,359 commands no errors.
- Actual inside crosswind side view local severity .96095: old V80 warm purple/amber, previous V81 too blue, polished restored amber rim/purple body color using analytic capture-only storm reflectance. Foreground guardrail depth-correct. Measured hood ROI x28–72%, y86–97%: V80 RGB [50.14,41.45,56.81] R/B .883; prior [49.18,52.73,83.25] R/B .591; exact polished [50.71,45.05,63.03] R/B .805. Visually closer to user's chosen old warmth, remaining somewhat more neutral than V80. Actual near saltation46/suspended55 dust particles, zero upload; 28 links/8,550 commands no GL errors.
- Genuine matched motion: 8 tornado samples at 8Hz (480×480) V80/8fa2/1410, exact pose states and eye positions 8/8. Actual 8 sandstorm samples at 12Hz (640×360) matched all pose states, eye delta <8e−8m. Natural storm time and real geometry. Sandstorm warm hood R/B as actual storm advances: V80 .837→.846; prior .663→.688; polish .765→.793. New images not generated, only paired/resized/labeled. Motion exported silent at24Hz with repeated actual samples only, static hold labels, no invented frames.
- See the actual gameplay stills in the release documentation.

## Matched software timings (8 frames each, native Mesa llvmpipe with Python dispatch)
|Workload|V80 p50/p95 ms|Previous V81 p50/p95 ms|1410 p50/p95 ms|Draw count medians|
|---|---|---|---|---|
|Wide tornado 480×480|36.56/66.24|43.26/120.17|31.25/81.22|54.5 → 56.5 →56.5|
|Haboob approach 640×360|44.00/69.98|47.13/123.48|43.59/77.01|84→86→86|

Tornado median uploads50,112→50,144 bytes; haboob3,360 unchanged. Small noninterleaved software sample and noisy tails: not hardware, GPU timer or 60FPS claim. Both actual movement scenes no GL errors.

## Regression
Exact 1410 532 authored weather samples default preview-off identical to V80; 266 inactive clear cases exact; 3,724 tornado event schedule, 4,256 haboob schedule/wind fields, 532 wind checks no errors. Wipers 720 swing, 92,160 contact flags and 90 damage crack states exact. Actual native default-active/clear/WRC parity tests pending completion.

## Exact 1410 native regression suite complete
- Default (no preview flag) actual fully active sandstorm inside side: zero pixel diffs from V80, 25 linked programs and 8,293 commands identical, zero GL errors. This specifically verifies that capture-only amber change does not alter legacy public gameplay.
- Opt-in clear Open World 960×540 exactly pixel-identical V80; 28 programs/12,708 commands, zero GL errors, volume/particles/allocation/CPU all zero, activeMask0.
- Opt-in dry WRC Panzerplatte 640×360 exactly pixel-identical V80, same 23 programs/4,534 commands, zero GL errors.
- Byte-identical source block hashes for V80 traffic finite-mass solver, AI, traffic optics, world collision response, player emitter layout. Earlier full collision logic unchanged. Source parity and actual clear stage cover unaffected behavior; no claim of physical device FPS.
- Actual motion and still proof attached above. No publication by QA agent. Real storm imagery remains the artistic target; polished V81 substantially improves the prototype but is not a claim of photographic meteorological simulation.
