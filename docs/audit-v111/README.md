# V111 rendering pass — budgeted validation

Release JS: rally-9d52aaadbf569206.js, SHA-256 9d52aaadbf5692065e720eefafb821d9b335cd072b189d6e2cf6ec66a2a6ae77.

* Refined existing cached shadow penumbrae, retaining contact and the existing passes; sharp near-scene captured reflection probes regain bounded parallax correction.
* Twin-lamp road footprints give broader and patterned shoulder illumination under the existing night lighting budget.
* Calibrated AgX-derived 32³ lookup retains natural sky chroma, shadow legibility and highlight roll-off; +112 KiB decoded lookup, same sampler and lookup count.
* Shared depth-aware motion shutter using the existing depth allocation, zero stationary and on cuts, avoids gratuitous radial blur. Height-aware haze and bounded light scattering affect both modes without a new draw pass.
* Offline 2 m WRC neutral local sky visibility field, all eight stages, 271,440 bytes packed. Open World field was tested in two native fixtures, then rejected as visually negligible versus its cost. No forced whole-world data overhead.

Exact release verified from the production entry: all 8 WRC stages and 7 Open World garage vehicles passed; speed and draw counts identical to V110 in deterministic checks, every active texture slot index ≤31 (32 total). All 128 distinct actual shader pairs compiled and linked in native Mesa GLES3, no errors. Native matched 1600×900 day, wet and night renders passed, as did actual wet WRC 1920×1080. Independent fog and five-car nighttime traffic captures passed; earlier combined traffic candidate differs from final only by removal of the rejected World field.

See entry-regression.json, baseline-entry-regression.json, native-link-all.json, final-native-metrics.json and DECISIONS.md for exact measurements, accepted adaptations and rejected alternatives. The static manifest records all delivery paths and hashes. No existing static asset or car geometry was removed or modified by this release.

The instrumented entry and native software-rendered command replays validate shader compatibility, frame construction and visual differences, not physical integrated-GPU FPS. 60 FPS remains a target, not a measured hardware result. This retains the present direct-light/probe architecture; it does not claim full multi-bounce ray tracing, literal second-cascade shadows or screen-space reflections. Actual PC performance and controller experience need hardware verification.

## Matched gameplay frames

![Open World daylight before-after](Rally-World-V111-Day-Before-After.jpg)

![WRC rain before-after](Rally-World-V111-Rain-Before-After.jpg)

![Open World night before-after](Rally-World-V111-Night-Before-After.jpg)
