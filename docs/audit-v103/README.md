# V103 — simplified mobile controls

- Left: two independent analogue axes. Up is throttle, down is service brake and automatic reverse at rest; horizontal is steering. A small dead zone and quadratic blend provide precision; either axis reaches full input independently.
- Right: hold the rear handbrake, while the left pointer remains active. Release/cancel/capture loss removes only the associated input.
- Touch uses automatic gears without overwriting the saved desktop/gamepad manual preference. The joystick is hidden during menu, pause, replay, boot and physical gamepad use. Existing renderer, physics, road/audio assets and physical input mapping are unchanged.
- The controls are the only two mobile driving controls; existing recovery, camera, map and pause actions remain available in their usual contexts. CSS accommodates safe areas and short landscape viewports.
- Production-entry QA uses the actual runtime with instrumented DOM and GL. Direct-stage, multi-pointer, controller handoff, pause/recovery, V96 boot and V102 weather/pacing regressions were tested. Cloud browser native WebGL2 was unavailable, so mobile device visuals and physical touch ergonomics still require owner testing.
- The V103 package preserves every V102 published immutable asset and adds the new hashed runtime. Rebuild with `python3 tools/audit-v103/build.py` and stage with `python3 tools/audit-v103/pack.py build` (fresh build directory).
