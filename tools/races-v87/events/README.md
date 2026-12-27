# Rally World V87 — Regional races event integration

Start from canonical Rally World V86, runtime SHA256 `8d6d3329aae1148ee86c0ed5b350b0eb5f414df42dd17fd8d2ffb0e66ac52dfa`. The independent guarded installer edits **only** the candidate's `dist/rally.js` and `dist/index.html`. Apply the corresponding V87 rival patch afterward, then rebuild the content hash, HTML/service worker, and release docs in the normal packaging step. Do not copy the QA-only old hash as a published filename. See the combined sibling `v87-rival` release package for actual opponent, collision and closed-course adapter.

```sh
python3 install.py /candidate/dist/rally.js /candidate/dist/index.html
python3 /rival/apply-rival.py /candidate/dist/rally.js
node --check /candidate/dist/rally.js
node test-core.cjs /candidate/dist/rally.js
node test-ui.cjs /candidate
```

The QA-only `test-build` fixture is not included in this archive. Tests use actual production route geography, HTML/runtime, asset bytes and deterministic DOM/GL/input adapters. The original source and asset libraries remain read-only. Independent graphics-capable browser QA and owner PC playtesting are separate release gates.

## Design

- Eight actual authored routes from seed 61. All visible map pins select; dropdown is keyboard/touch accessible; controller uses the existing Y commands view and A to cycle selected controls. Solo or one head-to-head opponent; five selectable difficulty levels.
- Launch from the home map using direct world entry, or reposition and prewarm destination tiles in the same resident world. No new world or renderer on resident race entry. Old geometry worker and pending uploads are closed safely before replacing the destination queue; RAF does not fight the warm-up queue. Actual weather clock persists, while local conditions follow position naturally.
- Equal-distance grid places both cars 8 m before start, aligned to the surveyed route tangent. Duel cars are separated laterally by 2.9 m on all eight, on 6.8–13.2 m roads. Solo uses the centre of its lane corridor. Countdown freezes movement, controls and contest timer for 3 seconds, then both start from the same clock step. Ordered directional checkpoints on existing road; route is never replaced with a GPS shortcut during contest; minimap highlights route and next checkpoint.
- Closed course pauses ambient traffic in both modes and uses only the actual visible opponent in duel. Restore ambient instance upon exit, without respawning whole world. Resident player garage changes during an active race are rejected with reason. Successful recoveries or impossible movement invalidate the record; timing uses V85 wall-step and invalidates severe frame losses. Drive repairs occur only when preparing a new attempt, and explicitly after DNF if exiting to free drive.
- Local best keys identify route/version, car, Solo/Duel and eligible rival difficulty, damage, initial local weather category and driving assist/handling profile. Category describes the starting condition, not a fully identical weather seed across sessions. Practice can finish unranked; no online anti-cheat or leaderboard. Existing Greenvale and old WRC record formats left unchanged.
- Result shows player finish time/placement and PB state; retry and return to free drive are available without navigating; active race exit restores prior route. In finish view keep opponent/traffic frozen until explicit leave or retry. Car swap, teleport and graphics reset cannot create an in-progress ranked record.

## Deep link and test interface

`?mode=world&trial=dunes-sprint&race=duel&difficulty=elite&start=1`

IDs: `white-ridge-frost`, `highland-hairpins`, `pinehaven-forest`, `lake-shore`, `copper-ascent`, `dunes-sprint`, `redstone-canyon`, `mesa-sunset`. Difficulties `rookie`, `club`, `sport`, `pro`, `elite`. With `qa=1`, `stageTest.trial`, `stageTest.trialRival`, `stageTest.trialPins` expose test state. The live event session consumes the launch request so refresh does not accidentally mint a partial record.

`test-core.log` contains all eight actual grid/route results, verifies full directional gate order and 3-second countdown, timing fractions, car/condition/rules key separation, no high-speed teleport PB, and dropped-frame invalidation. `test-ui.cjs` exercises the hashed entry and real menu handlers, pin dispatch and direct launch, countdown, ordered checkpoint result, resident trial selection and return; its staged checkpoint placement tests lifecycle only, not race time. Physical frame-time, gamepad hardware and subjective experience are not claimed.

## Final release checks

- Exact integrated pre-marker candidate `f0ae039541e86e9e85293cdf7b49acffe2c3afef80df3046e436e0deb3c61c38`: all eight core routes tested (`test-core-final.log`). Independent engine QA reported Chromium selected a map-based Elite duel, observed countdown, both cars moving after GO, returned to free roam; no page/GL errors, long-frame attempt appropriately unranked.
- `test-ui-hardened.log`: actual production-bundle deterministic UI pass (pre-final marker style), all eight clickable spots, correct selected Elite deep link, real 3-second countdown frozen, same-world far teleport terrain prewarm, unchanged weather elapsed clock, invalidated long-frame record, staged finish/leave, and 2.5 seconds of active Elite duel with actual BMW opponent progressing 13.34 m. This is a functional timing and UI test, not a PC performance measurement.
- Final map marker style uses 19–22 CSS px circles with 14.5 CSS px nearest-hit radius; `test-markers.log` verifies every pin selectable at ±14 CSS px and minimum 33.05 px spacing at 320 px map width. Tests also cover 480, 800, 1280 and 1920 px map widths. Exact marker-polished final combined SHA256 `c0a30f412471efd86d19defed0a05f3711a132ca3da135ee28943438b50ecb69` when applied to f0ae. The bundled `trial-ui.js` already includes the marker improvement. `marker-polish.py` is supplied only for applying this one delta to an existing f0ae candidate; do not reapply after a fresh install.
