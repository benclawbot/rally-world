# V122 — physically synchronized windshield effects

V121 correctly stopped dry-weather sweeps but still retained legacy analytic animated brightness on a wet pane. V122 removes that independent wet-sweep sector, procedural scratches and artificial fringe from the glass composite. Genuine water beads, runoff, refractive lenses and water physically displaced by the actual blade remain. The blade is composited from the original 3D rubber and linkage after the droplet lenses; no competing visual sweep or phase clock remains.

The actual motor's swept angular bounds include turnarounds between integration steps. Bounded fluid substeps consume their exact elapsed time; high-refresh rendering filters contacted beads on the residual interval without advancing or duplicating the fluid solver. The next physics tick removes those beads from the original particle pool. Side-window water, parked dry glass, snow-only motion, and return-to-park retain their existing behavior.

`test-wiper.cjs` validates 1,380 motor intervals with 707,940 exact pose samples, including both directions, reversals and render-only contact above 60 Hz; 2,222 dry/transition and 181 rain state checks. `test-wiper-contact.cjs` confirms all 5,243 expected beads are swept, no expected contact missed; all 100 side-window beads retained. No added sampler, render pass or per-step particle arrays.

The crack update is deliberately scoped to affected edge glass, preserving canonical cabin meshes, windscreen geometry, actual damage state, interior lighting and center visibility. Detailed fracture segments branch from shared junctions; narrow tapered dark edges, local bright facets and refracted samples respond to the underlying scene rather than white painted strokes. No new texture unit or pass.

Native comparisons use the production game's GLES draw stream on Mesa software rendering. These are not measurements on the user's physical integrated-GPU PC.

## Crack comparison
[Daylight before/after, partial severity, and night-headlit comparison](crack-native-comparison.jpg). 160 connected tapered segments in 32 spatially bounded groups. Native daytime scenes compiled/linked 23 programs and executed 4,281 commands without GL errors. Undamaged V121 and crack-only V122 pixels were byte-identical; at full damage 7,811 of 921,600 pixels changed (0.85%). The central road changed by only 17 pixels in the inspected strip. Actual nighttime Turini snow fixture linked 23 programs and executed 3,822 commands without GL errors. New glints are attenuated by incident and transmitted scene light, preserving the largely dark windshield at night.

## Wiper comparison
[Outbound and return native captures](wiper-native-comparison.jpg). The production stage (23 programs/5,447 commands) and combined Open World release (25 programs/13,677 commands) both linked and executed without graphics errors. Native matched World before/after frames held the camera fixed and preserved physical blade phase (outbound and return). Removing the analytic overlay changed 58.36% of sampled central glass pixels by more than 3 channel levels at 0.65s and 51.50% at 1.61s; the previous brightness variation is no longer calculated. Rain water contact remains in the original particle system. The stage comparison crop is taken from the combined V122 build.
