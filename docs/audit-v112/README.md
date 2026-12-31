# V112 — Rally roadbook pictograms and replay directors

Entry: rally-d11d2b171178bbf5.js, SHA-256 d11d2b171178bbf590f2540488183c54bf4812557a26fa6b3c5effea120da651.

## Replay
The original Cinematic, Chase, Cockpit, Behind driver and Roof camera choices remain. TV Broadcast uses static trackside pans and approach/departure long-lens coverage, with smooth camera tracking and cached safe fallback paths. Dynamic mixes motion-stabilized tracking, low passes, oblique aerial coverage, orbit, head-on and body-mounted shots. Door cam is also separately selectable, actually attached to the recorded rigid body (door/mirror and wheel deliberately visible in the foreground). The existing mirror is not a new live rear-view render.
Shot holds use recorded speed, road curvature and airborne events, avoiding cuts mid-jump where possible. All plans are deterministic by tape, shot mode and time; no director work runs in the live timed drive. Tape sampling, vehicle motion, physics, audio, race result and prior controls are retained. Existing scene visibility and camera-clearance guards remain; natural peripheral branches can frame a shot, not the car itself.

## Roadbook
Original semantic pace note data, voice audio, timing and cursor are unchanged. The HUD now draws original SVG directional pictograms for turn grades, hairpins, square turns, road hazards, surfaces, linked calls and distance without the website-style text toast. Accessible status label and hide/replay behavior retained. See reference audit and dedicated classification test.

## Validation
- Exact merged replay directors: all eight loaded WRC courses with actual recorded Subaru driving, 156 samples per course and three aspect ratios each. TV: 3,744 full-body projections, zero clips, zero tripod drift, max 21.462° optical depression, minimum 0.96 m terrain clearance. Dynamic: 3,744 frames, 3,312 full-car projections and 432 intentional body-mounted views; zero clips on full-car projections and finite body views, zero tripod drift, max oblique 55°, min clearance 1.11 m.
- Production entry replay controls: all 8 views, pause/seek, restart and exit preserve finished run and time; active texture index ≤31 (32 slots).
- Two actual complete stage recordings, 3,730 m and 124 matched keyframes, plus true Fafe jump/landing, handbrake, recovery boundary, playback audio events, bounded recorder memory and immutable results.
- 16 native 1600×900 frames (Fafe Dynamic and Vargåsen TV) from actual replay trace through Mesa GLES3: 23 linked programs per fixture, 0 GL errors; inspected genuine side mount, frontal and rear telephoto composition. No external video, no new HUD/vehicle texture, no added render pass or shader.
- Independent DOM classification/appearance audit; native image + DOM HUD fixture is a composite test rather than claiming physical browser rendering.
- The broad historic audio-start harness expected a running AudioContext but observed suspended identically against both V111 and V112; focused replay selectors and existing replay-audio-specific test passed. The all-stage and garage production entry smoke is green: speeds, draw counts and texture-unit maxima are exactly equal to V111 for all 8 WRC stages and 7 Open World cars, 128 shader pairs. Not a claim of end-to-end physical hardware, controller or real-browser performance.

Sources/reference: REFERENCE-AUDIT.md. Asset manifest contains byte-matching all prior assets; two older inactive JS versions omitted only from deployed archive, not repository. Native software results are compatibility and visual validation, not integrated-GPU FPS measurements.

## Actual preview evidence

![Native replay camera samples](Rally-World-V112-Replay-Angles.jpg)

![Exact production pace-note HUD over native Monte Carlo frame](left-two-native-plus-browser-hud.jpg)

The HUD image combines the actual native game scene at the active Left 2 note with the actual browser-rendered production HUD, not a live WebGL browser capture.
