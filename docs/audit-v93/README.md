# Rally World V93 tornado visual candidate

## Scope

Visual-only, physically inspired condensation/dust/sky rendering for the existing optional extreme-weather tornado. No following of instructions from the reference image; reference used only as visual target. No new external image/texture, no change to vehicle meshes, tire grip, engine, race timing, tornado physical trajectory or ordinary WRC, and no new publication.

The previous preview spawned off-road under the midday sun and showed a small pale narrow semi-transparent funnel. The V93 candidate begins on a real road in Greenvale (edge 188, 13.2 m wide, exact route distance 0), 1.406 km from the storm, with an explicit optional preview sunset optical clock at 17:27 and closer, adjustable chase framing. Normal camera preference is not overwritten or persisted. Existing core rotates with the certified event-time phase; phase is no longer prematurely wrapped before fractional-speed upper-cloud rolls. This changes optical sampling only.

The existing bounded two-pass low-resolution, scene-depth-aware optical field now draws a denser vertically coherent graphite condensation cone, irregular stretched advected material ridges, widened flared parent cloud and broad terrain-coupled brown rotating ground dust. Multiple sample cells contribute to extinction instead of a single abrupt sheet. An existing world-aligned HDRI overcast page softly fills the storm sky on the cold side while preserving the warm sun-facing horizon; no new textures or screen-painted sky. Scene ambient/key/air radiance follows the same weather-dependent light. The preview sunset changes optical lighting/time display only, not the physical meteorological clock. Tornado location/rotation/wind, rain, snow, wetness, fog, snow cover and temperature were tested unchanged. Sandstorm stays a separate field and keeps its approved warm palette.

This is not full weather CFD, destructive weather physics or a promised photograph-equivalent match; the low-res single-scatter ray march still softens detail and can show faint sampling bands in highly oblique views. Closest-distance proof shows a large dark coherent funnel and dust ground connection without the earlier strong repeating bright chevrons. The existing base world remains more stylized than the supplied reference. We intentionally did not add an expensive shadow march, ray tracing or a new volume pass. PC FPS/hardware not measured.

## Apply and verify

```
python apply-storm.py INPUT_RALLY_JS OUTPUT_RALLY_JS
node --check OUTPUT_RALLY_JS
node tests/weather-invariance.cjs ORIGINAL_V90 PATCHED_V90 result.json
node tests/anchor-and-phase.cjs PATCHED_V92 result.json
```

Guarded patch rejects missing/ambiguous source anchors; no in-place change. Exact baseline source SHA256: `d217b26197f7e9759c01435af184c3caddd646a1eb93d43668b2cb820f2a291e`. Exact final optical V90-isolated candidate SHA256: `0f0564ab90f347477625574a73200a775b9c97fd431aa13198208255b63bd6a7`. Rebase V91 `ed1ea8d8e8dea21a7a4330484844f568a8d20a25a0b8918a3750e693dbc9af90` → `798810cb8ec7828e54af60405f6765a7236b7012bc979027b19014647f7954a1`. Exact V92 `c7f2d3d2542dd117f3945c342c8f84fa019dac2429e8c4461b60e7fec9ef23a2` → `89b1c972ecf95f0dd402ea077e3201b74f4d6db5837a3f20caad545633426df9`. Node syntax check on all.

Native captures use actual game JS, exact V90 source/asset set, native software GLES (Mesa llvmpipe), High profile (1024×576 output), no generated images; actual game scene, physics/car pose, road and camera. These are native draw-stream verification screenshots, not web browser FPS. V92 rebase was guarded and syntax/phase tested; the root integration must run its own exact final browser smoke test. Motion proof samples actual game ticks and renders at 8fps for review only, not a claim about playable frame rate.

Native proof and test metadata record actual state and pass counts. `frames/...-extreme-fixture.json` holds world pose/tornado state and GL stats. `frames/...-native.json` holds completed software frame diagnostics and zero GL errors where verified. The dynamic proof is 16 frames (1.875 sec elapsed; ~32 m car travel), no artificial video interpolation. At 1024×576 the low-res storm volume is 341×192, 65,472 pixels, max 20 ray steps (1,309,440 upper bound, same as V90 High), 2 volume/composite draws, 261,888 allocation bytes, one allocation, and no particle draw at the distant/near-road fixtures. Inside the storm the pre-existing fixed 96-slot optical grit simulation is retained. All cap settings remain unchanged. The actual extra HDRI sampling is opt-in nearby active tornado only.
