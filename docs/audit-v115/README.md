# V115 snow-on-car merge

The feature branch tip is `433ec44eaccc06f9b2fdad0dbf692d3019541ab5`, based on V112. The integration retains main at V114 (`2abd5e815590dbe45ea33fed5e9353f0a33069d4`): the existing individual-wheel physics, winter rut styles, terrain erosion, removed decorative panels, and finish pass-by are not overwritten.

- Original snow accumulation state and material shader integrated; snow collects on paint facing upward, sheds with air speed and clears faster on the warm bonnet. Attached to existing car paint shader, no new texture units or render pass.
- Enabled Swedish falling snow and wiper behavior from the branch.
- Resolved the tyre-mark conflict in favor of V114's compacted-snow shoulders, slush, and ice style. Integration extends snow life up to 22 seconds, capped at 260 samples, with 120-sample/6.8-second dry history unchanged. Night tint follows daylight. Trail density is reduced for winter, preserving the existing draw.
- The branch's authored test is retained byte-for-byte; additional winter track tests cover history expiry, dry bounds, slush and ice.
- Native GLES matched render (same Vargåsen camera, 1600×900) linked all 23 programs before and after. [Matched visual comparison](snow-native-compare.jpg). Sweden alone activates its existing precipitation draw. 
- All eight stages and all seven Open World car swaps passed the production-entry regression, unchanged sprint speeds, maximum texture-unit index 31. All 128 shader pairs linked. Complete eight-stage replay/finish regression passed. These are software-renderer and instrumented tests, not a physical-PC FPS benchmark.

Run from repo root:
```sh
node tools/weather-v113/test.cjs
node tools/audit-v115/test-snow-tracks.cjs
RALLY_SHADER_CAPTURE=/tmp/v115-shaders.json node tools/audit-v111/test-all.cjs
python tools/audit-v111/native-link-all.py /tmp/v115-shaders.json
node tools/audit-v114/test-finish-all-stages.cjs
```
