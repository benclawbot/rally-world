# V86 — Living exterior rain validation

**Production runtime SHA-256:** `8d6d3329aae1148ee86c0ed5b350b0eb5f414df42dd17fd8d2ffb0e66ac52dfa`. V85 baseline `2c9e9705d1b02ff3cf96b648a825e26696e8f477a478a9fbb42ba7c3cf3e2905`. Geometry worker, car model data, source map, handling and cockpit are unchanged. No private reference images are included.

![Actual engine stationary comparison](v86-stationary-comparison.webp)

![Actual engine moving comparison](v86-fast-comparison.webp)

## Verification

- All six models' mesh-derived flow profiles, signed airflow/gravity/inertia, start/stop/reverse, contact-line detachment, lateral direction, coalescence and mass budget tested using actual shipped symbols. [Re-run solver](solver-recheck.json) · [renderer integration](renderer-recheck.json).
- Data uploaded by the actual game renderer in repeated wet scenes: 3,674 / 3,674 matched moving roof-head pairs moved backward at speed; 3,491 / 4,463 parked matched pairs were stationary. Opposing turns reversed lateral motion. These are tracked pairs across samples, not counts of unique droplets. [Native transport](gpu-roof-tracking.json).
- Actual 1080p stationary pixel sequence shows time-varying surface water even while camera and car stay fixed; 1,345 rear-window pixels and 192 roof pixels previously steady in V85 change above 3/255. [Temporal diagnostic](rendered-stationary-motion.json).
- Native GLES exercised all six car exteriors while parked/driving; dry WRC, snow and wet cockpit matched the V85 frames. No extra draw calls/triangles in matched scenes, no GL errors. [Matched native evidence](matched-native.json).
- Interleaved software GLES benchmark at 800×450: 80 samples per build; median 159.64→148.39 ms, P95 238.84→222.32 ms, same draw/triangle counts. This is noisy shared-host software rendering and **not** evidence of improved hardware FPS. A 184,320-byte texture uploads at most 24 times per wet simulation second; zero uploads dry or paused. [Benchmark](bench.json).
- Full previous release regression suite exited 0 with all eight stage boots/drives/replays, 106 UI checks, 73 offline cache checks, speed/physics/timing tests, worker and vegetation parity, and weather tests. [Full log](full-release-checks.log).
- Corrected static gallery captures: [wet Subaru](v86-level-wet.webp), [dry Ferrari](v86-level-canyon.webp), [actual wheel-contact slopes](v86-wheel-contact.json). The old misleading tilt came from a static test positioning bug; this release fixes the evidence, not suspension physics.

## Limitations and reproducibility

The renderer simulates a bounded mobile-drop population on **five mesh-derived surface charts per model**, with fine stationary bead optics reconstructed analytically. It is not full computational fluid dynamics or individual droplets on every microscopic surface. Each mesh's outer envelope approximates overhangs; the solver is applied to the player's selected car only. Physical PC FPS and controller feel remain unverified. Replay seeks deterministically prime the visible film rather than serializing every droplet.

See [implementation, bake, controls and unit tests](../../tools/rain-v86/README.md). The current runtime is content-addressed; the legacy rain opt-out is `bodyRain=legacy` in the query string.
