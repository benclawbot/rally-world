# Rally World V89 — reliable performance measurement and loading

Three audit items closed without changing the engine's default rendering choices or replacing artwork. Patch is isolated, not published by this agent.

## Player workflow

1. Open a normal stage or Open World and open **Graphics** from the main/pause menu.
2. Select **Record 2-minute PC test**, return to driving, and drive normally. Alternatively append `benchmark=1` to an ordinary game URL. The run is armed before driving and can survive the pre-start navigation/reload. The existing rolling FPS indicator stays available.
3. Test stops after 120 seconds of active visible gameplay/replay, and offers **Download benchmark**. At any time stop early via Graphics → **Stop & save partial test**. The report is local JSON with the full bounded raw frame-time sequence. The latest result persists locally and can be downloaded from Graphics on a later visit. Browser-storage failure does not prevent downloading the in-memory report. An interrupted page navigation saves a report marked incomplete, rather than inventing a final result.
4. For diagnosis, test the user's actual PC in both modes, at a named output resolution/preset, while moving through dense foliage, a wet road and camera switches. Download and share the resulting file manually. A 20-minute soak is a separate longer hardware validation. No report is sent automatically anywhere.

Do **not** combine `perf=1` with this benchmark: the old debug full-GPU timer disables the road-depth experiment because WebGL permits only one active timer query. The V89 benchmark uses no GPU queries and refuses that conflicting debug mode, instructing the player to reload normal play. The ordinary `?benchmark=1` query does not set `perf=1` or force the road-depth decision; the original renderer policy is byte-identical. Existing `perfFixed`/forced `roadDepth`/vegetation/extreme flags, if present, are recorded in the report. The game still adapts quality normally.

### Metric definitions and limits

- Time is `performance.now()` at successful renderer canvas submission, between successful presented game frames (held attempts stretch the interval). This is not a GPU execution timestamp or physical display scanout. Pauses, menus and hidden document time are excluded; interrupted nonpresented tails are separately reported.
- 120 seconds of active time; full counts of presented/held frames, completed intervals, >33/50/100 ms hitches and >50 ms per active minute. P50/P95/P99 nearest-rank, maximum, average FPS/interval, mean of slowest ceil(1%) converted to equivalent FPS, plus P99-equivalent FPS reported separately.
- Capture buffer allocated only when the explicit benchmark begins: 131,072 Float32 values (512 KiB, enough for over 1,000 Hz for two minutes). Counts still cover every frame beyond that capacity, and percentile completeness is explicitly flagged if raw samples overflow. Sorting and disk/browser storage happen only at finish/partial stop. Metadata is sampled approximately once a second (maximum 256 rows): adapter/vendor/WebGL/browser/CPU hint/output and actual render size/scale/preset/AA/HDR, camera, selected car, speed, virtual position/weather, tiles, pending/fallback stats, actual road-depth decision and lake passes. Exact GPU driver version is unavailable through ordinary WebGL, not fabricated.
- Default inactive path performs no benchmark buffer allocation, GL parameter query, local-storage report parse or per-frame sorting. One constant boolean check is added to the existing frame callback. The old rolling HUD is not removed. Explicit recording uses a small status message; no hardware claim is made from the software browser tests.

## Loader fix

One monotonic phase controller handles asset completion, renderer preparation, streamed terrain/road tiles, baked lakes, vegetation/shader preparation, cockpit/mirror/dashboard warmup and final commit. Asset counts are actual completed load/decode tasks, including the delayed wreck sidecar; no estimated bytes presented as measured progress. Terrain and lake counts are actual callback counts. Earlier/stale phase callbacks cannot lower the percentage or restore an earlier message. The final 100% is emitted only after `rallyBootV85.commit` and existing warmup/ready sequence completes (both WRC and Open World). Labels identify the work underway; 100 cannot appear during asset-only loading. This is a correctness/clarity patch, *not* a claim of shorter boot time.

## Worker-path QA fix

`drive-native.cjs` resolves the hashed published worker from the real loader constant (or legacy explicit inline URL only if present), verifies its SHA-256 filename, and never silently substitutes an older file. Positive `WORKERS=1` requires created/ready worker threads, actual submitted jobs, returned and production-pool accepted results; worker errors, missing results or unexpected optional decoration fallback fail the test. `WORKERS=fail` deliberately injects init failures, requires actual CPU fallback and zero accepted worker results. `WORKERS=0` is an explicit no-worker control. Lifecycle/queue regression fixtures now use current `dist/rally.js` or an explicit source path; they no longer depend on missing snapshot files.

Actual merged V88 baseline 480 moving-pose worker-on run: **3 ready threads, 538 submissions, 538 returns, 538 accepted, zero errors/missing and zero decoration fallback**. Main-thread prepare P50/P95/P99 ≈0.170/0.529/1.163 ms in this software-V8 source exercise; not physical PC FPS or paired GPU evidence. Intentional failure run took the actual main-thread geometry path (see raw metric JSON). 12 reordered boot jobs, 150 reordered live jobs, malformed worker pack, stale fingerprint and close regressions pass; reversal from 892→827 m retains the expected fine tile.

## Reproduction

```
python apply-perf.py INPUT_RALLY_JS INPUT_INDEX_HTML OUTPUT_RALLY_JS OUTPUT_INDEX_HTML
node --check OUTPUT_RALLY_JS
node tests/benchmark.cjs OUTPUT_RALLY_JS benchmark-fixture.json
node tests/progress.cjs OUTPUT_RALLY_JS
node tests/render-policy.cjs INPUT_RALLY_JS OUTPUT_RALLY_JS
node tools/performance/pool-lifecycle.cjs OUTPUT_RALLY_JS
node tools/performance/queue-regression.cjs OUTPUT_RALLY_JS
# Within assembled repository containing matching dist/assets and fingerprinted worker:
WORKERS=1 FRAMES=480 SPRINT=1 TURN=1 node tools/performance/drive-native.cjs dist/rally.js
WORKERS=fail FRAMES=150 SPRINT=1 TURN=1 node tools/performance/drive-native.cjs dist/rally.js
```
`apply-perf.py`, `boot-progress.js`, and `pc-benchmark.js` must stay together when applying the guarded patch. The patched worker QA scripts live in `worker/` here and should replace their corresponding repository `tools/performance/` files. All anchors require unique matches; inputs are never overwritten. Rebuild fingerprinted runtime references using the existing release stamping pipeline. HTML uses existing Graphics dialog; keyboard, touch and gamepad menu navigation include the new actions (hidden/disabled choices cannot be focused).

### Verified deterministic results

- A complete 120-second injected-time test with two held frames, one 450 ms stall, and a 60-second pause: 7,175 real simulated presentation intervals, 7,175 captured, 0 overflow; one >33/>50/>100 ms hitch retained permanently and max 450 ms. P99 alone is near 16.67 ms; slowest-1%-mean equivalent correctly drops to 44.08 FPS. Paused wall time does not become a fake 60 s hitch. Stage/weather/camera metadata, local persistence across reloads, interrupted partial report, inactive no-buffer/no-GL-query behavior and legacy-perf conflict guard passed.
- Loader exact task accounting exercised for Fir Pass, custom WRC with cockpit variant, Open World and bundled custom stage including delayed sidecar promise: total reached only after final task. Weighted phase controller rejects stale callbacks and permits only one post-ready 100% event.
- Legacy held/presented FPS test passed: 60 attempted RAF ticks / 30 actual presentations = 30 FPS, existing 1% low and normal 60 FPS case unchanged. Road-depth GL timer policy source exactly unchanged and `?benchmark=1` yields the same initial normal policy.

### Real browser proof (software WebGL2 only)

Unmodified patched candidate `47fc9a2ac5a190d1d010726f7c79f8a08e777a2a19681ca4a3ad58552562cf16` at 800×450 in real Chromium SwiftShader. Fafe WRC 36 positive progress updates, Open World 102. Both monotonic, 100 only at actual ready, no page/GL errors, High preset preserved. Fafe asset tasks end at 30/30 and 80% then engine 82→93, shader94, cockpit97→99, Ready100. Real keyboard driving, Options→Graphics, stop/save partial test, localStorage and an actual browser JSON download verified identical. The genuine partial report captured 6.203 s of active software play, 14 presentations / 13 completed intervals and retained a 3,099 ms software stall; the report explicitly identifies SwiftShader, and is not the owner's physical GPU FPS. The synthetic time fixture separately proves entire 120-second retention. `V89-progress-proof.jpg` uses normalized independent actual DOM timelines from V86 and this test, showing monotonicity only (not controlled speed comparison). `benchmark-ui-real-browser.jpg` is the actual dialog at 800×450.

The guarded patch also applies without editing anchors to the map agent's integrated b94024a1… source and HTML (result 8e0e69457b1aa307…; syntax passed). No canonical or live changes here. Actual final merged candidate will be checked by the root release process.

Synthetic time is clearly distinguished from real browser/gameplay reports; physical GPU/PC frame pacing is still an owner-device validation task.
