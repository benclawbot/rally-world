# V142 Redstone Canyon actual fictional terrain pilot

Exact source V141 SHA256 92b7896b01110bd615a432d2fb670359b4b5d09d7adf4989c8feac7fe0171c09. White Ridge pack loaded first during export, Highland embedded relief and ecology untouched. Not a geographic reconstruction. No external DEM copied.

## Offline biome-aware bake
One 4.736 x 3.776 km (17.883km²) region, 70,389 actual 16m heightfield points. Coherent existing landform prominence, resistant bedrock ridges, D8 routed flash-flood incision and sediment deposition, thermal talus, wind deflation/lee transport; arid facies mask excludes nonarid transitions. Existing corridor, lake, settlements, pilot perimeter and nominal world bounds frozen by guard. It is a deterministic, safeguarded heuristic erosion bake, not a geoscientific simulator.
- 41,649 modified nodes, 26,740 zero guarded nodes; p90 slope .501→.702, p90 local prominence 6.66→9.60m, RMS 13.177m, extrema -30.625/+37.6875m. Water/sediment accounting balances in the routed simulation before applying protective masks.
- Nearest modified node >132.6m from actual road edge, >743m from nearest lake shore, >148.7m from settlement boundary. No lake rim enters the region +400m.
- 2,572 changed actual 64m far height nodes quantized at .25m; no replacement terrain mesh or tessellation.

## Immutable two-region pack
Combined gzip 117,908 B, decoded 193,139 B. Normal request replaces previous 55,073 B transport; old original file retained for fallback (static increase full 117,908 B). Original White Ridge encoded grid+far payload 92,351 B **byte identical**, SHA256 4db3956e942cafff4231d8dc16e2dadcca0243355aae5caccdfd8827b645b44f. New pack raw SHA 12410904a2a374f983877880564e36b804a23bfc0f63d3aedc37d2adb5386235; gzip SHA 488b12a6ad1dd0d79c0305e503bbc93ba375300eaf84261bbe25fd89536ea192.
- One authenticated pack chosen before first creation; combined valid → no old request; combined missing/corrupt → verified old White Ridge; both invalid/missing → exact embedded Highland V140 field. Absolute six-second deadline across combined/fallback, respective caps 3.5 and remaining <=2.5. No late mutation or holding two decoded packs on valid route. Same structured clone typed grid shared with worker, ready SHA checked by existing handshake.
- Existing V141 sidecar loader and SW whitelist reused. Explicit successful selected path registered via rallyBootV85.seen. Existing old path untouched. No additional WRC load request.

## Exact source regression PASS
qa.log: 5,061 road/wheel samples and 14 full road mesh tiles exact; 2,816 settlement samples; 1,068 pilot boundary/outside; 1,566 nominal world boundary exact; prior White Ridge 140,778 raw grid bytes and 18,920 far array bytes exact, 4,500 actual prior heights exact. New 2,880 main/worker samples, 16 full terrain tiles exact; 531 offroad contacts exact, plants within .030mm. Changed 2,572 far nodes exact to .125m; 142,363 others unchanged, all climate bytes identical. No lake boundary within 400m of this arid pilot; nearest changed height 743m from lake shore. Prior White Ridge north edge nuance stays unchanged; no rebake of existing authenticated data.

runtime-loader.log: actual candidate preload, not a standalone mock algorithm. Valid combined sample White Ridge 917.394795m exactly previous and Redstone changes 582.451548→620.139048m. Missing/corrupt combined yields exact previous White Ridge/far SHA with old Redstone. Missing/corrupt BOTH, early cached world and dual timeout preserve same embedded baseline physical and far hashes. Dual timeout elapsed 6.076s including setup. Real Node geometry worker accepts combined SHA, previous White Ridge SHA, null and rejects mismatched SHA.

## Integration
In isolated checkout with prior V141 data preserved:
```
node export-redstone.cjs BASE/dist/rally.js redstone-base
python bake-redstone.py
python build-redstone-pack.py
python patch-redstone.py BASE/dist/rally.js CANDIDATE
```
Included prior-white-ridge-manifest.json and heightfield-white-ridge-v141.bin.gz preserve the exact prior authenticated payload; keep them beside the scripts. Ready bake and pack included; source patch guard requires exact V141 runtime SHA, so apply on V141 baseline **before** composing new visuals. Install generated rally.js, active fingerprinted geometry worker, assets/world/heightfield-white-ridge-redstone-v142.bin.gz and retain assets/world/heightfield-white-ridge-v141.bin.gz. Regenerate hashed index and release shell identity per existing process. Worker hash is rewritten by patch; never hand-edit the reference. Run exact test-redstone.cjs and test-runtime-pack.cjs with actual current assets. No publish from this task.

Trace: use V141 tools/scenery-v136/trace-stage.cjs (already calls whiteRidgePreloadV141 before course creation) and tools/audit-v124/replay-render.py, matched x=9718.114415637237, z=4554.099453456646, heading=.2781113155568918 rad, 640x360 actual in-engine draw stream, real worker adapter. Native EGL software renderer is not physical device FPS. Actual boot verification uses V141 existing DOM/GL instrumentation and real SW implementation with CacheStorage/network adapter; real Chromium binary absent.

Determinism: second independent offline bake and pack builder reproduced **exact** heightfield JSON SHA 600b30c859e0c700b330e154bf2b557dcb6203db1923d917f896f41bff94494f and combined compressed SHA 488b12a6ad1dd0d79c0305e503bbc93ba375300eaf84261bbe25fd89536ea192. See deterministic.log.

## Matched native actual Redstone evidence
V141 vs V142 screenshot uses same eye/info exactly, 640x360 actual game draw stream, default chase, works Subaru, sampled weather at fixed pose. 29,852 pixels changed, 19,210 >15 RGB; top120 mean diff12.47, bottom160 max2. The actual ridge/gully and skyline become noticeably more pronounced. The sandy material still looks overly uniform/striated, so the visual improvement should be described as landform correction, not full photorealism. Both link 28 shader programs, zero GL errors. Actual worker result 293/293 and zero synchronous fallback on both. Exactly same 293 resident tiles/360,213 quads/80,036,480 bytes. Visible terrain draws 39→35, horizon hidden 98→102; total indexed submitted triangles across capture 3,553,981→3,552,071 (~-0.054%). No new topology, shader samplers or physical FPS claim. See native-metrics.json and redstone-comparison.png.
