# V137 prioritized visual audit and fixes

## Ranked audit
1. Terrain geometry and LOD seams: broad flat triangular light/dark patches and rounded remote silhouettes, especially the Highland region and Monte Carlo.
2. Ground materials: repeated unnatural green/brown patches and weak woodland/rock contrast, including painted-looking slopes.
3. Vegetation: low contrast, too dark flat photographic leaves and inconsistent distant tree density.
4. Lighting: hard tree shadow boundaries and unnecessarily crushed ambient lighting on bright gravel stages.
5. Roads: clearly visible snow-road/shoulder material boundaries; repetitive surface and road-side shapes.
6. Regional identity: illustrative scattered buildings and fields do not yet convey sufficiently distinct local scenery.
7. Vehicle and weather surface finish: continue snow/mud and spray polish.
Cross-cutting release gates: visual budget, responsive load, persistent fullscreen/sound, collision/handling/route parity. Actual integrated GPU FPS must be measured separately from Mesa software GLES.

## V137 improvements
- Open World: controlled isolation identifies the far triangle-normal blending (not shadows) as the cause of hard bands; cap geometric face-normal contribution, retain smoothly interpolated existing normals and use world-anchored mineral/rill detail with the existing scan. No extra geometry, draw calls, texture reads or samplers. [Actual matched Highland comparison](highland-before-after.png) and [metrics](openworld-metrics.json).
- WRC: preserve the real elevation data as the large-scale shape, add bounded slope-aware sub-grid details and adaptive mountain mesh subdivision; woodland soils selected by mapped land cover and coherent stand colour. Clear-stage distant haze modestly reduced. Nine regional geometry gates preserve original course, road/shoulder floats, colliders, tree positions/counts, and physical heights. Added vertices at Monte SS14 +2.14% and Corsica SS01 +1.71%; other regional fixtures unchanged. [Geometry report](wrc-geometry.json).
- Photographic tree/fern/grass surfaces: remove artificial compass-direction prelighting, lift dark leaves without changing actual scene illumination, snow masks, alpha geometry, texture count, draw count or LOD. [Before and after](foliage-before-after.jpg) · [validation](foliage-validation.json).
- Clear full-WRC gravel stage shadows: soften the existing four-tap kernel, lift ambient-only forest shading, no new passes/samplers/taps. Preserve night and snow light. Matched Finland visual check found shadow luminance increase only within changed pixels; actual sunlight remains directional.
- Snow verge: common world-space snow surface colour and feather, powder-like reflectance at unpolished edges; preserve twin tyre tracks and original road/shoulder geometry. A separate shoulder-normal pilot had negligible visual benefit and was rejected. Large geometric snowbank silhouette improvements remain a separate follow-up.
- Concurrent WRC fetch: route, house, visual DEM and land cover independently load with bounded network time and SHA checks; cache only manifests; prefer existing fallback when optional data unavailable. Simulated 45ms request latency: 324.13 → 97.68 ms (14 regression assertions), not real internet load timing. [Load test](load-test.json).
- Fullscreen and navigation test harness updated for new country/stage list; 47 shell plus navigation checks and 73 service-worker offline contracts passed.

## V136 whole-stage baseline audit
All 80 full stages captured using the actual production renderer at 48% of each route. All rendered with 25 linked native GLES shader programs and zero GL errors. This is a single point per stage, not full-length race coverage or physical integrated-GPU FPS.
[1](v136-all-stages/contact-sheet-1.jpg) · [2](v136-all-stages/contact-sheet-2.jpg) · [3](v136-all-stages/contact-sheet-3.jpg) · [4](v136-all-stages/contact-sheet-4.jpg) · [5](v136-all-stages/contact-sheet-5.jpg) · [Results](v136-all-stages/results.json).

## Next milestones
Farther genuine elevation and natural rock shapes; actual regional agricultural/settlement placement, not generic houses; smoother snowbank geometry with contact validation; weather and vehicle materials; repeated hardware-frame-time testing when the PC is connected. This build is an incremental visual improvement, not a claim of photorealistic perfection.

## Integrated V137 release gate
Nine full WRC regional runtime captures and all eight original practice-stage captures passed native GLES, zero GL errors. The actual prewarmed Open World road frame linked 28 programs and rendered cleanly. [Regional screenshots](regional-contact.jpg) · [Highland final](highland-final.png). No claim of physical integrated GPU FPS.

## Matched performance
12 native software-GLES frames at the same Monte Carlo SS14 position/camera, 640×360: mean completion 7.75→7.75 FPS, median frame time 126.56→124.96 ms, 95th percentile 149.50→163.08 ms (short software sample), median draws 34→34, triangles 158,518→158,927 (+0.26%), zero GL errors. [Before](monte-before-native.json) · [After](monte-after-native.json). This is a controlled cloud comparison, not physical PC FPS.
