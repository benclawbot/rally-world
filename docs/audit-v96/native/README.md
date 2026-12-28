# V96 · What the browser actually did

| The actual car is streaming | The selected frame is finishing |
| --- | --- |
| ![Fafe loading at 46%: Audi model 0.9 of 3.8 MiB read, 28 of 30 jobs finished.](vehicle-stream.png) | ![Fafe at 99%: the graphics processor is finishing the selected view and Cancel remains available.](gpu-wait.png) |


This is the actual game in Chromium 158, 960 × 680, WebGL2 on ANGLE/SwiftShader. Local, immutable production bytes were served to the browser. The full desktop graphics branch was exercised by suppressing the optional driver-name extension that normally selects compact graphics for this software renderer. This is not a test of a physical graphics card, a live CDN, or sustained driving FPS.

## Did it make the game load faster?

**It made one expensive phase much faster; it did not consistently make the entire startup faster.** In the full desktop world the twelve lake meshes were being regenerated despite already having packed assets on disk. In controlled runs, the V95 callbacks for lake 1 through lake 12 alone were more than four seconds apart. With the new, validated packs, the complete lake phase took 0.565 s cold and 0.372 s on a primed-cache return in C5 (0.535–0.567 s in a separate C4 pair). [Every vertex and index input matches the V95 fallback](lake-input-parity.json). A first visit now trades CPU work for about **5.12 MiB** of additional packed transfers; compact graphics does not request these packs.

The rest is less simple. The old loader could uncover a scene as soon as the CPU submitted its first frame, while the GPU was still busy. The new loader waits for a nonblocking GPU fence. Comparing the old bar's “100%” to the new bar's “100%” would compare different events. The table shows when the browser **observed** the GPU finishing the same selected frame. On V95 the independent observation was passive, allowing later frames to submit and its callbacks to arrive less frequently; even this comparison is not a pure throughput benchmark.

| Scene | V95 cold | V96 C5 cold | V95 cached assets | V96 C5 cached assets |
| --- | ---: | ---: | ---: | ---: |
| Fafe · Audi · chase | 8.396 s | 15.675 s | 10.026 s | 5.793 s |
| Pinehaven · Subaru · compact · chase | 25.644 s | 26.416 s | 24.384 s | 21.838 s |
| Pinehaven · Subaru · full desktop · chase | 49.284 s | 30.392 s | 48.660 s | 30.266 s |

Each cell is one observation from navigation. “Cached” uses primed browser Cache Storage, not a proven native HTTP-cache or offline run. [Development trace summaries](development-ab.json) identify every runtime and retain the actual frame submission, fence, subsequent RAF and usable-state timestamps separately. These timings are **V95 versus C5**; don't silently reuse them for a later executable. The final candidate retains the lake geometry and bounded GPU gate but has further fixes to the slow-GPU status, failure handling and game-audio lifecycle. A physical-PC repeated benchmark at fixed scene and camera is still needed. The next performance investigation should separate the main-thread and worker costs of the 953 near-terrain jobs in the full profile; no scenery was removed in this pass.

## Final release checks

**17 of 17 independent native cases passed, plus a separate ordinary player-URL smoke.** The [signed-off compact receipt](independent-receipt.json) retains the tested executable identities, comparison cells and confirmed scopes.

The [exact-release receipts](release-acceptance.json) are separate from the timing study. They identify the final runtime and shell, renderer branch, interruptions injected, stage and car after retry, keyboard movement, and any reported GL/page errors. Audio is measured from an analyser on the active game mix, not from speakers or a microphone.

The normal Fafe/Audi test observed the final GPU signal at 9.037 s and the first uncovered RAF at 9.061 s. The full Pinehaven/Subaru test observed them at 33.405 s and 33.458 s; it used 12 baked lakes and zero fallbacks (0.804 s for the lake phase). Real throttle moved both cars. These are individual software-renderer smokes, not typical PC load times.

The [ordinary player URL, with no QA mode or debug hooks](ordinary-game.json), separately drove, accelerated and advanced the race clock; Main menu returned to all eight stage choices.

In both modes, cancelling at 99% and holding the throttle gave zero additional scene draws and zero measured active audio signal. Retry returned to the same selection and drove; the active engine mix became audible in the analyser while the menu track stayed paused. The earlier failed test had nonzero engine audio after Cancel, despite no visible driving session.

The slow-load fixture delivered the selected 3.8 MiB Audi model in twelve chunks, producing thirteen distinct 0.0–3.8 MiB labels. An injected HTTP 503 for the critical cockpit stopped this run at 54%, disclosed the error, and recovered through the actual Retry button. A separate roof-camera run delayed 21 real image-decode completions by 1.1 s each (overlapping, not 23 s of serial work) without falsely exposing a completed game. A corrupt lake pack in the full desktop world correctly gave 11 baked and one procedural fallback and remained drivable.

The forced no-fence compatibility path yielded a visible animation tick without reporting GPU confirmation. A simulated hidden tab held at 99% with no live drive or hidden fence polls. A simulated persisted page transition offered Retry rather than a dead loader, and cancelling a near-world build at 33% preserved its selected spawn and recovered through Retry. These lifecycle fixtures do not establish OS-level behavior on a particular PC.

Real WebGL context interruption was also tested **after** a drive started. Both WRC driver view and full Open World roof view retained the same run/course/distance and camera, rebuilt the renderer, and moved again after Continue. The interrupted timed WRC run correctly became practice; free roam did not become a ranked or practice trial. The restored full-world renderer still reported 12 baked lakes and zero fallbacks.

| Fafe · selected Audi | Pinehaven · selected Subaru |
| --- | --- |
| ![First uncovered Fafe driving view, with the selected Audi at the timed start](fafe-first-frame.png) | ![First uncovered Pinehaven driving view, with the selected Subaru at the requested spawn](pinehaven-first-frame.png) |

### Reproduce a selected case

From the repository root, on Linux with Node 22.17 or newer, install the two pinned optional tools in the ignored test directory. This is separate from the game download and uses no online source of game assets. The runner serves the distribution bytes you supply to a local browser fixture; its exit status is nonzero if the requested test fails.

```sh
cd tools/audit-v96/native
npm install --prefix .ci-browser --save-exact @sparticuz/chromium@158.0.1 playwright@1.62.1
QA_FENCE=1 QA_EXPECT_QUIET=1 node run.cjs ../../../dist wrc fencecancel
QA_FENCE=1 QA_EXPECT_QUIET=1 node run.cjs ../../../dist world fencecancel
QA_FENCE=1 QA_EXPECT_QUIET=1 node run.cjs ../../../dist wrc fenceloss
QA_FENCE=1 QA_FULL=1 QA_GRAPHICS=high QA_CACHE=1 node run.cjs ../../../dist world normal 2
```

To run the passive baseline observer without changing V95 gameplay, use an exact unpacked V95 distribution instead of `../../../dist`, and set `QA_BASELINE_FENCE=1`. To compare actual fallback geometry with the release's decoded packs, use `node verify-lakes.cjs /path/to/v95/dist ../../../dist`. This directly evaluates the old runtime's fallback and compares every required vertex and index input; it does not compare the new baker only to itself.
