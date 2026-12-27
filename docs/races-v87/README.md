# V87 Regional Challenges & Head-to-Head

Eight selectable Open World routes on the existing map (18.785 km total); Solo time trial or simultaneous Head-to-Head against one NPC (Rookie, Club, Sport, Pro, Elite). The chosen mode prepares the actual start grid and starts a three-second countdown; both cars stay stationary until GO. The minimap follows the authored course, arrows and distance indicate the next checkpoint, and a result allows retry or leave. Selecting another route in an active world preserves resident scenery and the weather clock; the new location samples its own local weather. Closed courses temporarily suppress ambient road traffic and restore it on exit. The rival uses the original BMW/Ferrari asset family and production contact pipeline, with bounded route driving influenced by local grip, curvature, braking, reaction and skill, not player rank or catch-up bonuses. No new models or map geometry.

## Verification

- Exact current runtime SHA-256 `c0a30f412471efd86d19defed0a05f3711a132ca3da135ee28943438b50ecb69` as tested. All 406 asset/worker files identical to V86; runtime +40,506 bytes.
- 40/40 full rival runs, all eight courses × five difficulty levels; event-specific times strictly faster at each level, zero contacts and wrong-way in dry matrix, two brief shoulder excursions at Elite. Extreme wet Mesa and wet/snow White Ridge tested after tuning safety reserves. These are deterministic rival physics simulations, not human lap estimates.
- 8/8 staged production course lifecycle tests, 421 ordered gate crossings, correct result/retry/leave with no implausible PB or carried rival; no world replacement. Deliberate staged positions test rules rather than human race times. Independent 96 core rule attempts and 1,040,886 ticks. Genuine far resident prewarm tested separately.
- Actual Chromium software renderer: map pin select, Dunes Elite Duel, 3-second countdown state/zero speed, active BMW, route on minimap, launch and leave. Large-pin final c0a30... image and actual prior f0ae gameplay screenshot differ only in map marker polish. This is not a physical-PC FPS benchmark. Long software frames correctly made a race unranked.
- Record rules separate car, mode, difficulty, weather condition, damage and driving options; recovery, discontinuous movement, car change or lost race-clock time invalidates ranked PB. Existing WRC and Greenvale remain available. No online leaderboard or network multiplayer.

![Actual final selectable route map](map-to-duel-map.png)

![Actual head-to-head driving interaction in local software renderer](map-to-duel-drive.png)

[Event installer and tests](../../tools/races-v87/events) · [rival module and tests](../../tools/races-v87/rival). See `final-all.json`, `wet-mesa-fixed.json`, `snow-fixed.json`, `resident-marker-final.json`, `session-marker-final.json`, `test-ui-hardened.log` and `marker-final-parity.json` for evidence. User-PC performance remains an explicit validation gate.

## Full audit roadmap

[75 prioritized V86 audit entries](audit-roadmap.csv), including some linked cross-domain findings. Keep existing map, original models and gameplay quality; fix proven correctness, then instrument real PC frame pacing and asset/loading cost, vehicle contact/chassis, sound, progression, visual continuity and content depth in separately tested releases. Optional large changes (e.g. live networking or hardware-specific rendering) are staged feasibility tasks, not automatically part of the baseline release.
