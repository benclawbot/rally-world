# V88: driving integrity, audio and optical correctness

Exact merged runtime SHA-256 `c1fa9c1d812f1c794ecab2960349fad803d733967c7b7bc1df7f1eac0afcf58f`. Existing V87 eight regional trials, countdown and opponent remain. All 406 existing asset/worker files are byte-identical to V87.

## New improvements

- **WRC records:** per-car, class and aggregate, with clean and recovery-assisted records separated. The prior aggregate/legacy records remain readable. WRC DNF, severe dropped frame and wrong vehicle cannot write a qualified record. V87 regional event rules are unchanged. Fixes UX03/VEH02 (with V87).
- **Crossing speed:** timed WRC finishes preserve the real crossing velocity and replay state, rather than zeroing speed in a single simulation tick. Current result overlay remains at finish, no drivable stop-control extension yet (VEH03 partial). Finnish yellow-house crest now presents a 75 km/h safe approach recommendation before the hazard; four eligible cars were independently tested with the authored geometry retained (VEH01 advisory, high-speed line authoring remains a future refinement).
- **Audio:** active replay camera owns listening perspective; native fallback seventh-gear shifts work, replay impact events preserve serial, strength and material kind in bounded sidecar without changing tape stride, decode queue capped at four and 12 MiB recently decoded car banks; no direct-drive menu music request. No sample/music changes. AUD01/02/06/09 covered to scoped extent.
- **Lighting:** normal OW/WRC headlight fields now reach airborne rain/snow; smooth near-field road beam edge; distant impostor angle moves through narrow blend, no hard 45-degree snap. AA policy protects unknown/modern Radeon iGPUs in manual Ultra, without degrading Auto/High shader material quality. VIS01/02/03 and ENG09 scoped corrections.

![Real matched headlight edge comparison](V88-headlight-before-after.jpg)

![Real matched rain coupling proof](V88-rain-coupling-visual.jpg)

## Validation

All independent slice tests and merged spot checks were on actual production runtime. Visual native matched 13 pairs / 10 unique scenarios, 125 targeted tests, no GL errors. Merged rain roof frame exactly matches verified visual candidate and identical submitted geometry; WRC wet daylight baseline matched. The hard beam local pixel step fell from 21.21 to .09 left and 23.29 to .86 right; the opt-in/normal rain output matched at the same heavy rain pose. Distant card atlas yaw sample shows max step reduction, not a physical PC performance result. Actual V88 Chromium software Fafe WRC and Dunes Elite Duel entered and drove, no page/GL failures or failed asset requests.

Vehicle merged focused test passed eight grounded and one airborne terminal crossing/replay, four eligible Finnish crest approaches with ≥1.5m clearance. Eight complete prior stages 15.94km no contacts/recoveries, all 587 replay keys and 192 pose checks. V85 clock fixed step and new PB namespace maintained fixture explicitly assert old keys preserved, verified current clean/class/overall records and severe frame loss exclusion. Full damage tests retained.

Audio actual browser matrices 48/44.1k Worklet, 48k forced native fallback, six cars, sampled no PCM clipping, correct mute/restore; realtime native merged BMW 6→7→6 triggers two shift envelopes. Merged 24/24 view cases, actual physical material impacts with preserved replay serial/strength/kind, queue concurrency/cancellation and cache budget tests. No actual physical device acoustics or hardware FPS claim.

## Reproduction

Guarded slice sources [vehicle](../../tools/audit-v88/vehicle), [audio](../../tools/audit-v88/audio), [visual](../../tools/audit-v88/visual). Current entry is content-addressed. See attached evidence JSON/logs. Detailed follow-on audit roadmap remains in [V87 backlog](../races-v87/audit-roadmap.csv), not every item closed by this release. PC frame benchmark, map UX/art, further wheel physics, voices/ambient/NPC audio, longer and more varied courses await next tested slices.
