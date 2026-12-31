# V113 vehicle dynamics: calibrated contact loads and sprung body

Baseline V112 JS SHA d11d2b171178bbf590f2540488183c54bf4812557a26fa6b3c5effea120da651.
Standalone candidate SHA d0f9aa5d1709ddc81912f7bfe8867d9d115f85ba23bd78990fc1b1489bba2da3.
Apply anchor-based script to combined candidate: `python apply-dynamics.py <input JS> <output JS>`.

## Changes and engineering limits

- Existing V90 actual four wheel material footprints, weather-adjusted grip, longitudinal transfer, combined slipping axle force and actual hub-to-ground transformations retained.
- During a brake/handbrake/power-turn axle solve, previous filtered lateral acceleration now transfers normal load from inside to outside, with preserved sum of normal loads and mild load-sensitive tyre capacity. Contact material, load and actual track width determine finite per-contact longitudinal and lateral force shares and yaw moment; no direct yaw boosts or teleports. Straight homogeneous braking is exactly the V112 result. The light rolling handling path retains its prior calibrated steady-state curve, but now measures per-contact load transfer as well.
- Roll and pitch use analytically integrated critically damped sprung response to the same bounded force targets; pavement-dependent frequency and stable transient state, retained physical pitch/roll on tape. Existing ballistic crest/airborne/landing behavior and physical hub transforms are untouched.
- The outside/inside hubs advance different angular distances based on signed yaw rate and effective track radius. Individual differential travel is diminished for a locked axle, retains calibrated mean axle angular state; two scalar offsets preserve exact replay seek behavior and angular wrapping. This is a dual-axle solver with per-contact loads and traction allocation, not a full independent four wheel angular-speed/damper/tyre deformation simulation. No new terrain sample calls, new render pass, texture, mesh, or per-tick allocation except initial cached typed arrays.
- Wheelbase/CG and adhesion remain prior gameplay-calibrated estimates, not real homologation claims. The bounded 78% axle lateral load imbalance prevents unrealistic stable negative loads; four-wheel contact manifold is still governed by the existing road/crest system.

## Exact regression

See `dynamics.json`, `chassis.json`, `caps.json`, and `replay-events.log`. All use actual production JS, deterministic controls, not a human hardware feel judgement.

- All 7 cars times 3 surfaces: 21 matched 60-second sprints, peak km/h, 0–100 timing and selected gear exactly equal V112. All 21 straight braking distances unchanged. Subaru 231.096, Audi 225.982, Yaris 201.071, Hyundai 204.664, BMW 250, Ferrari 349.347, Supra 217.161 simulated flat tarmac peak speeds. Not measured factory specs.
- 21 mirrored slalom pairs (7 cars × 3 surfaces), 22.00–54.75% side-to-side total load imbalance from previous equal axle splits, minimum individual load 8.29% total vehicle weight. 80,640 per-contact combined force checks, plus independent 86,400 mixed grip cap checks; zero violations. Peak differential hub phase offset 2.28 radians; maximum individual slip difference .00372 under these conditions.
- All 7 full hydraulic lock and recovery tests; max residual sideslip .00842°, no left/right asymmetry in mirrored slalom. Existing six-car chassis suite passed steering setup sensitivity and balance ordering; moderate service-turn yaw 3–4% more restrained from load transfer (not a steering sensitivity change).
- 2,240 real-world material footprint checks: difference 2.22e-16 in grip, zero pavement difference; real mixed-grip brake pull direction remains correct both ways.
- 8 actual WRC stages: individual hub movement from -21.20 to +26.88 mm in the sampled driving fixture, maximum simultaneous difference 43.29 mm, no clamping outside existing -116/+140 mm. This measures the actual transformed hub positions, not a newly simulated unsupported spring.
- All 8 complete real-stage physical runs: 15,940 m, 587 preserved tape keyframes. Jump, actual wheel phase, recovery, handbrake, pause/restart, replay immutable state and audio event bridge passed. Additional differential phase seek test passed. Same 48 MiB tape ceiling, approx 30.009 min capacity (prior 31.147 min).
- Native 1280×720 Monte Lerno matched drive sequence: 23 linked programs per baseline/candidate, zero GL errors, highest texture index 31. Visible cornering/body attitude verified; no geometry/texture or shader change. Different physical trajectories alter dynamic visibility/particles slightly (2,844→2,848 submitted draw calls over 29 sampled frames; 6,430,131→6,432,267 triangle submissions), not an added pass.

Physical integrated-GPU FPS, steering feel and damping preference still require user's actual PC/controller. Source test results are reproducible; no promise of measured real vehicle dynamics fidelity or 60 FPS.

CPU-only paired bench (`perf.json`, no renderer): median paired solver increment +0.01179 ms (uniform) and +0.00921 ms (mixed), ~0.02–0.024 ms per 60Hz frame with two simulation ticks. Actual posed World ticks median paired deltas +0.00286 ms tarmac, +0.00221 ms snow and -0.00138 ms gravel. P95 paired deltas noisier (0.361/0.489/0.790 ms); cloud execution does not establish physical device profiling or stability. This is the accepted bounded CPU cost, not an FPS measurement.
