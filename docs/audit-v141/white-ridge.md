# Rally World V141 White Ridge terrain pilot
Isolated, built against public V140 runtime SHA256 284b9ea5126774f8a3211af36cb79e12d612e9b8c70a0a39f662058331827915. This is a fictional biome, not geographic reconstruction. No shared runtime or published site edited by this task.

## Result
- Offline actual 16m heightfield over 4.736 x 3.776 km (17.883 km²); deterministic prominence, D8 routed sediment, cold-adapted talus and limited wind transport.
- 70,389 nodes, 38,336 changed and 30,130 zero guarded nodes; p90 eligible slope 0.724→0.920, local prominence 11.12→13.83m. Extreme delta -24.875/+28.4375m, RMS 10.424m. Copernicus DSM aggregate slope statistics only, no copied geographic data.
- Roads, shore, houses, world edges protected offline. Same physically traversable terrain and plant support, main/worker same actual height. 2,365 exact changed far 64m height nodes; all other heights/climate bytes unchanged.
- Sidecar compressed 55,073 bytes/raw 92,621. Runtime +10,605 bytes raw/+3,133 gzip; worker +1,453 raw/+759 gzip. No duplicate grid in worker source, no added sampler, texture or topology. Typed arrays ~160kB per main/active worker.
- SHA-256 checks for compressed and decoded bytes; strict shape, region, coordinate, RLE and bounds checks; streaming limits and 3.5s timeout. One selected state immutable before world creation. Missing/invalid/late pack uses old V140 consistent physical and far height. Worker receives structured clone and verifies handshake SHA, otherwise existing synchronous fallback uses the authenticated main terrain. Existing Highland embedded V140 remains.
- Existing SW whitelist supports .bin.gz; explicit successful seen(path) ensures descriptor includes pack. No extra WRC startup fetch.

## Reproducibility
Copy heightfield-v140/terrain-sidecar.mjs (provided in package) to ../heightfield-v140/terrain-sidecar.mjs relative to this folder. Export against exact V140 runtime, run cold bake, build sidecar, patch in isolated directory:
```
node export-white-ridge.cjs BASE/dist/rally.js white-ridge-base
python bake-white-ridge.py
python build-white-ridge-sidecar.py
python patch-white-ridge.py BASE/dist/rally.js CANDIDATE
node --check CANDIDATE/dist/rally.js
```
If using ready bake data, skip first three commands. The patch script intentionally checks exact source anchors; install generated rally.js, new fingerprinted worker and assets/world/heightfield-white-ridge-v141.bin.gz in final release; regenerate hashed index JS and existing PWA release identity as usual. Do not leave old worker pointer. Source hash records V140 used for export; if composing other changes, confirm terrain unchanged and rerun parity tests.

Tests:
```
node test-white-ridge.cjs BASE/dist/rally.js CANDIDATE/dist/rally.js CANDIDATE/dist/world-geometry-worker-47f54743a907afbf.js heightfield-pilot.json
node test-runtime-loader.cjs
# Instrumented actual entry and SW, run CANDIDATE directory as cwd with hashed index.
node ../test-actual-boot.cjs online
```
Native EGL replay is genuine draw-stream replay, not actual browser or physical graphics FPS. Browser wrapper in cloud points at missing binary so no real Chromium run. Instrumented JS game and service-worker code tests use real source and mocked DOM/GL/CacheStorage, not a physical device.

## Exact geometry regression
See qa.log. 4,613 road/wheel samples exact; 13 full road meshes identical; 894 lake rim/bank samples exact; 2,816 settlement samples exact; 1,068 boundary/outside exact; 2,880 worker height samples and 20 complete mesh tiles exact; 716 off-road contacts exact; 716 plant support checks within 0.051mm; 2,365 far updated nodes within .126m quantization; 142,570 unchanged far nodes; climate unchanged. 1,561 sampled physical points changed by exact measured residual.
See runtime-loader.log, actual runtime loader missing/corrupt/early/timeout branches share exact old physical and far hash; valid selects new measured height. Real Node worker init accepts exact SHA or null and rejects mismatched SHA.
