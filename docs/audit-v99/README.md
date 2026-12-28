# Rally World V99 | Quiet cuts in a replay

**Reproduction.** Drive under power in sixth, then scrub a playing replay to a point in second or third with the accelerator released. V98's AudioWorklet sounded a gearbox clunk/rev-match and turbo release even though the replay skipped over those events. An impact count changing while muted could also be mistaken for new contact. The native fallback already ignored these discontinuities.

**Cause and fix.** The replay controller already emits an inactive baseline before sending the new frame. The Worklet still compared gears, impact counters and loaded throttle across that baseline. It now records the inactive counters, invalidates its previous gear and disarms the throttle-lift trigger. The first active frame starts the new timeline; the next *real* event fires as usual. Continuous oscillator and filter histories and soft master fades are preserved. The change does not mute or retune normal driving. Both distinct geometry-worker URLs, the previous runtime, and both audio Worklets remain available through this release.

**What was not broken.** Active replay perspective was already fixed in V88: Driver and Behind Driver are interior; Roof, Chase and Cinematic are exterior. Genuine 6→7→6 events for the BMW and Ferrari already reached both audio backends. We retained those fixes. No physics, camera, visual, car, recording, music or sound-preference changes.

| Running production Worklet | V98 | V99 |
| --- | ---: | ---: |
| 6→7→6 actual gear changes | 2 | 2 |
| False shift events on an immediate seek under load | 1 | 0 |
| False turbo lifts on the same seek | 1 | 0 |
| False shift / hit while inactive across changed telemetry | 1 / 1 | 0 / 0 |
| First actual shift / impact / landing after resume | 1 / 1 / 1 | 1 / 1 / 1 |

The same four cases passed for the BMW M4 and LaFerrari, each at 44,100 and 48,000 Hz, on Chromium 158's actual audio thread. The test reads the production gearbox profiles and raw-RPM formula. [V98 capture](v98-baseline.json) · [V99 capture](v99-worklet.json). Separate deterministic tests compared **66,304 stereo frames at each sample rate** and found byte-identical PCM throughout uninterrupted load, shifts, impacts, and landings. [Continuous PCM parity](continuous-parity.txt) · [Sprint baseline](sprint-contract.txt). Measurements establish event/PCM behavior, not the subjective sound on speakers or real hardware FPS.

## Reproduce

- From the project root: `python tools/audit-v99/build.py` regenerates the content-addressed Worklet and runtime from pinned V98 bytes. It also synchronizes the canonical Worklet source.
- `node tools/audit-v99/worklet-regression.cjs dist`: deterministic production processor and stereo-block parity, both rates. `node tools/verify_sprint_contract.cjs` and `node tools/verify_sprint_continuity.cjs` verify the existing driving/sprint contract.
- With Playwright and Chromium available: `CHROMIUM=/path/to/chromium EXPECT_CLEAN=1 node tools/audit-v99/seek-gear.cjs dist output.json`. Requires only local loopback; no recorded assets or external music requests. The diagnostics appendix observes the real processor; it never changes its output.
- `python tools/audit-v99/stage-static.py /absolute/path/to/fresh-directory`. [Exact static manifest](static-manifest.json): 426 files, 267,485,005 bytes. The uncompressed GNU tar including directories was 267,827,200 bytes, 608,256 bytes below the 256 MiB limit. Run `python tools/audit-v99/static-manifest.py /absolute/path/to/staging --write /tmp/v99-manifest.json` to reproduce both the checksum list and tar size. This is not the REL02 headroom redesign.

Runtime SHA-256: `19538af1b1d5d1c04add3b25489d4938d1758f6ad17bffed128270cd52087c06`. Worklet: `35c5b66d841ab8fc60366628af63692d9424f20d1041d4ecb54b31f74c7d9058`. V98 source base: `1105956b3cdf2acc9fc7b0a3d4e569d8bf54fd6a`.

An independent Chromium 158 run used the production replay controller, both actual audio graph backends, and all six vehicle banks. Its [V98 control](independent/v98-browser-matrix.json) and [V99 results](independent/v99-browser-matrix.json) agree: the seek artifact was in the Worklet, not the native fallback. [Vehicle and gear coverage](independent/v99-car-matrix.json) · [Live controls, replay cameras, and context recovery](independent/v99-livedrive-replay-recovery.json) · [Cancel and retry](independent/v99-cancel.json) · [Release byte parity](independent/v99-byte-parity.json).

**Actual finished-stage UI:** On Fafe's results screen, seeking on the replay timeline hit recorded gears **2→5→2**. The V99 worklet produced no new shift or impact on those cuts (or on resume). [V98 game control](independent/v98-seeks-game-worklet-48000.json) · [V99 game control](independent/v99-seeks-game-worklet-48000.json). A software GPU and synthetic inputs were used; this is not a physical-speaker test.

**Rollback.** No save, preference, or replay-tape migration. Revert the shell and deploy the previous immutable V98 runtime/Worklet pair together. Keep the V99 pair accessible to already-open tabs until the next normal rollover.

The first independently tested static directory had 425 files. The final 426-file staging retains one additional, unchanged legacy geometry-worker URL. [All 425 tested files match their final bytes](final-stage-parity.json).

The [complete release workflow](release-acceptance.json) passed all 22 command groups locally, including the previous 21 gameplay/offline checks and the two-rate discontinuity gate. Run `python tools/audit-v98/run-acceptance.py /tmp/fresh-v99-acceptance` to reproduce the commands in an isolated copy. This is not a claim of hosted GitHub Actions or a physical-device test.
