# Rally World original co-driver feature — staged V92 slice (not published)

## What the player gets

A co-driver announces short in-game pace notes on all eight WRC stages. `1` means a tight bend and `6` a fast bend; hairpin, crest, jump, ice, snow/tarmac/gravel and the water-splash transitions are called where the actual game geometry and authored metadata support them. The 138 notes use 60 unique complete spoken phrases. Dense nearby events combine in chronological order, long clear stretches have distance calls, and upcoming serious hazards take precedence over a routine fast bend rather than allowing overlapping speech. Cue timing increases with actual forward speed. These are original notes for the game's own fictional versions of the stages, not official rally roadbooks or real-world instructions.

Pause → **Co-driver: On/Off**, **Voice: 0/25/50/75/100%**, default enabled and 75%; voice 0% keeps matching captions. Master mute also stops voice while retaining enabled captions. A single voice source ducks the existing driving bus smoothly and restores its previous level, while menu music remains untouched. Captions are not displayed in preview or Open World. Pause/seek/finish/recovery/restart do not fire skipped old events; normal replay uses the recorded run timing and calls the same notes. The explicit WRC offline bundle includes the one content-addressed voice atlas (Open World doesn't).

## Original sound and size

Offline CMU Flite RMS synthetic speech, complete utterances from the project's original generated text. No external speech requests, no third-party real driver recording, no new music, no voice cloning or credits. Local intercom EQ, controlled dynamics and compact mono 32kb/s Opus. The browser decodes ordinary precomputed game audio; it does not depend on SpeechSynthesis voice availability. If decoding/output is unavailable captions still work. Voice quality is intentionally an original, clear synthetic first pass, not an assertion of a professionally performed AAA co-driver. Physical speakers/headphones and human intelligibility/cadence still need owner acceptance.

Final voice: `content/pace-voice-22fe6f976df77651.ogg` (329,137 bytes; SHA256 `22fe6f976df77651d0c8d42dc4bf6e877c093c978ae020be41666711a7cbcbd9`). Ogg bitexact muxing verified reproducible on local toolchain. WAV work masters are not released. Estimated compressed increment across runtime, HTML, SW, docs, tools/tests and voice ~362,308 bytes (~0.346 MiB); release owner's actual ZIP cap check remains authoritative. See `CONTENT-SOURCES.md` for source/attribution.

## Guarded integration and exact bases

- V90 source `d217b26197f7e9759c01435af184c3caddd646a1eb93d43668b2cb820f2a291e` rebases to `539e0633c20165a7b0d737bd7f4ef1f625dad13871f774c2730d1dc240fd0059` in `rebase-v90`.
- Frozen V91 terrain source `5d1b37bb606d8e558a464be44f6b44b75c50712cfbe3fffce7c65df110acb08b` rebases to `095fbe559619381aa0c0c507fb0966670fa6c32c1ac6a06d0aac62f2f62b2e87` in `rebase-v91-frozen` with V90 HTML/SW and unchanged WRC stage assets. Separate final V91 traffic/rival changes are **not included** in the frozen-source rebase. Runtime audio module hash matches V90 exactly (`bf9b4a94bfc722a88120f1dd8ebecb42fe8d51793767a110814e08fd0d9b88ad`).

Apply to a disposable candidate checkout, not a released tree:

```
python /path/to/this/slice/patch.py /path/to/release-candidate
node --check /path/to/release-candidate/dist/rally.js
node --check /path/to/release-candidate/dist/sw.js
```

All original source anchors must match exactly or the patch aborts before source writes. The integration does not rehash the HTML entry, copy historical files, publish a Site, or modify GitHub. Release owner runs existing rehash/seal, ZIP limit, WRC/OW smoke and controlled publication. Code, documented phrase provenance, compact Opus asset, generator and runnable regressions are copied into candidate `tools/pace-notes/`, `docs/pace-notes-v1.json`, and `dist/assets/pace-notes-v1/`. Exact WRC pack hashes are checked by the tests, so later road geometry changes force notes to be regenerated/reviewed rather than silently using obsolete calls.

## Test commands on integration candidate

Run from the root of the candidate repository (used by source tests):

```
node tools/pace-notes/test-notes.cjs
node tools/pace-notes/drive-notes.cjs
node tools/pace-notes/test-offline-voice.cjs
CHROMIUM=/path/to/chromium PACE_REPORT=/tmp/pace-native.json node tools/pace-notes/native-voice.cjs
```

Native test requires installed Playwright and a recent headless Chromium; it creates no GL context and sends no music. `PACE_REPORT` redirects evidence out of the repo. For full regenerated content (separate output dir, do not put working masters into distribution):

```
python tools/pace-notes/build_notes.py /path/to/release-candidate /tmp/pace-new
```

Requires Python + NumPy and FFmpeg built with libflite/RMS and libopus. Generator emits exact stage provenance, mono speech sprite offsets/metrics, content hash, and working scratch WAVs outside the published project; check new asset metadata and reapply the guarded integration with the new generated content if a future route changes.

Optional exact native-boot DOM/GL adapter setting regression from recovery source (fixture included in existing project):

```
PACE_REPO=/path/to/sealed-candidate RALLY_STAGE_FIXTURE=/path/to/release-candidate/tools/test_stage_entry.cjs node /path/to/slice/test-stage-ui.cjs
```

## QA evidence

1. `rebase-v90-notes.log`: 56 deterministic speed/route sweeps, 8 stages × speeds 29–234km/h, actual pack SHA and signed direction recomputation, correct crests from vertical curvature, valid caption lifecycle. All 138 notes at 29–90km/h, all 19 priority cautions at all tested speeds; at extreme 126–234km/h only ordinary 5/6 bends or initial surface announcements are occasionally skipped to preserve clear upcoming cautions. At 90km/h worst priority phrase ended 1.954s ahead of its event. No routine phrase overlap or stale note entrance. Test is a controlled station/speed simulation, not an unsafe driving recommendation.
2. `rebase-v90-drive.log`: actual production player physics completed all 8 WRC stages under deterministic test driver, 15,940m, zero contacts, 138 live calls and same 138 replay calls. Maximum live/replay call-station difference 0.000m. Finish/seek/restart/pause and existing recorded state unaffected. These are test driver runs, not human time trial records.
3. `rebase-v90-native.log` / JSON: real Chromium 141 with actual game audio code and original Ogg. 44.1k Worklet and 48k forced native fallback decoded all 60 phrases; RMS .10985–.13477 across clips. Actual Fafe caution jump spoken during full throttle at voice 100%; driving bus `.54→.3132`, voice measured RMS ~.218/.217, post-master peaks .756/.801, zero full-scale clipped measurements or observed silent runs. Pause, seek, mute, disable, captions-only, subsequent OW state correctly gate voice; seek backwards plays only future jump. Digital output, not physical hardware playback, full true-peak or subjective listening evidence.
4. `rebase-v90-ui.log`: actual full stage boot using project's bounded DOM/GL adapters; paused defaults, 75→100→0 voice cycle, enabled off/on and disabled-volume state, persisted prefs, resume, no errors. No claim of actual browser screenshot for these controls; parent should include the new UI in its integrated visual smoke.
5. `rebase-v90-offline.log`, `rebase-v91-offline.log`: real manifest code and SW descriptor/allowlist using deterministic adapters. Exactly one WRC voice URL, none in OW, authorized path only (no arbitrary audio/external path). Native storage quota and all older unrelated audio assets are not certified.
6. `rebase-v91-notes.log`: all 56 geometry/schedule checks on frozen V91 terrain-derived source. `node --check` passes for both rebases. Native audio module identical to V90 test; do not claim the separately merged V91 traffic/rival build has been certified yet.

No existing game music was acquired, copied or reconstructed. No game release or repository was published from this slice. No hairpin/crest call claims exact historic WRC topology; all geometry references were generated for the game's own available course.
