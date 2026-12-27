# V85 audit release — V83–V85 consolidated

The user-approved audit fixes were implemented in six independent guarded source slices and integrated via the actual V82 runtime. The public game release number is V85; the hosting service may assign a different sequential deployment revision because intermediate builds were not made public.

- V82 baseline SHA-256: `fc515839b28047827ac2a91ee07283e948800b71bd2dec60e65f6097beb6f021`.
- Integrated runtime SHA-256: `2c9e9705d1b02ff3cf96b648a825e26696e8f477a478a9fbb42ba7c3cf3e2905`.
- Worker actual SHA-256: `15d2d4773e7649165696a9a81359d0481761bd4a956e4336bca8e0454ef9ec20`.
- Original V82 geographical network and exterior models are preserved. Lake bathymetry/collision and mesh normals have intentional changes. Internal V83/V84 names refer to slices, not separate public deployments.

## Verified functional improvements

| Area | Evidence |
|---|---|
| Race time | Four real seconds at 5 Hz: 2.30 → 4.00 race seconds; 70.86 m traveled, matching 60 Hz. Severe stalls preserve the wall clock but disqualify the PB if simulated time is dropped. Legacy records remain readable. |
| Analog steering under braking | Six cars, two surfaces, both directions: 3→4.5% pedal yaw discontinuity reduced from up to 20% to under 1.78%. BMW and Ferrari rear drive. |
| Contact | Audited tall German house blocks actual overlap at airborne 1.81, 3 and 5 m; true roof clearance, low rails, overhead road and moving traffic height checked. Rounded model dimensions and some decorative height proxies, not per-triangle destruction. |
| Scenic streaming | Missing decoration tile test: 2/12 presented frames → 12/12 with resident terrain/road/car/vegetation available; seven performance-only native captures matched exactly. |
| CPU and camera | On matched 150-frame mock GL drive, main foliage median 9.34→7.83 ms, reflection foliage 3.14→2.42 ms; repeated measurements show variable tails. Software native first cockpit switch 2.90→0.27 s after boot warm-up. |
| Rain | Cold seek baseline ~426/473 ms in moderate/heavy rain, typical candidate <5 ms in isolated JS, including first-frame runnels. A separate pessimistic shared-host trial reached 27.1ms. Shared motor state, 1,801 motor samples, 68 cockpit poses, 5,243 swept points and 100 side sentinels passed. |
| World | 11 regional drives, 1,729.7m, 529 valid camera checks; no impacts, offroad ticks, recoveries or invalid states; 441 map starts incl five water fallback cases, 5.146km remote recovery, shallow crossings/deep-water safe return. 249 boundary grips, zero large discontinuities. 7,650 shared terrain locations incl mixed LOD, no large normal seams. |
| Worker/lakes | Four real worker/main buffers are byte-identical; SHA and protocol identity checked; all 12 lake packs, 36 uploaded buffers, corruption and 404 fallback tested. Release static size 255.43 MiB, just within the 256 MiB deployment cap. |
| NPCs | 1,124 directed approaches completed; no sampled overlaps in eight crowded intersections. One small transition velocity mismatch and parked-player long queues remain stress-case limitations. |
| Weather | Tornado/haboob audio responds to relative wind; night/severe birds silent. Dormant terrain queries 240→0. All 32 tornado material values at same time match across different seek histories. Native shader tests show forward-only night headlight scattered rain/snow/dust. |
| Visuals | Matched actual rendered canyon, wet road and cockpit views, greater close terrain material detail, more natural strata, removed repeated black skid marks, high-precision horizon (max slope quantization .00196→.00000763), readable GR LCD, natural ground foliage. Visual-only native wet-road sample P50 +9.2%, P95 +3.1%, so combined hardware visual/performance tradeoff remains to be measured. |
| UI | Exact map spawn, controller action/zoom, garage live restart, settings consistency, storm reload state, scoped WebGL/asset failure, progressive loader and offline package completeness/integrity. |

## Full-game acceptance

- Actual integrated complete eight WRC route drive, 15.94 km, zero wall hits or recoveries; all eight complete replays and 12/12 turn directions. Six speed/launch profiles and hot swaps, physics timing and contact regressions; geometry worker and vegetation pack checks.
- Actual final runtime/asset UI direct stage boot and World driving navigation through test adapters: 106 UI tests and 73 offline/install assertions. All eight stage loads passed; the actual 15,022,762-byte atlas is cached alongside the World bundle and Fafe bundle under the 80 MiB limit. External eviction invalidates the affected package. Current source has an automated GitHub acceptance workflow.
- Production shader/raster verification uses native software GLES and current game geometry, not generated artwork. See the attached native comparisons and separate component reports.
- No physical-PC FPS, on-device audio, or physical-controller feel claims. Foliage submission improvements and first-use hitch avoidance do not guarantee 60 FPS on every computer. GPU-native texture compression and per-mode lazy loading need separate visual parity/compatibility validation and further deployment headroom. Source car geometry and approved gear characteristics were preserved. Ouninpohja optional jump-approach redesign was not changed to avoid modifying the approved stage layout.

## Reproducible tooling

Guarded source patch scripts are under [tools/audit-v85](../../tools/audit-v85). With the original V82 runtime and assets as input, apply physics, performance, weather, world, visual, UI in that order. Rebuild lake bakes from the integrated runtime using `tools/performance/bake-lakes.cjs` and the V85 world finalizer; the worker is content-addressed using its actual body SHA. The hosted index points to the exact final runtime hash. The deployed runtime, assets and validation scripts are included in the repository; historical dependencies and superseded bakes remain in Git history.

- [Physics](physics.md), [performance](performance.md), [weather](weather.md), [visual measurements](visual-metrics.json), [world implementation manifest](world-metrics.json).
- [Corrected level wet-road V85 capture](v85-level-wet.webp); [corrected level canyon capture](v85-level-canyon.webp); [contact slope telemetry](v85-wheel-contact.json). The original archived [visual-only comparison](visual-comparison.jpg) and [wet-road capture](wet-final.png) have a static fixture artifact: they repositioned the car without refreshing wheel-contact crossfall and therefore retained the wrong initial bank. Moving driving simulations were not changed by that artifact.
- `node tools/release-v85/release.cjs` verifies current index/runtime/worker identity. See `.github/workflows/rally-acceptance.yml` for maintained regression commands. Detailed evidence and local source-adapter tests are kept alongside the feature patches.
