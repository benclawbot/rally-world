# Rally World V140 — actual Highland terrain relief pilot (unpublished)

## Why
Tiny far/near subdivision trials had negligible visible effect; the original terrain was physically too round. This localized 16m actual-heightfield pilot promotes existing coherent topography and simulates routed D8 hydraulic erosion/sediment capacity, thermal talus, and small wind redistribution offline. No shader noise is used to invent slope geometry; the changed shape feeds the real simulation and rendering. The underlying Open World geography remains fictional. Seven public Copernicus alpine DSM windows are used **only as aggregate slope statistics**, never copied as elevation patterns/geography.

## Bake
- 4.736 × 3.776 km local Highland region, 70,389 true 16m samples from current seed-61 terrainHeight.
- 49,718 nodes changed, 19,334 exact hard-zero guard nodes. Road edge zero guard ≤128m (16m grid diagonal margin leaves >105m protected), shore/bank, settlement and region boundary guarded and smoothly tapered.
- p90 local slope 0.676→0.962 (reference alpine p90 median0.765, p95 median0.859, final target0.962); p90 local terrain prominence 9.97→14.48m. Actual RMS delta 15.48m, max +40.19/-33.88m. Raw erosion solver's mass transfers recorded in bake-report.json; final amplitude calibration/protection blend applied afterwards.
- Shared terrainHeight/erosion delta in main and actual geometry worker, updated matching worker hash/fingerprint. Lazy RLE signed sixteenth-metre amplitude data, 100,879 bytes packed. Updated 3,053 far DEM samples from exact changed terrain, quarter-metre height encoding; all 141,882 other lattice heights and climate bytes identical. No new textures/samplers, mesh subdivision or runtime erosion simulation.

## Exact parity and native game evidence
- Full road graph topology/datum/hash unchanged. 2,590 road wheel/terrain contacts and 15 road mesh tiles exactly unchanged. 1,152 lake rim/bank samples and 2,816 settlement checks max height difference zero. 1,068 pilot-boundary/outside checks max zero.
- 2,009 sampled physical positions genuinely modified; true residual error <=1.14e-13m. Main/worker 2,880 height checks, 25 mesh tiles exact. 895 off-road wheel contacts align to actual 8m mesh with max error zero; 786 physically changed contacts. 895 plant grounding checks max error 0.0000503m. Far exact new sample quantization ≤0.12501m.
- The actual native game camera comparison uses identical view/eye/info uniforms, both link 28 programs, 8,664/8,686 commands zero GL errors. 56,199 pixels changed; 32,074 >15/255; hill region mean difference 25.68/255; approximate skyline change up to 29 pixels. Shapes are distinctly deeper and more pronounced, unlike the earlier low-impact triangle refinements. No pixel-generated mockups.
- Resident tiles, quads and bytes identical: 293, 97,854, 17,862,040. Page allocation identical. Worker builds 293/293, sync fallback zero. Draws 29→30 due changed horizon visibility; total submitted indexed triangles +0.87%, no additional mesh resolution. Physical iGPU FPS unmeasured. Native llvmpipe replay is a deterministic real draw-stream rendering, not a browser or hardware performance result.

## Reproduction
1. node export-pilot.cjs REPO/dist/rally.js highland-base
2. python bake-relief.py (expects highland-base files in script directory; optional Copernicus reference tile in ../wrc-v139-dem/tiles)
3. python patch-heightfield.py REPO/dist/rally.js heightfield-pilot.json candidate
4. node test-pilot.cjs REPO/dist/rally.js candidate/dist/rally.js candidate/dist/<new worker from patch.log> heightfield-pilot.json
5. Native capture with existing trace-stage/replay-render tools, QA_WORLD=1 QA_WORLD_STATIC=1 QA_WORLD_WORKERS=1 QA_WORLD_SNAP=1 WORLD_X=-2200 WORLD_Z=-4725 RALLY_SEAT=chase RALLY_STEER=0 RALLY_WIDTH=640 RALLY_HEIGHT=360 RALLY_HDR_PROFILE=1 QA_FULL_TEXTURES=1. Capture both isolated baseline and candidate with same settings.

## Scope
Do NOT publish this local pilot as a whole-map terrain replacement. Extend the calibrated weathering method per biome/landform, preserve guard parity and near/far/worker consistency, validate multiple road viewpoints, real integrated GPU, tree/prop placement, and update the map's terrain shading. Use a preloaded compact binary field rather than embedding broad global arrays multiple times in production workers.

Copernicus statistical exemplar attribution: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Public DSM source: https://registry.opendata.aws/copernicus-dem/ . No real geography/elevation patches copied into fictional world.
