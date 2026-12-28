# Independent browser acceptance: silent discontinuities in Rally World V99

**Scope.** The original camera perspective bug and missing native seventh-gear cue shipped fixed in V88 and still pass in V98. This test justifies V99 by a different, reproducible defect: the audio-rendering thread compared gear/pedal/impact telemetry across deliberately inaudible replay scrubs, mute and interpolated resets. No new engine recording, physical handling or graphics changes are claimed.

| Private disposable Chromium 158.0.8127.0 QA | V98 | V99 |
|---|---|---|
| Active listener: 4 live × (live or 5 replay), native+Worklet at 44.1/48 kHz | 96/96 | 96/96 |
| BMW 6→7, hold/repeat 7, 7→6 | 2 shifts, 1 downshift blip | same |
| Actual Worklet on high-load 6→2 silent seek | false shift, turbo release and blip at both sample rates | zero |
| Held mute with changed gear/contact serial | false shift, lift, blip and impact on Worklet | zero |
| Actual finished Fafe tape, paused timeline 2→5→2 | +2 synthetic shifts, +1 downshift blip across those two scrubs | zero; no extra cue when resumed in 5th |
| Next valid shift, repeated telemetry | normal shift once | normal shift once |

**Further gates.** At 48 kHz both backends selected all six real car banks. Recorded-bank track counts were 15/14/15/14 for the four rally cars; BMW and Ferrari correctly use their separate scene cores. Selecting five replay views preserved the same filter node and changed its actual cutoff, 4.1 vs 15.5 kHz. A synthetic legitimate landing+impact in each bank generated one land and one crash after the silent scrub; repeat telemetry generated none. Independent Fafe full-game test used a short seeded end-of-run scenario (not a full-stage race), real UI buttons and slider. The game camera/scene state remained correct at each playing replay cut. Pressing mute suspended Web Audio. GPU context loss, rebuild and restore kept a paused replay at exactly the previous playhead and AudioContext suspended; subsequent Play produced running output, and exit suspended again. When the first usable frame's fence was held, input followed by Cancel started zero AudioContexts. Retry drove from the proper Fafe start with the prior co-driver setting and PB sentinel untouched.

**Method and limits.** Local in-memory HTTPS-equivalent secure loopback dispatch of release files, no remote fetch, no menu music requests. The Chromium worklet module loader bypasses Playwright's regular HTTP interception, so that test loads an exact-byte Blob copy of the hashed processor plus a separate read-only observer module. The observer wraps processor registration to report actual `RallySynth` counters after normal message handling. Main game entry unmodified. Master-compressor tap measured non-silent output after resuming; real AudioParam targets and 7 kHz filter response checked. These are native digital output, software graphics and deterministic game-input tests, not physical speakers/headphones, actual playback volume, subjective listening or hardware FPS. Existing transient tails decay naturally, not forcibly hard-cut.

**Source identity.** V98 exact game entry `cfb335d48d91ed8f10e7168be262e7308c0861a33f843bba9a5eebd6403085ab`; V99 `19538af1b1d5d1c04add3b25489d4938d1758f6ad17bffed128270cd52087c06`; Worklet `35c5b66d841ab8fc60366628af63692d9424f20d1041d4ecb54b31f74c7d9058`. The only edit within the gameplay entry is its worklet content-address literal. The 422 existing matched static published files are byte-identical; the entry shell changes to select the new runtime and two new hashed files are added. The 410 reused assets, world worker, source-defined physics, artwork, vehicle models and gear ratios did not change.

Evidence JSON can be checked independently with `python verify.py` in this directory. No credentials, customer input or user storage from the released site were used; this suite runs in empty browser contexts.
