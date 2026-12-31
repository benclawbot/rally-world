# V116 rain and Open World erosion integration

V115's real merge of the snow branch, V114 stage erosion and finish, and all previous routes and vehicle handling are retained.

## Rain

The precipitation renderer now uses up to 1,152 reusable world-space representative raindrops, integrated under gravity and diameter-dependent quadratic drag, with wind and gusts, recycling outside faded boundaries. Test diameters 0.65–3.8 mm produce terminal velocities 2.68–8.60 m/s. Rain ribbons follow actual projected relative camera movement instead of a screen-locked dot pattern. Existing car-surface runoff draws on the physical velocity/adhesion solver with more persistent trails; cabin water responds to local wind and acceleration. Puddle normals use damped expanding impact rings. One existing precipitation draw; maximum 36,864 bytes upload per rainy frame; zero dry uploads or draws. Snow-only upload stays zero. Representative drops recycle at the local ground plane and are depth-occluded by scene geometry; independently timed rings approximate unresolved impacts. No full per-triangle or CFD collision claim.

- [Native Sweet Lamb exterior](rain-before-after.jpg)
- [Native Fir Pass cabin](rain-cabin-before-after.jpg)
- [Rain physics and buffer bounds](rain-combined-test.json), [body solver](body-test.json), [wiper weather](wiper-weather-test.json), [native draw counts](rain-native-results.json)

## Open World erosion
[Reproduction and source notes](OPEN-WORLD-EROSION.md). The old million-droplet visual drainage field was preserved; V116 adds actual geometry relief to the current world. Offline on the real 505×287 64m grid: 36 hydraulic, 40 wind, 32 thermal iterations. 101,002 changed cells, maximum ±7.5m, RMS 2.06m. Main and content-addressed worker share the same RLE payload and interpolated heights/facies. 265,149 road/shoulder/apron samples, 66,576 shore samples and 22,230 actual drive contacts remained exactly equal; six sampled tile meshes match worker and all road mesh hashes. All 171 house records remained byte-identical and 4,517 matched procedural trees were checked; 2,396 roots were re-seated with zero error against the actual production lattice. [Root/house check](roots-combined.json). Current in-engine geography contains 488 nodes, 684 edges (537.055km), 12 lakes. Routes, landmarks, water levels and settlement zones were not replaced. Existing texture/lighting pipeline and terrain topology retained.

- [Native Redstone matched camera](redstone-native-compare.jpg): modest landscape changes; 25 shaders linked and zero GL errors, no extra draws.
- [Native Highland Pass matched camera](highland-native-compare.jpg): 22.54% of upper terrain pixels changed by more than five RGB levels, identical 262 draw calls and buffer bytes. Both views link 25 native GLES programs.
- [Offline diagnostic, not a game screenshot](world-hillshade-diagnostic.jpg).
- [Exact combined contact check](world-combined-test.json), [six tile checks](tiles-combined.json), [bake report](world.report.json).

## Regression
The final combined build passed the V115 snow tests, all eight complete stage replay/finish drives, and production entry for every stage and all seven Open World cars. All fifteen measured sprint speeds matched V115 exactly; maximum texture index 31. Stage draw counts matched, Open World entry draws decreased (1–7). All 128 shader pairs linked natively without errors. Native tests use Mesa, not the owner's physical integrated GPU. Neither screenshot proves dynamic responsiveness or physical-device FPS.

```sh
node tools/weather-v113/test.cjs
node tools/audit-v115/test-snow-tracks.cjs
node tools/audit-v116/test-rain.cjs dist/rally.js
node tools/audit-v116/test-world-erosion.cjs dist/rally-ece48caef9100ad8.js dist/rally.js dist/world-geometry-worker-7edafd5d14da6e71.js
node tools/audit-v116/test-world-tiles.cjs dist/rally-ece48caef9100ad8.js dist/rally.js dist/world-geometry-worker-7edafd5d14da6e71.js
RALLY_SHADER_CAPTURE=/tmp/v116-shaders.json node tools/audit-v111/test-all.cjs
python tools/audit-v111/native-link-all.py /tmp/v116-shaders.json
node tools/audit-v114/test-finish-all-stages.cjs
```
