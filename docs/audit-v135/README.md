# Rally World V135 — geographic distance terrain and chase HUD

The 80 full-length WRC stages have a separate **visual-only** 80 m elevation
grid (2 m quantization) reaching 4.7 km beyond each route. 830/830 public Mapzen
Terrain Tiles retrieved; 3,009,767 visual height samples, complete coverage.
Predictive compressed sidecars total 1,972,910 bytes. Loaded per selected stage
with SHA-256 verification; the original smaller DEM is a fallback if offline
data is missing. Neither visual grids nor procedural microrelief alter the
original surveyed-source approximation used for road height and driving.

The distance terrain now subdivides its old 256m parents into 64m and 128m
cells with stitched transitions, shared elevation samples, smooth normals,
bounded natural relief and region-dependent off-road cover. Distant copses
reuse the existing imposter foliage budget and are rooted on rendered terrain
triangles. Daylight long-stage haze is reduced, with regional canopy/rock and
field color at a physical scale. This is not LiDAR or surveyed land cover.

Chase view hides the long advanced telemetry strip; WRC stage clock and an
actual simplified full-route progress path move to the top. Other camera
views, Open World navigation and pause-menu vehicle details remain intact.

## Verification

- 80 sidecar hashes, decoded dimensions, elevations and full coverage checked.
- Five representative stage geometry checks: unchanged road rows and every
  road vertex, unchanged physics height samples, finite geometry and complete
  indexed terrain ranges. HUD logic tested for progress and camera/mode visibility.
- Actual matched Amarante 670m native GLES3.2 frames: [before](amarante-before.jpg)
  and [after](amarante-after.jpg). 25 shader programs linked, no GL errors;
  3,310 → 3,319 actual graphics/state commands, captured buffers 101 → 105 MiB.
  Captures are software-rendered QA frames, not physical iGPU FPS benchmarks.
- Existing 5,052 mobile steering and full entry input checks pass.
- Physical PC/phone frame rate and visual layout across real devices remain
  unmeasured.

Source: Mapzen Terrain Tiles / AWS Open Data; [original source provenance](../audit-v132/route-provenance.md).
