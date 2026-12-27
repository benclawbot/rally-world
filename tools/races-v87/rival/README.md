# Rally World V87 — regional head-to-head opponent and closed course adapter

Sibling module `trial-rival.js`; guarded installer `apply-rival.py`. The user requested an optional simultaneous race against exactly one AI rival with five levels. The opponent is an **amber BMW M4** (or **blue LaFerrari** if player selects Ferrari), not a claim of identical rally-car physics; the HUD discloses its real model.

## Integration
`python apply-rival.py PATH/TO/dist/rally.js` on clean V86 or V87-events-patched source. This inserts one JS module, preserves the single existing traffic instance, and narrowly adapts its update/visible/contacts/cars methods. Guarded anchors reject accidental patching twice. Rehash and build the actual served content through established Sites workflow.

- `start(car,trial,difficulty,grid)`: immutable trial from trial-core; grid.rival actual {x,z,heading}, no movement until first race-fixed tick.
- `closeCourse(car)`: solo freezes ordinary NPC list; returned visible/contact/cars arrays empty.
- `tick(car,dt)`: advance only after GO, finite 120 Hz physics steps, elapsed same unpaused wall timestamp as player, gate direction/crossing checks.
- `status()`: race model/name/difficulty, finish time, checkpoint index, measured progress, x/z heading for minimap and renderer.
- `stop(car)`: stop race, restore real traffic instance without world reload, clear previous rival, remove only resident traffic within 14m of returning player's position to prevent reappearance overlaps.

Uses existing BMW and Ferrari actual geometry, paint choices, tyre-follow, headlight and contact-shadow pipeline; no new model assets. No artificial catch-up rule or player lead/progress speed feedback. Bounded bicycle steering, grip-limited longitudinal/lateral acceleration, lookahead for curvature and braking, six-car player uses existing shared impact solver. Opposition has actual approximate mass/power values for its mesh. Driver difficulty changes reaction time, % available acceleration, braking and lateral precision. Weather is evaluated at opponent location using the same clock, not the player's race lead. Extra wet/snow safety reserve supplies braking and steering headroom. It is not a full player dynamics simulator.

## Tests
Run with Node and actual V86 assets (constructor/runtime VM, no pixels rendered):
```
HZ=120 node test-rival.cjs PATH/TO/PATCHED/dist/rally.js PATH/TO/REPO > final-results.json
HZ=120 TRIAL=mesa-sunset LEVEL=elite WET=.95 node test-rival.cjs PATH/TO/PATCHED/dist/rally.js PATH/TO/REPO
HZ=120 TRIAL=white-ridge-frost LEVEL=elite WET=.95 SNOW=.95 node test-rival.cjs PATH/TO/PATCHED/dist/rally.js PATH/TO/REPO
node contact-qa.cjs PATH/TO/PATCHED/dist/rally.js PATH/TO/REPO
```
Test harness uses the repo's tools/next/events/trial-core.js and game geometry packs. Dry/wet values injected for repeatability of physics tests. No physical PC GPU FPS, sound, pixel or human-fun claims.

40/40 dry rival finishes, eight routes × five levels, measured actual consecutive gates, no wrong direction and no contact. Times in seconds, Rookie / Club / Sport / Pro / Elite:

|Route|Rookie|Club|Sport|Pro|Elite|
|---|---:|---:|---:|---:|---:|
|White Ridge|133.765|118.684|108.170|100.074|96.790|
|Highland|100.245|89.747|82.418|76.778|73.533|
|Pinehaven|110.848|99.005|91.118|84.968|81.470|
|Lake Shore|65.218|59.022|54.519|51.183|48.822|
|Copper Ascent|72.214|64.807|59.680|55.853|53.475|
|Dunes|67.659|60.888|56.077|52.042|49.851|
|Redstone|119.832|106.994|97.909|90.810|86.508|
|Mesa|82.431|74.550|69.015|64.482|62.821|

Two brief Elite shoulder excursions in dry runs (0.50s White Ridge, 0.75s Mesa) stopped neither race; remaining 38 have zero. First draft failed Mesa Elite. Refining curvature, lateral budget and speed reserve removed the dry failure. Extreme .95 wet Mesa Elite previously stalled; final local weather safety reserve gives **82.370s, 59/59 gates, zero impact/offroad/wrong-way**. Dry identical Mesa retest remains 62.821 seconds with all same recorded movement metrics. Combined wet/snow cover .95/.95 (conservative synthetic bound) White Ridge Elite gives **214.446s, 56/56 gates, zero impact/offroad/wrong-way**, max 83.1 km/h. Earlier pre-weather-reserve Ferrari wet stress completed Redstone; retest in integrated release recommended.

Production collision fixture: actual Sn physics car rear-ended rival after 46 fixed steps; player retains 38.3km/h, opponent receives forward velocity from 3.48 to 11.78 m/s (rather than resetting a car to zero). All eight measured grid clearances: at least 1.01m road-edge margin and ~1.01m lateral gap for representative vehicles. Solo closure validated exactly zero ordinary visible/collision objects despite normal traffic step; stop restores same far ambient car object with identical pose and no rival leak.

Dry matrix was executed with final dynamics before a strictly dry-identity status/closure/local weather API patch. Final wet reserve multiplies by exactly 1 under dry test prescription; exact Mesa elite retest matches prior JSON byte-for-byte. The archived results identify tested conditions; integrated browser/physical owner tests remain separate.
