# Independent browser recovery QA · Rally World V95

Exact production entry SHA-256: `cec9a8873de3149b5502e4c345fbeab2650849dbaa9f21d36a8266597f7ba5ce`. Baseline V94: `cd70af236c393b43c889055439fb2c917b0cd6f9dca26f65966d2345598bffa6`.

**12 acceptance cases, 210 passing assertions on this candidate.** The V94 negative control reproduced the navigation/drive-loss bug. No uncaught page errors or failed local asset responses in the final evidence.

Engine: `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.8127.0 Safari/537.36`. WebGL renderer: `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`. These are native Chromium WebGL2 lifecycle tests running on a software GPU, not physical-PC FPS or a claim about a real driver crash.

The unmodified V94 entry reloaded a moving Fafe run (15.61 m) and switched to attract/demo (1460.11 m on the new document). Native `WEBGL_lose_context` loss and restore, not synthetic DOM events, were used for all interruptions.

| Case | Proof | Passing assertions |
|---|---|---:|
| [`normal`](normal.json) | Uninterrupted Fafe run and clean timing / record control | 4 |
| [`wrc`](wrc.json) | Ranked WRC loss, practice finish, no best, fresh ranked restart and response to controls | 29 |
| [`world`](world.json) | Free drive, two independent losses, exact pose and weather, controls live | 27 |
| [`event`](event.json) | Running Elite Dunes Sprint: rival, physical positions, checkpoints, timer, practice and clean restart | 27 |
| [`countdown`](countdown.json) | Initially valid Elite duel countdown: interruption causes invalidation, new countdown valid | 15 |
| [`replay`](replay.json) | Paused cinematic replay: position/tape remain, play advances after explicit resume | 15 |
| [`replay-live`](replay-live.json) | Moving replay: playback pauses during recovery and resumes after acceptance | 15 |
| [`results`](results.json) | Finished WRC results/times/records survive graphics rebuild | 15 |
| [`fail`](fail.json) | Native loss, one deliberately refused reacquisition, explicit Retry then healthy graphics and live controls | 16 |
| [`storage`](storage.json) | Unavailable session storage throughout native interruption and restoration | 15 |
| [`withhold`](withhold.json) | Browser withholds restoration beyond 15-second warning; no navigation/automatic discard; later restore succeeds | 16 |
| [`overlap`](overlap.json) | Second actual native loss during first asynchronous renderer rebuild; no duplicate overlay or stale commit | 16 |

## What was measured
- WRC: actual held throttle moves the live car. The fixture then seeds only the final 28 cm of a completed test run and uses the real finish/record-writing code. An uninterrupted benchmark record and a graphics-interrupted practice result are differentiated. The test did not simulate an entire full-length timed stage.
- Open World: compares exact in-memory pose, heading, velocity, gear, clocks, weather, event and rival state on both sides of restoration; checks the native context and rebuilt game renderer, fresh input, and ranked restart. A separate valid countdown attributes invalidation specifically to graphics interruption rather than a software-renderer long frame.
- Replays: both playing and deliberately paused sessions retain tape and playback position. Finished-results handling is checked independently.
- Faults: loss and restoration are real native events. The failed-rebuild case additionally refuses exactly one `canvas.getContext("webgl2")` call through a test-only wrapper; the retry must rebuild into the same live run. The overlapping case interrupts the first asynchronous rebuild using a second native loss. No actual user browser data, external endpoints, or production site were modified.
- The headless browser served verified unmodified `dist` byte streams from a private in-memory same-origin route. SW interception was disabled for deterministic release-byte selection; this does not certify PWA/offline upgrades. The separate managed preview reported WebGL2 unavailable, as expected. Browser restart, tab eviction or manual reload are not recovery claims.

## Reproduce
Set up isolated `qa/dist` with the harness (`bench.html` renamed to `index.html` plus `runner.js`), and the unchanged complete V94 and V95 distributions as `qa/dist/v94/` and `qa/dist/v95/`. Install Playwright and the pinned Chromium CI package into `qa/.ci-browser`. Run `NODE_PATH=<playwright node_modules> node run-browser.cjs baseline normal wrc world event countdown replay replay-live results fail storage withhold overlap`. The fallback host is virtual; no separate server or publication is required. Multiple concurrent SwiftShader jobs can take longer and their wall-clock times are not performance measurements.

## Revisions rejected
Earlier V95 candidate `1d06cbfe…` could throw `Could not allocate outsideTex` when the browser invalidated graphics before delivering the loss event; a live stage could then stop advancing despite a recovery dialog. The accepted candidate guards this interval and passed control-resume after restoration.
