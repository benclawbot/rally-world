# Rally World V90 — contact-patch and chassis foundation
**Guarded patch, ready to integrate. No publication or production edits by this worker.**

## Exact source and scope
- Base V88: `c1fa9c1d812f1c794ecab2960349fad803d733967c7b7bc1df7f1eac0afcf58f`.
- Isolated final V90-on-V88: `173f8146105fe6d33156ae07ce9bb86ade5ba3bf713fadf6ce089a7cebf1210b`.
- V89 corrected base: `aa18c3600ce2e5797daad688b53c7c54b1075a5fafb411a24bb9284bfe2631ac`.
- Exact V90-on-V89: `d217b26197f7e9759c01435af184c3caddd646a1eb93d43668b2cb820f2a291e`. Guarded transform applies to both named V89 release-candidate checkouts with identical result. This is the runtime in the final regression logs.
- The roadmap scope is VEH04/05/06 only: real four-point material sampling, split-grip force moment, consistent per-vehicle wheelbase and static axle weight, and local tarmac setup. No graph changes, render/source-asset edits, engine sound/gearing edits, or suspension replacement.

## Implementation
`python apply.py SOURCE_ROOT OUTPUT_ROOT` only writes `OUTPUT_ROOT/dist/rally.js`. Unique-anchor assertions reject incompatible source rather than partially modifying it. Root release tooling must update content-addressed alias, HTML and service worker independently.
- Player contact patches are LF/RF/LR/RR at original visual wheel-anchor geometry, transformed by actual heading. WRC samples packed curve station and lateral shoulder, including mixed zones. OW queries the same canonical road/junction/material/biome blend and continuous weather grip factor. Exact full-road/fully off-road shortcut skips queries that cannot affect the canonical weights; proof includes real lake edges and interior water. Cache refreshes within 16 cm/1.4° on mixed edges; conservative 55cm/3.4° only in certified uniform interiors. World center sample stamped with exact pose object; reset, recovery and resident vehicle change invalidate measurements rather than reusing stale location/model.
- Existing calibrated tyre slip force is now apportioned to four material-weighted contact vectors with front/rear load transfer and per-contact friction capacities. The summed force remains the original axle response; signed longitudinal/body-transformed lateral component difference at the real half-track contributes the physical yaw moment. Equal material gives zero split moment. Per-wheel force/normal-load/capacity telemetry is allocated per skid state, not per integration substep. Aircraft still have no tyre forces. Brake assist/direct modes, rear lever, steering/balance sliders and old gentle service seam preserved.
- Six per-car profiles use actual rendered axle separation and track; normalized static front shares (gameplay estimates, not homologation claims): Subaru .54, Audi concept .57, GR .535, i20 .53, BMW .52, LaFerrari concept .41. BMW visual wheelbase 2.863m, Subaru 2.55m, Audi 2.649m, GR 2.545m, i20 2.505m, Ferrari 2.607m. Separate CG, base brake bias and yaw arm/load definitions are shared by steady and axle solver, including caster, blend entry and exit. Steering rack response calibrated to retain accepted rolling envelope; slightly increased physical rack angle where axle separation is longer. No model geometry changes or artificial yaw command. Real local pavement weight controls direct brake bias and suspension CG adjustment; wet/snow can change grip without falsely classifying actual paved ground as gravel.
- These are actual four sampled force contacts **using the existing pair of axle-angular-slip states**, not four independent wheel rotational ODEs, not an Ackermann model, not four sprung contacts. Lateral load transfer and full asymmetric damper dynamics remain later scope. Weather factor and deep-water tow remain at chassis scale. Source vehicle shapes and wheel animation retained.

## Proof on exact rebased candidate
See `rebased-chassis-proof.json`:
- 2,240 actual independent full WorldGeography.sample reference comparisons, including tarmac/gravel/snow, junctions, mixed shoulders, off-road, 12 lake shores. Max grip difference 2.22e-16, pavement difference zero.
- Actual edge 224: footprint left/right grip ~1.0148/.5130 with actual weather. At 80 km/h, full braking for 0.30s without steering or collision: −2.426°/+2.427° heading change on mirrored sites with assistance (end speed 66.81/66.66 km/h), −2.469°/+2.474° direct (67.24/67.09 km/h). Frozen-pose direct axle-force comparator at 100 km/h yields opposite signed 2.659° in 0.30s, with exact aggregate conservation. WRC Fafe at 738m front/rear .9059/.7741; Vargåsen 402m .4604/.5296; Turini 127m .39/.5672, all four wheel shoulder reads also differ as expected.
- Actual OW dry tarmac setup .67 front bias/.35m CG on the Subaru vs snow/gravel .65/.38 despite historical Finland stage label. All six steering mirrors and both handling sliders monotonic.
- Flat controlled 100→0 stopping envelopes vs V88 on tarmac/low-grip, direct/assist: −2.75% to +2.53%. Six handbrake 75 km/h lever tests lock rear fully, front remains rolling, all recover after countersteer with final sideslip <.011°, no hits. Approved top speeds, acceleration, rev matching/limiter, reverse and gears pass unchanged original suite; no gear/engine tuning changed.
- `rebased-split-caps.json`: 86,400 *synthetic mixed material contact force* stress samples across six profiles/driver braking/steer/lever; 0 friction ellipse violations, peak .9182× capacity; forces and normalized normal load sum conserved. This is a separate synthetic stress test, not the actual road sampling proof.

## CPU, not hardware FPS
Measured 1,300 samples per 9 live route-position cases: V90-on-V88 footprint sampler P95 core .051–.076ms, shoulder .170–.205ms, offroad .063–.075ms; P99 ≤.237ms. Rebased V89+V90 P95 core .073–.085ms, shoulders .187–.2504ms, offroad .0916–.1054ms; P99≤.420ms. Scheduler/parallel-work noise means no absolute guarantee; physical PC test pending. See both JSON files.
`paired-cpu-proof.json` (exact baseline hash aa18… is V89 despite a labeling typo in this first captured output; actual AB/BA ordering alternates): full OW fixed-step median *paired difference* +.009–.021ms, aggregate P95 near unchanged (gravel 3.124→3.130ms, tarmac 2.549→2.543, snow 2.437→2.458). Paired P95 delta .33–.47ms and P99 1.23–1.47ms reflects noisy whole-tick timing including base geography/traffic; cannot claim strict bound on hardware. Direct skid solver median paired difference +.0004–.0012ms. This is CPU-only JavaScript controlled testing, not GPU or browser output FPS.

## Regression gates — all 11 exact rebased suites exited 0
`rebased-regressions/status.txt` and individual logs:
1. Original speed envelope across 6 cars and resident swap; approved speed limits unchanged.
2. V85 historical clock/brake/drivetrain/vertical collisions via maintained V88 fixture. V82 5Hz 2.30 virtual seconds vs V90 4.00s; 5–144Hz identical distance. 1/2Hz overloaded runs cannot PB; legacy and qualified namespaces intact.
3. Full damage mode healthy parity **between new same-chassis Off/Surface/Full variants** (correct criterion where healthy handling intentionally differs from V88); actual V88 old-vs-new response measured separately above. 18 traces, 6 mechanical comparisons, stages DNF/retirement and six 3s world repairs.
4. Original packed wheel physical impact and puncture.
5. Exact V88 integrity suite, all 8 grounded plus airborne fixture terminal state, separate PBs, recoveries, all four stock safe Finnish crest approaches. First uncalibrated rack prototype failed A3 crest; actual physical rack ratio calibration restores V88 guide, test passed without changing threshold, geometry or driver.
6–7. All 8 real WRC packs, 15,940m driven at conservative pace and replayed; zero contacts/recoveries, 587 matching checkpoints, 192 finite replay poses; original jump/landing, wheel rotation, handbrake/recovery/seek and replay audio baseline.
8–9. V86 body-water six-profile physics and renderer contract (dry/wet/paused/resident swaps).
10. Actual rival grid/contact/release fixture, no retained rival or duplicate traffic.
11. All 8 resident trials actual production UI/fixed-step staged gates, retry/abort, no false PB, same world/weather, zero test adapter errors. Existing renderer hook skips repeat costly terrain prewarm after initial boot in this fixture; not a full-race player benchmark nor real GPU evidence.

## How to rerun
- `node test_chassis.cjs CANDIDATE/dist/rally.js V88/dist/rally.js CANDIDATE/dist/assets`
- `node test_split_caps.cjs CANDIDATE/dist/rally.js`
- `node bench_total.cjs CANDIDATE/dist/rally.js V89/dist/rally.js`
- `bash run-regressions.sh CANDIDATE V88 V82_RUNTIME CANONICAL_ROOT AUDIT_ROOT OUTPUT_DIR` (candidate must contain immutable runtime alias/index and repo tools incl original replay modules). Test harness uses existing canonical fixtures; it never edits source. Actual target hardware/controller A/B and final merged release QA remain release-owner responsibilities.

Future four-corner suspension and independent per-wheel rotational states should be separate controlled builds. This commit meets the four-footprint foundation without silently introducing full unvalidated structural changes.

