# V96 · Start in the scene you chose

**Click-to-road work, not a fictional countdown.** V95 had already fixed nonmonotonic progress and included a retry flow. It still counted all asset jobs equally, could not cancel an in-flight load, and declared 100% before a direct-stage launch chose its actual start. V96 tracks separate observed work: the selected car’s compressed model bytes, finished decode/setup jobs, model/livery/cockpit/damage readiness, the renderer and controls, near tiles and nearby plants, desktop lake uploads, camera preparation, and the final starting frame. Percentages describe weighted work, not elapsed time or remaining download bytes. Where Resource Timing is supported, the additional counter labels completed **encoded asset bodies** reported by the browser; this can include cache hits and is not metered network usage.

The first usable frame is rendered at the selected grid, spawn, or menu preview in the selected camera, with the controls installed. A held/dropped frame does not count. The submitted WebGL2 frame gets a **one-time GPU fence**; the loader polls with timeout zero on visible animation frames and never calls `finish()` or reads back pixels. An unavailable fence falls back to one visible animation-frame opportunity. A driver-rejected fence fails immediately. A valid but persistently unsignalled one has a 60-second foreground watchdog and an explicit retry; there is no refresh-rate-dependent poll-count cutoff. A background tab waits for visibility. At 99%, a dedicated GPU status explains the wait and keeps Cancel available. Its activity indicator conveys no percentage or time estimate and is static when reduced motion is requested. This cannot measure a monitor’s actual display latency. Cancellation aborts active same-origin asset reads, retires worker jobs and offers Retry or Main menu without deleting settings or records. A late cancellation or graphics error keeps the selected direct-launch URL intact; Retry returns to that race, not its menu. Driving audio and gameplay inputs stay gated while this pose is only a preview. Cancel and early graphics failure clear held controls and vibration and silence the driving mix, pace cues and menu; pressing Retry starts a fresh load. The normal stage menu still plays menu music and a successfully entered drive uses its normal engine sounds. A tab restored from back/forward cache also gets a retry path. Mid-drive V95 context recovery and the normal RAF/physics body are unchanged. Stage loading, race result handling, gameplay timing and stored PBs are not performance proxies.

## Why the full desktop world was spending time on lakes

The full profile had twelve bake files on disk, but the key for their generating functions (`827214841`) no longer matched the current world (`1996773055`). V95 correctly refused stale meshes, then silently rebuilt every lake on the CPU. The fix is **not** to bypass validation. All 12 were regenerated from the production `WorldLake.build` on the current seed-61 world. Eight files reproduced bit-for-bit. Four lake IDs (0, 3, 6, 7) needed different geometry, so they have new content addresses. All 12 canonical shore shapes, counts, land and water indices are unchanged from the previous bake. No change was made to terrain generation, water optics, collision, visible coverage, shader quality, or LOD.

- 349,536 vertices, 649,116 triangles, 35,752,272 bytes of native mesh inputs and 5,369,372 compressed bytes for all twelve. The four additional stored files occupy 1,781,791 bytes; the earlier twelve stay available. Relative to the stale fallback, the full profile trades about 5.12 MiB of first-visit downloads for avoiding procedural mesh construction. Cache state and connection speed therefore affect the end-to-end result.
- Size, shape, geometry-function fingerprint, seed and digest guards remain in place. A missing, corrupt or incompatible pack falls back to cooperative procedural generation. The compact profile still does not request these twelve full meshes.
- World catalog and traffic reads may overlap on initial entry only. Shader and camera variants are still primed; two hidden restoration draws are folded into the definitive starting-frame draw. These scheduling changes are not a claim about sustained driving FPS.

## Native browser evidence

[Observed frame timings, interruption checks and a real loading-screen capture](native/README.md) distinguish the corrected release from the development A/B timings. Only the lake preparation phase consistently improved in this test. The complete drive-ready time still depends on transfer, scene construction and the graphics processor.

## Reproduction and tests

The exact candidate passed 90 streamed-read/ledger/fence assertions, 115 startup-orchestration, output and final-state UI assertions, all eight direct stage launches and two controller launch paths, 107 UI checks, 73 PWA/offline checks, ten V95 interruption scenarios and sixteen WRC record-protection combinations. Browser/GL adapter assertions exercise error paths deterministically; they are not physical-device performance measurements.

Start from V95 Site source `9b523775082aa20abb75d923c7c25804175639b0` or its matched GitHub source `754960c286626a3e81cc68d23ca9451846bc6035`. The required base runtime SHA-256 is `cec9a8873de3149b5502e4c345fbeab2650849dbaa9f21d36a8266597f7ba5ce`. Run the following in the repository root:

```sh
python3 tools/audit-v96/build.py
node tools/audit-v96/test-state.cjs
node tools/audit-v96/test-entry.cjs
node tools/audit-v96/verify-bakes.cjs
node tools/performance/test-baked-lakes.cjs . .
node tools/audit-v95/lifecycle.cjs
node tools/audit-v95/frame-guard.cjs
node tools/release-v85/release.cjs
```

The builder verifies the baseline shell, packaged vehicle sizes, all twelve packed lake bodies and their hashes. It emits an immutable script and the matching HTML reference. To regenerate lake data from scratch independently, run `node tools/performance/bake-lakes.cjs . <empty-output-repo>`; all twelve regenerated canonical arrays must pass comparison. The CI bake test fails closed if future source edits make the packed index stale again.

For a local PC comparison, use a fresh temporary browser profile for the cold visit (do **not** clear a player's saved times). Open the same spawn, camera, car and graphics setting with `qa=1`, keep the tab visible, then repeat in that profile for a warm visit. After entry, the phase marks are available locally without sampling WebGL getters or measuring driving FPS:

```js
console.table(performance.getEntriesByType('mark')
  .filter(e => e.name.startsWith('rally-v96:'))
  .map(e => ({phase: e.name.slice(10), msFromNavigation: Math.round(e.startTime)})));
```

`python3 tools/audit-v96/stage-static.py <fresh-directory-outside-checkout>` stages the complete public payload under 256 MiB, retaining both V95 and V96 executable entries. It does not publish. No third-party assets, engines, voices or audio were introduced.
