# Rally World V85: timed runs, braking, and airborne contacts

**Implementation and evidence, not a live release.** Input is the V82 production entry, SHA-256 `fc515839b28047827ac2a91ee07283e948800b71bd2dec60e65f6097beb6f021`. Physics-only output is `24554e268589fddef34fadc3bc910b820e62dbb5c09225807d0bf2653ffe5246`. Other independent release slices will change the final hash. No physical GPU, PC frame rate or physical steering wheel was measured here.

## Apply and reproduce

1. Run `python3 apply.py input.js output.js` once. The patch asserts every local text anchor (duplicate/missing anchor aborts before writing). It accepts independent edits elsewhere. Do not overwrite the original source or edit either live publication while validating.
2. Point `node test_v85.cjs output.js original-v82.js path/to/dist/assets` at the exact runtime and original packed assets. This invokes the actual Ks RAF driver, Sn physics, replay timing and PB writer with renderer, inputs and browser UI adapted. The reported Hz values are controlled RAF inputs, not graphics benchmarks.
3. Run `node test_site_house.cjs output.js original-v82.js path/to/dist/assets` for the real packed German half-timber house and traffic height regression. The unmodified world parser and colliders operate on the production asset pack; WebGL setup is simulated. No new artwork or invented obstruction was used.
4. Run `node test_traffic_v85.cjs output.js original-v82.js path/to/dist path/to/tools/traffic-contact-v80/test.cjs`. That suite originally used an historical V79 negative control known to stop at 0; V82 already preserves momentum. The wrapper replaces only that negative control with an independent V82 baseline and requires close equality, retaining all candidate assertions. Running the unmodified V80 suite with the current candidate in both input slots fails this obsolete negative-control assertion; it is not a failure of the V85 impact behavior.
5. Create an isolated dist with the candidate as rally.js AND its SHA-derived entry name, point index.html to its actual hash, and mount a read-only copy of the original assets there. From its project root run `node tools/test_full_geometry_drive.cjs`, `node tools/test_player_replay.cjs`, `node tools/car/test_speed_envelopes.cjs`, and `node tools/full-damage/physics/test_wheel.cjs`. Original tools are in the repository.

## Results

| Scenario | V82 | Candidate |
|---|---:|---:|
| Four real driving seconds at 5 Hz | clock 2.30 s, traveled 31.09 m | clock 4.00 s, 70.86 m; same distance as 60 Hz |
| One big update per second over 4 s | severe undercount | clock 4.00 s; bounded 120 physics ticks total, PB refused |
| 3% → 4.5% pedal: one-second full-turn yaw, six cars ± steering, dry tarmac | 11.42–20.03% drop | 0.40–0.94% |
| Same test, packed snow | 3.14–19.60% drop | 0.95–1.78% |
| Ferrari at 72 km/h, actual German house, airborne 1.81 / 3 / 5 m | no contact | contacts house; clears roof entirely at 11 m |
| Controlled moving rear-end impact (30/60/120 Hz; day/night) | player 76.21 km/h after impact | unchanged; struck vehicle gains momentum |

- Deterministic 120 Hz physics; preserve fractional time between RAFs. Up to 30 steps per frame (250 ms). On severe stalls extra time advances the unpaused race/replay clock but is not simulated, keeping work bounded. Parked idle before run, pause, hidden tab and garage do not earn race time; clear timing flags on restart. Existing focused test covers still-open pause/hidden/garage, replay mid/end clocks and clean vs disqualified finishes.
- Legacy high scores remain readable as **legacy**; new comparable records use a distinct fixed-clock namespace. DNF records still cannot become a PB. Greenvale applies the new timing rule only during its timed gates.
- Ordinary light braking now blends the calibrated rolling solution into the transient axle solver rather than switching contact models at 4% pedal. Lever slides, strong pedal pressure and genuine throttle/lift transitions retain axle behavior. The street BMW and Ferrari apply drive torque to rear wheels only, even with the lever held. Base rally AWD distribution and approved gearing are unchanged.
- Low obstacles may be cleared; tall houses and elevated moving NPCs are tested using vertical extents. Static collision radius and front/rear reaches are taken from the existing model dimensions, not a single Subaru-sized capsule. The urban overhead/deck fixture remains passable underneath. Shipped V82 house at (8021.4942, 1091.9417) spans 9.094 m from foundation to top. Low rail and different Ferrari/BMW side clearances tested. Baked bounds are used when available; some legacy trees and rocks still use height proxies, and static body footprints are rounded approximations, not per-triangle crash physics.
- All eight WRC routes (15.94 km) completed without hits/recoveries on the test route. Complete replays for the eight actual tracks retained 587 measured checkpoints and passed seeks, finish, landing audio and recovery discontinuity assertions. All six street/rally hot-swap and speed/launch profiles passed. Traffic suite includes 3,000 random impulse momentum/energy cases, 42 direct cases, six integrated driving cases, six NPC recovery cases and exact nonbraking WRC traces. Actual packed low-stone/wheel injury test passed.

These are functional regression results, not a claim of 60 FPS, a complete real-world car model, or a physical wheel/controller playtest.
