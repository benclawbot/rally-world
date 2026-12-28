# V97 · Install finished world tiles without waiting behind a slow worker

At a full-desktop Pinehaven start, V96 requested 953 canonical terrain tiles and uploaded approximately 75.7 MB of mesh buffers. Three workers generate those tiles at different rates. If tile zero was still being built, the main thread waited for it even if the other workers had completed tiles 1–6. After seven dispatched-but-unconsumed packets, those workers had nothing more to do. In the compact profile the same problem affects a smaller, 292-tile request.

**V97 consumes the next finished, validated packet on a fresh world build.** Every packet carries the original queue ID, geographic coordinates and detail level. The main thread validates that identity against the original request, then installs its mesh. It puts the complete tile map back into V96's exact drawing order before drawing or planning foliage, preserving transparency, depth ties and instance ordering. No tile is omitted or deferred past the first frame; looking backwards doesn't expose a missing half of the world. The one-time optimization does not apply to a live drive or relocation.

- Same three-worker desktop ceiling, same queue cap (seven outstanding pool packets at three workers), two or fewer retained for driving. Devices that used one worker or the cooperative non-worker path keep those policies.
- A stale fingerprint, malformed packet, or worker timeout unblocks the waiting consumer and falls back to original main-thread generation for unfinished work. A cancelled/superseded renderer cannot install late packets. The existing actual-frame GPU fence, progress, Cancel, audio/input guard and context recovery remain intact.
- Same 4,100 m and 2,100 m drawing radii, same 370 m residency margin, same LODs, camera and collision code. Since the main draw bucket includes another 256 m cell and a 9 m tolerance, the outer preload edge is still 105 m beyond that conservative all-directions bucket. Do not equate that with the number of tiles visible on screen.
- Nothing here purports to speed up steady-state rendering, network transfer, or the GPU fence. The WRC scene renderer does not use this queue.

## Geometry and behavior

For the seed-61 Pinehaven coordinate `(-11246, -2602)`, V96 and V97 produced the same final GPU buffer inputs, world-feature/understory placements, representative collision results and tile order. The actual worker program stays byte-identical. The geometry test runs the real worker and geographic code and records (but does not issue) graphics uploads. Cell residency includes the area behind/around the camera, not just the first view.

| Profile | Resident tiles | Mesh bytes resident | Graphics buffer uploads | Radial candidates, main / near / probe passes |
| --- | ---: | ---: | ---: | --- |
| Full desktop | 953 | 75,733,708 | 2,598 | 916 / 56 / 11 |
| Compact | 292 | 28,967,048 | 702 | 266 / 56 / 11 |

An adversarial test holds tile zero while delivering the other 95 valid tiles. V96's ordered consumer stalls after the six available completions. V97 can install all 95 without raising the window cap and still waits for tile zero before play. The test also checks wrong IDs/lengths/fingerprints, a worker timeout, cancelling while waiting, retention, low-core and mobile policies, and two out-of-order live requests after the pool switches to driving.

A four-worker *experiment*, not shipped, reached 1,847 MiB process peak RSS versus 1,489 MiB for a three-worker development run of the real-worker CPU harness. These are whole Node-process peaks on this machine, not a browser trace or guaranteed per-worker memory cost. The release keeps the previous cap rather than accepting a ~358 MiB higher observed peak for a startup-only change.

## Native visual and camera check

![Actual Open World starting frame captured in the V97 test browser](native/candidate-world-B-look-boot.png)

Given delayed out-of-order replies, the actual native WebGL2 renderer installed 557 of 953 high-detail-profile tiles out of order. When drawing began, all 953 records, their final ordering, the 2,598 GPU buffer input fingerprints (75,733,708 bytes), and the terrain/contact samples matched V96. Across 12 boot and camera-switch frames, 10,953 radius-wide cell observations found no missing or incorrectly detailed terrain. Five same-pose screenshots had zero pixels differing by more than two luma levels. The driver and rear views matched byte-for-byte in RGB. See the [native comparison receipt](native/full-native-visual.json). These are Chromium/SwiftShader checks, not Radeon hardware FPS.

In the same full startup view, 181 of the 916 radial terrain candidates intersected the initial camera frustum, but V97 still generated all 953 resident cells (including the surrounding halo). In the compact view, 60 of 266 intersected the frustum; all 292 resident cells were generated. Its real one-worker configuration had no out-of-order work to exploit. [Compact visual comparison](native/compact-native-visual.json) and [Fafe WRC control](native/wrc-native-visual.json) matched exactly in all five RGB frames. In separate ordinary player launches with **no QA hooks**, the selected car drove and switched between four cameras in [Open World](native/final-ordinary-world.json) and [Fafe](native/final-ordinary-wrc.json) without uncaught errors or failed resources.

A separate moving diagnostic advanced 300 m, reversed the camera 180°, then returned 300 m. In 160 preparations and 42,529 radial cell observations per version, neither version had a missing under-car or near cell. They also shared the same 420 temporarily absent **outer-radius** observations across 90 steps, including cells behind the selected camera. That is a pre-existing streaming limit, not a promise that distant scenery never pops in.

When a live high-profile worker returned a deliberately malformed reply, V97 installed 27 valid worker tiles, generated the remaining 926 cooperatively, and presented the same 953-cell scene. The [fallback comparison](native/full-native-fallback-visual.json) checks final geometry, contact, ordering, and five camera views. It is an error-recovery test, not a timing sample.

The seven [native lifecycle and fallback cases](native/independent-lifecycle.json) passed, including World and Fafe cancel-at-fence/retry and real WebGL context loss/restore. When no Worker was available, the compact start generated all 292 resident cells and drove normally. A separate actual in-progress cancel, after 72 completed of 75 submitted jobs, retired all three workers, drew no further frames from the cancelled renderer and ignored a deliberately late packet; retry kept the chosen world and car. The [moving coverage receipt](native/independent-motion.json) separates scripted residency from ordinary pedal/controller handling.

In a separate conservative camera-frustum test along the out-and-back route, six matched on-road images were nonblank and **identical in RGB and PNG hashes**. At the sampled poses both versions had the same potentially visible missing far cells (13 observations); identical images do not establish that there are no existing far-distance artifacts. [Six matched camera records](native/onroad-native-screens.json) · [genuine moving camera capture](native/candidate-B-image-route-100.png) · [complete independent native receipt](native/independent-native-receipt.json).

## Measured startup, not in-race FPS

In independent native Chromium 158/WebGL2 runs at 960×680, the full desktop profile used the real three-worker pool. For three cold browser visits per build, sequentially in A/B/B/A/A/B order, the median terrain phase shortened **8,703 → 7,800 ms (10.4%)**. Median time to the first usable driving frame was **35,394 → 35,571 ms (+0.5%)**: essentially unchanged in this software-renderer sample. The separate first-frame GPU wait alone was 20,979 → 22,058 ms at the median. No evidence here of a higher in-race FPS, a particular PC frame time, or a ten-percent faster whole-game launch.

| Cold visit statistic | V96 | V97 |
| --- | --- | --- |
| Terrain phase, individual trials (ms) | 8,703 · 9,032 · 8,383 | 8,097 · 7,388 · 7,800 |
| First usable driving frame, individual trials (ms) | 33,994 · 36,147 · 35,394 | 35,860 · 32,504 · 35,571 |
| Time waiting for the oldest packet when another valid result was ready (ms) | 3,957 · 4,296 · 4,510 | 0 · 0 · 0 |

The blocked-wait readings overlap work on other workers and are **not** additive time saved. The same 148,081,912 bytes of worker-produced typed-array data were transferred in each full run; the change is how those results are consumed, not the detail or transfer size.

One primed **Cache Storage** revisit per version was mixed: V96 terrain 8.493 s / playable 34.299 s; V97 terrain 8.966 s / playable 32.543 s. V97's revisit missed five optional SFX in the test cache; V96 missed none, and both selected the same 53 essential visit assets. This was not a CDN/network or native HTTP-cache measurement. [Complete independent timing receipt](native/independent-timing.json).

## Reproduce

The [acceptance receipt](native/release-acceptance.json) covers all 20 local command groups in the release workflow, including the eight-stage drive/replay, six-car profiles, network and streaming checks. The trimmed Site source lacked some legacy comparison executables; the exact historical Git blobs were recovered and SHA-256 verified for tests only. A missing-fixture check was rerun and passed. Old fixtures were removed from the worktree and are not shipped. The [independent visual receipt](native/independent-visual.json) records the renderer, conditions and exclusions.

From the repository root with Node 22+:

```sh
python3 tools/audit-v97/build.py
node tools/audit-v97/test-scheduler.cjs
node tools/audit-v97/verify-geometry.cjs
node tools/audit-v96/test-entry.cjs
node tools/audit-v95/lifecycle.cjs
node tools/performance/pool-lifecycle.cjs
node tools/performance/queue-regression.cjs
```

For per-tile CPU and worker measurements on the same machine, use `node tools/audit-v97/profile.cjs dist/rally-a685ceba9f3bcc34.js full` followed by the same command with `dist/rally-579509b4ba501fdb.js`; repeat in alternating order and with `compact`. Adding `geometry` copies and hashes final buffers for equality, introducing extra CPU/memory, so do not quote that run as a performance benchmark. Dispatch-to-return times overlap across workers; their sum isn't elapsed loading time. “Wait before tiles” includes the application's cooperative yields and scheduler delays.

For optional native diagnostics enter a World drive with `qa=1`, then read `stageTest.game.stats.world.bootScheduleV97` after the actual starting frame. It gives the real renderer's worker-await, main-thread packing/upload-submission and wall-time measurements, the canonical tile count, and how many tiles intersect the initial camera's frustum (before horizon/mesh occlusion). Main-thread submission time is not GPU execution time.

Source baseline: V96 Site `e7622fc9737c8631148724af5f791f2da6e899ad`, matching GitHub `4de7aaef843ff1960c8511bae03c6599ed193ecb` and runtime `a685ceba9f3bcc3459ca6a0844256f41912269c9737bf1e8120cd4ccf68fe809`. The shipped candidate runtime SHA-256 is `579509b4ba501fdbff1dfb90d42ca8ddbb348fe95a09b442cfe638c2901886d8`. `python3 tools/audit-v97/stage-static.py <fresh-output-directory-outside-checkout>` assembles 424 files / 266,633,672 bytes with V96 and V97 entries. No third-party assets changed.


### Repeat the native browser tests

The pinned packages below are optional test-only dependencies; the game does not require either. Provide complete extracted V96 and V97 static distributions (including all graphics assets), not incomplete split-asset GitHub worktrees. By default requests serve those local immutable bytes, not a live site. The test runner records WebGL2/software renderer evidence, not physical-PC FPS.

```sh
cd tools/audit-v97/native
npm install --prefix .ci-browser --save-exact @sparticuz/chromium@158.0.1 playwright@1.62.1
export V96_DIST=/path/to/complete-v96 V97_DIST=/path/to/complete-v97
export QA_EVIDENCE="$PWD/evidence" QA_FENCE=1 QA_EXPECT_QUIET=1
# One fresh browser process per command; never put the timed pair in parallel.
for sample in A1 B1 B2 A2; do
  case "$sample" in A*) dist="$V96_DIST";; B*) dist="$V97_DIST";; esac
  QA_FULL=1 QA_GRAPHICS=high QA_RUN_PREFIX="$sample-" node run.cjs "$dist" world normal
done
# Separate cache tests: second visit uses the real browser Cache Storage fixture.
QA_FULL=1 QA_GRAPHICS=high QA_CACHE=1 node run.cjs "$V97_DIST" world normal 2
# Fault/visual checks are separate from timing samples.
QA_FULL=1 QA_GRAPHICS=high QA97_VISUAL=1 QA97_SHAPES=1 QA97_FAULT=reorder QA_RUN_PREFIX=A- node run.cjs "$V96_DIST" world normal
QA_FULL=1 QA_GRAPHICS=high QA97_VISUAL=1 QA97_SHAPES=1 QA97_FAULT=reorder QA_RUN_PREFIX=B- node run.cjs "$V97_DIST" world normal
python3 summarize.py compare "$QA_EVIDENCE/v96shipping-world-normal-A-full-0.json" "$QA_EVIDENCE/candidate-world-normal-B-full-0.json" "$QA_EVIDENCE/ab-visual.json" # requires Pillow
node run.cjs "$V97_DIST" world fencecancel
node run.cjs "$V97_DIST" wrc recovery
node ordinary.cjs "$V97_DIST" world "$QA_EVIDENCE/ordinary-world.json"
```
