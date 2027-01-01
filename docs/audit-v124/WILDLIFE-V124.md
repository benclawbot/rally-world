# Wildlife and living crowds V124
## Source and rights
- Mint, Black-Tailed Deer, CC0 1.0: https://mint.gg/free-3d-models/black-tailed-deer
- Mint, Dairy Cow, CC0 1.0: https://mint.gg/free-3d-models/dairy-cow
- Both pages explicitly release the downloaded eight-direction PNG render sheets under CC0, like the underlying models. Source sprites: https://mint.gg/free-3d-models/png/black-tailed-deer-sprite-sheet.png?v=1 and https://mint.gg/free-3d-models/png/dairy-cow-sprite-sheet.png?v=1 . The maker identifies its models as generated. They are their textured GLB renders, not homemade low-poly placeholders.
- Source PNGs downloaded, validated 2048 × 1024 RGBA, viewed all eight directions. The first unselected deer model had unnatural blue markings; the neutral brown buck was preferred.
- CC0 license: https://creativecommons.org/publicdomain/zero/1.0/
- Source SHA-256, per-direction crop and atlas dimensions in atlas-meta.json. Regenerate via bake-atlas.py. Originals in asset-sources; not necessary in the release. Embedded packed atlas 76,858 B; 384×384 RGBA mipmapped texture. No new asset fetches or runtime dependency.

## Implementation
- Distant 24–88m animal impostors in world coordinates, 8 model-derived azimuths, dithered near/far fade. Non-colliding/non-interactive. Up to twelve visible actors in a shared batch.
- Stage locations on actual terrain triangle centroids, reject steep slopes, 21–65m from road; avoid existing tree roots, cattle restricted to sparse tree/open pasture, deer elsewhere. Forest and rural WRC stages only, rather than implausibly filling desert/snow/night stages.
- Open World 64m cells choose forest deer or meadow cows, seeded, avoid lakes, steep terrain and roads, exact terrain height.
- Camera flash tiny localized area on rare nearby fan cards; 0.115s pulse, no full-screen flash.
- Real waving cloth flags beside selected existing crowd cards (maximum five nearby), wave remains attached to a pole. Three stripe color variants. No articulated crowd retreat.
- Shared draw, fixed VBO, ≤154 triangles, same texture slot reused/restored; no new render pass. No skeletal animal animation, no actual ray-traced or cast animal shadows.

## Merge
Run python apply-wildlife.py <candidate-root> (candidate-root contains dist/rally.js). Keep wildlife-v124.js and atlas-packed.b64 alongside script.

## Verification
- All three selected stage entry/driving fixtures: Ouninpohja, Sweet Lamb, Panzerplatte; maximum 31 texture slots, 25 programs. Native GLES 46/46 unique expanded shaders linked; no error.
- Actual Ouninpohja chase scene rendered natively, 25 programs/3,815 commands. Sweet Lamb after refined habitat rules produced 105 animal placements (56 cattle) and six flag holders; actual scene rendered with flags visible (25 programs, 3,695 commands, no GL errors). A diagnostic camera rotated toward a real hillside animal, with no changed placement.
- Atlas decode + 2,000 deterministic world-root query unit fixtures, exact height and rejection tests (desert, lake, road, steep slope).
- Matched 12-frame Ouninpohja chase native llvmpipe at 949x423 before/after: mean 8.886→10.922 completed frames/s, p50 101.13→87.12 ms; p95 173.12→131.55 ms. +1 median draw / +18 median triangles. Software renderer and concurrent-load variance mean no physical speedup can be claimed; no measured slowdown in this run.
- Narrow inspection-camera native screenshot artifacts/deer-cow-inspection.png: both the real deer and cattle impostors visible at their unchanged hillside placements, 25 programs / 3,515 commands with zero GL errors. Camera deliberately turned/zoomed for inspection; not a normal gameplay framing.
