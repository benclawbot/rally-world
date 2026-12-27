# V94: natural co-driver voice

Exact runtime `cd70af236c393b43c889055439fb2c917b0cd6f9dca26f65966d2345598bffa6`. Voicebox-generated atlas `pace-voice-538d408466876a15.ogg`, SHA-256 `538d408466876a151c6907ba547f4cb7df54e0ea5515f86e140c228518d744c8`, 357,357 bytes.

The user listened to the before/after comparison and selected the new Lewis voice. Original content and cue schedule maintained: 60 phrase IDs/captions and all 138 note positions, events, priorities and route geometries. Spoken wording is semantically equivalent, with fuller short cues where needed for clear pronunciation. The priority-3 hazard reserve increases from 0.8s to 1.15s to accommodate neural voice cadence; all 138 calls at realistic speeds remain, with zero missed critical calls in 56 speed/stage sweeps. The runtime references only the new voice; previous V93 atlas remains solely for immutable-client compatibility. No downloaded reference speaker and no external/cloud speech request at runtime.

See [source provenance and generation](../../tools/pace-notes/VOICEBOX-GENERATION.md), [exact model/backend metadata](../../tools/pace-notes/VOICEBOX-PROVENANCE.json), and [comparison audio](Before-After-CoDriver.mp3). Local speech recognition is one technical quality check, not a guarantee of listening experience; selected sample was approved by user. Actual physical PC FPS remains unmeasured. Verification logs are included as generated.

Uniform −2 dB pre-encode headroom eliminates brief raw Opus decoder overshoot while preserving every clip offset/count/duration and relative loudness.
