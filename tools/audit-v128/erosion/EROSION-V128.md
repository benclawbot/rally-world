# Terrain erosion and skyline audit, V128 candidate
The V114 WRC and V115 Open World erosion were real offline physical relative-height simulations, not merely texture work. V114 authored WRC geometry retained the earlier 31-step boundary smoothing and ±3.92m relative relief. Its remote sky/environment panoramas are photographic/material data without a depth field, not actual hills; no physical erosion can be applied to those pixels. This update does not pretend otherwise. Replacing those fixed views with broader stage-specific elevation geometry is a distinct future pass.

The 576 km² Open World V121 terrain carried additional broad structural relief; the remote skyline still sampled an independent 128m DEM, with 162–480m radial steps. Coarse sampling, muted directional shading and distant haze obscure erosion. The candidate now uses the same true source 64m lattice for both the simulated terrain and the distant skyline.

## Actual offline process
Export V127's authoritative terrainHeight on its 505×287, 64m world lattice. Hydraulic: 72 iterations of descending-height multiple-flow direction transport with climate rainfall, steepness and discharge, including downhill sediment capacity, incised channels, deposition and lost sediment at closed sinks. Wind: 44 directional downwind transfers, weighting exposed terrain and climate. Thermal: 32 relaxation iterations on over-steep local pairs. These are artist-scale relative elevation changes, NOT measured environmental forecasts. The simulation's summed process transfer metrics precede final slope limiting, guard blending and quantization, and should not be interpreted as physical volume change in the final map. Additional residual: changed 99,130 of 144,935 nodes; RMS 7.70m, maximum ±48m, maximum incremental adjacent grade .582; 40,578 protected lattice nodes exactly preserved. Actual lane/shore masks remain unchanged. Terrain runtime still uses the same existing constant-time four-sample residual lookup; no runtime fluid calculation, added scene texture, new shader pass or geometry subdivision. Identical signed 1/16m data in main and worker and same 16-bit quantization format.

Skyline: exact authoritative elevation and climate at original 64m spacing; derivative and height computed from matching same lattice. Radius samples doubled, stripes reduced 256→128 azimuths, same output 1024×6 RGBA8 (24KiB) and existing texture unit. Retain complete panorama updates and V127's 1.15s progressive display blend. Actual normals have more effective directional shading, still with weather-dependent haze. Predictive zigzag varint encoding uses 311,844 bytes vs raw 434,805; decoded only once. Existing WRC physical residual strength raised climate-specifically 27–52%, without changing its map grid, lane or prop exclusions, root seating or topology. This is increased prominence of actual computed physical erosion, not new procedural sine-shaped hills.

## Verification
- Open World: 265,149 road/junction shoulder samples, 22,230 actual drive-height contacts, 66,576 nearshore tests all **exactly zero** height delta. 488 nodes, 684 edges, 537km network and 12 lakes unchanged; worker and main exactly identical. 
- WRC: all eight actual packed stages pass road, existing static prop, grove seating and topology. WRC distant panorama is unchanged. Sweet Lamb 525 native GLSL: 25 programs, 3,877 commands no GL errors. Before/after matched scene had 29,625 changed pixels (1.69% >5 in any channel, RGB MAE .169). Visual difference modest, not replacement of far panorama.
- Full and striped skyline match byte-for-byte at eight map positions/start ranges. Same-realm Node isolated stripe: 3.01→2.52ms median, p95 6.31→3.97ms (not hardware GPU FPS).
- See report.json, world-proof.json, stage-proof.jsonl, stripe-proof.jsonl, bench-v128.jsonl.

## Reproduce
Run in this directory with original immutable V127 JS at BASE (SHA256 f5bf985429ff64efaf15f1ca78d94ec3bc08b14f0b3e448beb437221f7f79d45):
```sh
node export-dem.cjs "$BASE" basemap
g++ -O3 -std=c++17 transport.cpp -o transport
./transport > transport.log
python bake-final.py "$BASE"
python install.py "$CURRENT_RUNTIME" "$ACTIVE_WORKER" out
node --check out/candidate.js
node --check out/world-geometry-worker-*.js
node test-world-erosion.cjs "$BASE" out/candidate.js out/world-geometry-worker-*.js
node test-erosion.cjs "$BASE" out/candidate.js PATH_TO_dist/assets/
node test-stripe.cjs out/candidate.js
node bench-v128.cjs "$BASE" out/candidate.js
```

Install script operates on current runtime and active worker, preserving concurrent independent camera/UX/performance changes. It writes candidate and hashed worker to an independent directory. Never overwrite active source without guard tests and source manifest deployment verification.
