# V109 — Toyota Supra DEKZTRAX #34

This Open World-only vehicle is the original [Toyota Supra "DEKZTRAX" [34]](https://sketchfab.com/3d-models/toyota-supra-dekztrax-34-d86f2a93aaac4a79ac06c7f790255de6) by [TRINIKZ](https://sketchfab.com/trinikz), licensed [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Redistribution and use of the model must be noncommercial and attributed to its creator.

The actual artist-authored gray widebody, decals, wing, smoked glass, staggered wheels, and custom rear signature lights are preserved. The supplied gameplay GLB was optimized from the 1.5M-triangle model to 298,720 triangles. The native format uses the same evaluated geometry, with a rigid axis/origin transform, at most 0.087 mm coordinate quantization, quantized normals and subpixel UV quantization, and exact source image charts with wrapping. The 4096-pixel atlas preserves the supplied seven texture images, and the 1024-pixel tier retains the same UV layout. Four source wheel centres and staggered radii drive their corresponding rigid knuckles.

The source car has a 250 km/h baseline road-car estimate, six forward gears, RWD, existing engine synthesizer and shared rally cockpit; real-world tuned-car specifications, direct recordings and damage deformation are not supplied. Full physics/impact modes remain available; model-specific visual wreck deformation is not fabricated. The model is not offered in WRC stages and does not change existing traffic/players. Its garage and map cards are selectable; resident car swapping retains world, route and weather. Preview and actual gameplay asset hashes are tied to the installed model, including Low tier.

## Evidence

- [Actual native Open World GLES capture](supra-open-world-native.png): production render draw stream at 640 × 360 through Mesa llvmpipe. 21 programs linked and all 8,596 recorded draw/state calls ran without GL errors. Renderer timing here is not physical-PC FPS.
- [Source conversion ledger](supra-model.json): vertex, triangle, per-source-node material role, wheel assignments, dimensions, authored texture/chart identity, and asset SHA-256.
- [Test result](supra-test.json): 7 available world cars, 4 WRC cars, exact asset SHA and dimensions, successful hot swap both ways and positive speed on real UI/physics under instrumented WebGL.
- [Static packaging manifest](static-manifest.json): preserves all 303 V108 hosted paths unchanged except index; new release adds only 8 paths. Archive under 256 MiB cap.
- Thumbnail is an actual Blender render of the artist's original model prepared for this release (separate from the native gameplay screenshot).

Eight WRC stages booted and drove successfully in the focused production-entry regression, including fallback to Subaru when the previously stored Open World selection was Supra. [Regression results](wrc-regression.json). Chromium binary was unavailable, so no physical browser or hardware FPS measurement is claimed.
