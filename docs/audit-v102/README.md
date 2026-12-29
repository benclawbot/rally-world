# V102 · Rainline-inspired road finish and frame pacing

Based on V101. This consolidates the verified V101 garage fix with four narrow
Rainline-inspired changes:

- Retained puddles in Open World asphalt independent of the existing wetness
  film; short-lived wheel-contact wakes in wet asphalt plus Fir Pass and Sweet
  Lamb. No change to tyre physics, authored WRC weather or geometry.
- Coverage-conserving projected road-wear masks, plus compact Open World surface
  repair detail; unchanged texture-fetch count and unpaved stage shaders outside
  the independent wet-surface feature.
- Desktop Auto resolution changes are evaluated against frame pacing and undone
  if a reduction has no gain; retry delay increases if drops do not help.
  Manual/mobile/benchmark behavior otherwise unchanged.
- Existing shader prewarm, visible tile ordering and worker streaming are kept.
  Redundant settled forward-decoration scans are eliminated after the entire
  forward ring is resident, with explicit invalidation on plan/eviction.

The upstream [Rainline repository](https://github.com/marginsystems/rainline)
provides the ideas. No Rainline cars, art, audio, game code framework or geometry
replaced the Rally World originals; water feature includes upstream MIT
attribution in `tools/audit-v102/water/RAINLINE-LICENSE.txt`.

## Verification
The complete candidate has been generated from the exact V101 immutable runtime
and contains no change to track geometry, vehicle assets, audio or input.
- Four tarmac numeric/invariant tests; all eight final WRC shader variants linked
  in Mesa GLES3. Compact and full Open World material shaders linked separately.
- 31 water/wake state checks; controlled native shader comparison shows dry,
  distant and overpass samples unchanged. See water notes and fixture.
- 60 governor cases; 23,040 legacy profile frame comparisons and 105 prior
  graphics-policy checks by the independent worker.
- 1,747 scenery scheduler checkpoints; 22,800 fewer cache checks and 9,600
  fewer distance calculations over 300 synthetic settled scheduler frames.
- Native Chromium/SwiftShader WebGL game smoke with existing QA hooks: WRC and Open World;
  no actual physical-PC FPS claim. Timing is heavily affected by concurrent
  software load and is not a hardware A/B benchmark.

The publication projection is pinned to the entire V101 reviewed static
inventory; only the V102 shell and fresh immutable runtime are added. V100 and
V101 immutable runtimes both remain in the hosted build. See the static receipt.
Full source history remains in Git.

Actual final runtime smoke SHA-256:
`183dbc94bdb47efe7a75dc24e4058cd61b34179dfa8cc55bf4282bfb4b459475`.
Both [Open World](final-world.json) and [Sweet Lamb](final-wrc.json) reached
the drive, accelerated and showed zero missing asset responses, uncaught page
errors, console errors or WebGL errors. [Open World screenshot](final-world-drive.jpg)
and [Sweet Lamb screenshot](final-wrc-drive.jpg) are actual game captures,
not matched-pose benchmark pairs. Full desktop GPU FPS and Ultra hardware
acceptance remain pending.
