# V136 visual overhaul and rain regression tests

## Changes
- Full WRC: 80 satellite land-cover masks, 7,662,036 classified samples with complete source coverage; geographic forest and other surface distribution, region-specific coloration, bounded mineral relief and natural grouping. Data are from ESA WorldCover 2021 (CC BY 4.0); see [provenance and checks](worldcover/README.md). The routes are historical reconstructions, not exact survey or period imagery.
- Open World: deterministic ecology lattice, 144,935 samples, additional distant ridge detail within a bounded mesh budget. No extra GPU sampler or draw pass. Existing roads, lakes, and physics are preserved.
- Cockpit: rain lives on the windshield; refraction, curved drop edges, and highlights use the existing dynamic bead atlas. The directional flow and physical wiper contacts are preserved. No airborne rain in cockpit cameras, including at speed. Exterior: circular moving droplet particles, not shutter-extruded streak strips. Dry weather remains clear, snowfall/dust separate.
- Wildlife: correct texture transfer under HDR/SDR and opaque close range. Natural colour atlas retained. Animals no longer fade away when approached.
- HUD: competition/tyre/thermal strip hidden in all driving views; service information remains in applicable menus.

## Independently verified
- All 80 course hashes and sampled physical heights unchanged ([report](physics-checks-80.json)); nine representative final full geometry builds passed, including exact 1,425 colliders and 2,496,500 road/shoulder vertices ([report](geometry-checks-final.json)). Earlier candidate all 80 full mesh builds passed, 13,211 colliders and 23,550,404 road/shoulder vertices bit-identical ([report](geometry-checks-prior-80.json)).
- Land-cover samples independently spot-checked against 2,560 original source cells, with full coverage.
- Open World far mesh: 144,935 vertices; 243,976 triangles vs 280,000 uniform grid; 69,610 edge tests, 140,000 orientation tests, original decoded heights unchanged, bounded 6 m coarse error.
- Rain shader fixtures: 120 precipitation checks, 8 native shader programs, unchanged dry reference. Enhanced drop optics were selected after actual HD in-engine rendering. Actual wet Wales drive test recorded rain 0.68, over 2,700 glass drops and zero airborne rain in cockpit; exterior droplets active; 25 linked native programs without GL errors. [Cockpit image](wales-cockpit-rain.png) · [Exterior image](wales-exterior-rain.png) · [Cockpit telemetry](wales-cockpit-state.json) · [Exterior telemetry](wales-exterior-state.json).
- Wildlife: 8,800 distance and billboard checks, native SDR/HDR shaders compiled.
- Actual physical integrated-GPU FPS for the final candidate is not measured because the Windows computer was offline. Native GLES software renderer timings are not equivalent to PC FPS. The changes preserve adaptive quality and prioritize a bounded rendering budget; more trees can increase draw work. Additional performance tuning may be required.

[Reference study](visual-references.md). No copyrighted reference photographs or footage incorporated.

## Measured matched render fixture
Monte Carlo SS14, actual 640×360 native software GLES draw stream, six frames after warm-up: V135 33 draws, 158,453 triangles median; V136 32 draws, 158,022 triangles median. Median software frame time 215.4 ms vs 251.3 ms under concurrent audit load, which is not a controlled device FPS comparison. Both linked 25 programs with zero GL errors. [Before](monte-before.png) · [After](monte-after.png) · [Before metrics](monte-before-native.json) · [After metrics](monte-after-native.json).

All nine regional render gates passed on the exact release bundle, with actual native raster frames: [regional screenshots](regional-contact.jpg). Each linked 25 programs without GL errors. Rain GPU fixtures were rerun on the final stronger optics: eight programs compiled; the high-speed droplet remained 2×2 pixels, dry windshield pixel-identical, 70,987 wet RGB-channel triplets changed in synthetic bead fixture.
