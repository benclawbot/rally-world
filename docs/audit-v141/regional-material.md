# V141 regional dry-road and photo verge material refinements

Apply: python patch-regional-material.py INPUT_RUNTIME.js OUTPUT_RUNTIME.js (base: V140 final). Isolated shader assembly only—no assets, geometry, traffic, collisions or driving changes.

- Dry daylight tarmac, Monte Carlo / Germany / Spain: extend V140 Corsica's approved world-space less-streaky asphalt scan and derivative/footprint-filtered aggregate. Retain each region's existing road tint and road/shoulder shape; Panzerplatte slabs, wet and snow remain unchanged.
- Iberian gravel: near-isotropic dry dust breakup, restrained tyre-swept stripe strength and resolved angular texture; preserve compacted twin racing tracks, existing paved segments and gravel substrate. Subtle warm gravel colour calibration.
- Daylight Alpine stage banks: physical mossy-rock scan and dry-ground-rock detail, local mineral/soil/cohort blend, gentle road-distance transition rather than blanket green vegetation. Actual cliffs, sky, roadway and terrain geometry unchanged.
- Iberian and temperate field/verge materials: preserve original diverse macro facies reads; controlled local moisture/soil/leaf/grass blending rather than repainting the whole land. Germany crop and water masks remain, Panzerplatte excluded; no added texture sampling.
- Corsican verge: modest natural exposed-soil and dry litter variation added to V140, not a blanket color pass.

Source imagery is the existing licensed Poly Haven CC0 library: dry_ground_rocks, grass_ground, forest_floor, mossy_rock (3m), withered grass and original 2K road scans. Asset URLs/provenance in dist/assets/openworld/terrain-variety-v129.json and full-v119 manifest; no new asset bytes.

QA: native GLES 3.2 actual matched HDR game frames at Monte Carlo SS14, Portugal SS02, Germany SS02 and Corsica SS08. All 25 programs linked with zero GL errors, same render command counts (3053 / 3663 / 3280 / 3416). German vineyard pair additionally has byte-identical GPU geometry/texture upload data and all nonshader commands exactly equal. Actual 80 WRC stage descriptors expand to 49 exactly unchanged road shaders and 46 unchanged ground shaders. Final shader line changes after the first material candidate were compared to actual expanded/replayed shader source. First candidates with overly uniform green/beige material were rejected; final pictures retain macro coloration. No physical-device FPS claim. Sparse plant geometry and terrain sharpness remain separate art issues.
