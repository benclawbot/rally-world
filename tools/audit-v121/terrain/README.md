# Rally World V121 terrain and horizon candidate

## Root cause and scope
The V119 Open World near geometry uses the shared terrainHeight/WorldRender lattice, but its remote skyline rendered two uniform dark-blue cylindrical profiles based on a V74 lighting-probe elevation channel (128m grid, 6m quantization), predating the V115 physical erosion bake. Greenvale also has deliberately low frequencies and amplitudes in its existing meadow terrain.

Enhance rather than replace the existing geography. Use the actual final V119 64m terrain samples as the source; preserve 40,578 guard nodes around roads, settlements, wet banks and boundaries, and apply climate-weighted broad structural watershed relief, coherently aligned drainage channels and convexity exaggeration only beyond protection buffers. Keep existing V115 hydraulic/wind/thermal residual bit-exact in protected cells; combine both at 1/16m quantization into a signed int16 RLE stream (max incremental relief 37m). Main and worker share identical data, interpolation, lattice and driveHeight contracts. Existing materials/facies respond to the combined residual; no new texture/sampler or terrain pass.

The skyline now uses a separate offline V121 128m elevation+climate grid with 0.25m precision. Three coherent near/middle/far radial bands sample actual height; depth, climate, and crest normal sampled from the same grid allow solar orientation, altitude, weather and path-length-dependent haze rather than static universal dark-blue paint. The existing sky program and ridge texture unit are reused; profile texture is 1024 x 6 RGBA8 (24KB vs 4KB). Stripe updates keep the old complete GPU panorama visible until the next complete 256×4 azimuth build, first/teleport synchronous, no partially updated band or discontinuity. This remains a cheap horizon impostor, not fully traversable geometry outside the existing streamed draw range, and is not LiDAR or a photograph. Existing actual streamed near hills are physical.

## Reproduction
The prior baseline q8 residual used here is in the existing tools/audit-v116/world.q8. Run bake.py from this folder after exporting basemap.f32 from the exact baseline. Reproduce from the actual baseline hashed entry (not any current edited runtime), then integrate with the latest functional entry and the active worker. No generated image is used as evidence.
```sh
node export-dem.cjs PATH_V119_RUNTIME basemap
python bake.py
python install.py PATH_CURRENT_RUNTIME PATH_ACTIVE_WORKER out
python stripe.py out/candidate.js out/candidate-striped.js
python polish-ridge.py out/candidate-striped.js out/candidate-polished.js
python final-texture.py out/candidate-polished.js out/candidate-final.js
node --check out/candidate-striped.js
node --check out/world-geometry-worker-*.js
node test-world-erosion.cjs PATH_V119_RUNTIME out/candidate-striped.js out/world-geometry-worker-*.js
node test-stripe.cjs out/candidate-striped.js
node bench-sky.cjs PATH_V119_RUNTIME out/candidate.js
node bench-stripe.cjs out/candidate-striped.js
```
Native scene capture: use trace.cjs from the game root so source assets are loaded from dist/assets. QA_WORLD=1, RALLY_WIDTH=1600, RALLY_HEIGHT=900, RALLY_HDR_PROFILE=1, RALLY_SEAT=roof and QA_HIGHLAND_POSE set to a JSON object containing x,z,heading. Execute tools/audit-v119/replay-benchmark.py against recorded prefix. This is the native renderer's actual GLES stream in Mesa llvmpipe, not a measured hardware FPS or mockup.

## Contact and budget
Source 144,935 samples; 101,350 actual changed nodes, RMS 8.998m (meadow RMS 7.775m), max 37.0m. 488 nodes, 684 edges and 537.055km road network preserved. 265,149 road/junction/shoulder residuals and 22,230 actual driveHeight contacts unchanged exactly; 66,576 shoreline samples unchanged, all 12 lakes retained; main/worker height equal. Eight incremental-stripe cases match complete skyline byte-for-byte at both draw ranges and map corners. CPU VM (not integrated graphics): full rebuild median 8.58ms baseline, 11.35ms candidate; each candidate incremental stripe median 2.76ms/p95 3.12ms. All first-frame native captures compile/link 25 programs and no GL errors; active texture unit max 30 in both baseline/candidate.
