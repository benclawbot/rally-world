# Actual world-anchored distant geometry
The V127/V128 background used 3 angular skyline profiles and shaded the area under each crest with a single normal. It had authentic height samples but no visible terrain face geometry: hills became gray horizontal bands and painted silhouettes. The V130 candidate replaces the primary view with an actual static triangulated distant terrain mesh using the **exact 505×287 64m authoritative V128 elevation and climate grid**. Protected map terrain, routes, road/lake contacts, props and vehicle behavior are unchanged. Existing skyline is retained in reflection/probe captures to avoid duplicating the detailed geometry cost there.

One batched frustum-culled draw on the existing main background (not an added framebuffer or full-screen post-effect). Uses same camera view projection with the far-plane depth, existing scene depth test and no depth writes so main terrain, vehicles, vegetation and other objects occlude the far mesh. Static painter order for grid cells/tiles is based on grid quadrant & Manhattan distance, not per-frame camera distance sorting; cells crossing the camera's axes are ordered independently. It avoids continuously changing tile index uploads. Static error-limited coarse 128m blocks only where actual intermediate deviations are at most six metres; shared edge midpoint stitching preserves identical geometry boundaries, no camera-related LOD change. Actual 64m detail where steep / rough terrain demands it, 243,384 total far-map triangles instead of 280,000 uniform. A full frame submits only relevant frustum/distance tiles.

Material: calibrated original CC0 roadScan atlas with world-anchored sampling, actual V65 watershed wetness, runoff/mineral exposure embedded as normalized vertex data on the identical 64m grid. Material facies blends green canopy/meadow, exposed rock and snow on upper flatter terrain. Blends actual geometric and vertex normals for directional illumination. Clear sky aerial perspective reduces pale wash while retaining blue depth and the existing strong rainy/snow/fog extinction terms. GroundMap atlas replacements can be integrated separately without conflicting. No new user-visible loading asset, sampler/texture unit or shader post-process. This is simulated existing terrain, not newly surveyed real geography. WRC stages' photographic fixed skylines remain unchanged.

## Reproduce
From this directory:
```sh
python install.py PATH_TO_CURRENT_RUNTIME output.js
node --check output.js
node test-adaptive.cjs output.js
```
The patch anchors accept V128, V129 atlas and subsequent UI patches. The test checks all actual height samples, vertex normal normalization, coarse error, shared block edges, all four quadrant orderings and tile bounds.

Matched native scene: actual Open World road in meadow at x=-2329.8836012735082, z=2842.1958638373007, heading=2.710284196524524. This camera has real far peaks visible behind 4km terrain throughout the field of view. 
```sh
cd PATH_TO_RALLY_REPO
QA_WORLD=1 QA_HIGHLAND_POSE='{"x":-2329.8836012735082,"z":2842.1958638373007,"heading":2.710284196524524}' RALLY_WIDTH=960 RALLY_HEIGHT=540 RALLY_HDR_PROFILE=1 RALLY_SEAT=chase RALLY_RENDER_BENCH=8 RALLY_WARM=3 node tools/audit-v124/trace-render.cjs 0 OUTPUT_PREFIX SOURCE_RUNTIME
python tools/audit-v124/replay-render.py OUTPUT_PREFIX bench
```
Native Mesa llvmpipe software renderer is functional/relative evidence only, not user's physical PC FPS. 
