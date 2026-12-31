# Rally World V111 — integrated graphics visual quality gate

Baseline: public game V110, production source SHA 991b944d8309ccfbc574d8953eb8c99f97dbe3b9 / GitHub 6ef155ec800dc22151c8fa7b6a9575c19dab5395.
Target: desktop integrated GPU, stable 30 FPS minimum (33.3 ms/frame), aim 60 FPS (16.7 ms/frame), preserve 1080p output and adaptive internal resolution. Software rendering is shader/geometry proof, not a physical FPS result.

Prefer:
- Pay authoring cost once. Bake neutral visibility and indirect transfer; runtime sun, clouds, time, headlights and weather remain dynamic.
- Reuse existing 32-unit WebGL2 resource budget, existing post and depth passes. No new texture slot unless an equivalent slot is proven reusable. Avoid extra scene-wide draws and shader sampling when equivalent source data exists.
- Cached far lighting/shadows and bounded localized optical effects. Cheap, coherent sun/sky light and physically plausible surfaces before optional FX.
- Keep sharp car and UI; use motion only with actual speed, occlusion and camera motion; do not sharpen grain or blur the whole picture.
- No hardware RT or runtime full path tracing. Avoid expensive SSR/SSAO if existing probes/contact shadows suffice. Retain render paths and fallback for low tiers.

Acceptance:
1. Cumulative native GLES validity at 32 units: WRC 8 stages and Open World, all seven garage cars and existing swaps; zero invalid texture units/GL errors. Runtime starts and drives, no changes to handling/maps/routes.
2. Matched screenshots from the exact same camera, weather, car and resolution. Inspect full-size and zoomed. Include day, wet and night scenes where relevant, compare motion at actual speed.
3. Measure before/after draw counts, triangles across all passes, upload bytes, framebuffer allocations/pass count, maximum texture unit, shader complexity and software GPU timing if meaningful. A faster drawn frame on Mesa is not a PC benchmark. No arbitrary claims of 60 FPS.
4. A candidate that changes few pixels imperceptibly (like the fern-only Cycles bake) is not a quality win. Revert ineffective or costly effects; record reasons.
5. Keep prior Site and repo intact until integrated regression success; package under 256 MiB, no deletion of source assets or recent active bundles. Report any physical test outstanding.
