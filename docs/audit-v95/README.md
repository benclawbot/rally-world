# V95 · Recover the ride when WebGL is interrupted

**Scope:** the primary driving canvas, not unrelated graphics changes. In V94, the browser's restoration event unconditionally reloaded the page; a running stage, regional challenge, or replay was lost. This release treats GPU resources and the authoritative simulation as separate lifetimes.

- **Free roam:** preserve the actual car, position and heading, momentum, damage, world clock, weather and route in memory. Stop physics, feedback and sound while the device is unavailable. Rebuild the current vehicle/graphics and warm only the current world view before offering Resume. A pre-existing pause remains a pause.
- **Races:** preserve WRC position and time; the interrupted attempt can finish in practice, but cannot update any car, class, recovered or overall PB. Restart creates a new eligible attempt. Regional solo and duel races keep their checkpoints, countdown/elapsed time and rival state as practice. The standalone Greenvale challenge follows the same PB rule.
- **Replays/results:** retain the actual recorded tape and timeline position. Resume the same view and playing/paused intent. Already-finished results are not rescored.
- **Failure cases:** successive losses invalidate older attempts to rebuild. A missing asset or failed first draw keeps the ride paused and offers Retry. If the driver never restores WebGL, the game offers an explicitly destructive reload instead of silently abandoning the drive. Interrupting initial loading can require a reload because there is no ride yet.
- **Cost:** no periodic storage snapshots, duplicate game engine, new models, replacement weather, or server calls to store progress. A fast WebGL status check before normal stepping also catches the interval before the DOM event is delivered; unrelated renderer errors are not swallowed. A real device reset can still take time to restore shaders/texture assets. Old terrain workers and resize callbacks are retired.
- **Boundary:** recovery depends on the original tab/JS process surviving. It is not crash recovery after a tab closes or the OS kills the browser, and is not an FPS optimization. Physical PC FPS and driver-reset timing have not been measured.

## Reproducibility

Base V94 Site revision `fce4174bf8960ac57b2a064268a50813df2c0042`; matching GitHub V94 `a20acfdf1520d6dca963a104e3c21d4704db4898`. V94 runtime `cd70af236c393b43c889055439fb2c917b0cd6f9dca26f65966d2345598bffa6`.

- Regenerate the new runtime and hashed HTML entry with `python3 tools/audit-v95/build.py`. This verifies the binary input digest and does not change original V94.
- `node tools/audit-v95/frame-guard.cjs` checks the real pre-event guard, single RAF continuation, and unchanged ordinary physics/render/replay loop body. Normal body SHA-256 `86c6a4a31f0a31c749ee3464487bddcff864d7eeb542f85e054ceb1e2039695c`.
- `node tools/audit-v95/lifecycle.cjs` tests ten deterministic fault scenarios (doubles, not a graphics measurement), including two losses during rebuild, failed assets/GL, unavailable storage, starting up, replay and pre-existing pauses.
- `node tools/audit-v95/leaderboards.cjs` runs the actual finish/record writers in sixteen WRC profile combinations plus the standalone Greenvale gate lifecycle. Faster interrupted times cannot change PBs; fresh clean attempts can.
- `node tools/release-v85/release.cjs` checks the published entry, worker identity and controls. The normal worker remains `a030aaa26fbb87cdbc5af958bd471ab6ebccb30dd70bcaf382d7f1c95d99328b`; service worker unchanged. All assets before/after are byte-identical.
- For a static-only payload under the hosting-size gate: `python3 tools/audit-v95/stage-static.py <new-directory-outside-checkout>`. It retains the current and previous immutable runtimes and every driving asset, omitting development-only duplicate `rally.js` and superseded older runtime copies. It does not publish or change the source tree.


## Native browser and ordinary-drive evidence

[Independent browser evidence, fixture, runner and individual receipts](native/README.md) covers **12 scenarios / 210 passing assertions** on this exact production runtime in Chromium 158, ANGLE/SwiftShader WebGL2. V94's control actually navigated away on restoration; V95 did not. The loss is the browser's real `WEBGL_lose_context` event (not a synthetic DOM event). The suite includes driving and ranked restart, an Elite regional duel and countdown, both playing and paused replay, completed WRC results, absent session storage, a failed rebuild then successful retry, a delayed restore, and a second loss during asynchronous restoration. The WRC finish comparison seeds only the final 28 cm, then runs the real finish/record writers; it is not evidence that the hardware drove a full competitive stage.

Independent of these fault scenarios, the ordinary-driving harness drove all eight stages for **15,940 m** with zero wall hits and zero resets. All eight replay tests, stage-pack loads, stage/garage/controller entries, and all **107** existing startup/controls/asset-failure checks passed. The regional race gate and record-integrity tests, ordinary weather and terrain-worker cancellation tests passed. The V89 progress regression now locates the actual loader by function name rather than its old one-argument spelling; its original delayed-sidecar and never-early-100 assertions are unchanged.

If the tab survives but the graphics driver never returns a context, only an explicit reload can start over. Tests are not a physical PC benchmark. They do not certify every driver, device, offline client upgrade or a browser process crash.

## Release packaging and cache identity

| Byte stream | SHA-256 |
| --- | --- |
| Candidate `dist/rally.js` and `dist/rally-cec9a8873de3149b.js` | `cec9a8873de3149b5502e4c345fbeab2650849dbaa9f21d36a8266597f7ba5ce` |
| Final `index.html` (V95 browser title and immutable alias) | `93d5dedc20554a09218f5d32e8aa7aa6acdec14990aeefcc2d0b5a23d946d476` |
| Service worker (unchanged) | `77354d3f4856d1c376897e0f137894ea7689cc4eac9d4c676593798c98cc7ea8` |
| Geometry worker (unchanged) | `a030aaa26fbb87cdbc5af958bd471ab6ebccb30dd70bcaf382d7f1c95d99328b` |
| [Sorted complete public payload manifest](public-payload.sha256) | `aec1669fb759d2e348113d44a75c87c8bab18aa9904d1086a65838a521476045` |

The immutable script basename is also the generation key in the private drive-cache namespace; when the current HTML is loaded it registers `sw.js?entry=<hashed-entry>`. Changing the worker's bytes or erasing an earlier drive cache is unnecessary. The public payload contains 420 files, **264,808,543 bytes** (<256 MiB), including unchanged artwork, sounds, tracks and the V94 compatibility alias. The full source checkout additionally retains its unversioned authoring file and prior historical aliases. To verify the exact staged bytes, run `sha256sum -c /absolute/path/to/docs/audit-v95/public-payload.sha256` from the newly staged public directory. Browser QA consumed this production JS unchanged; the final V95 update to the browser-tab title did not change that JS or the recovery UI.
