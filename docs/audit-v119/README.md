# Rally World V119 — source-resolution materials and hierarchical forests

Baseline: V118 public runtime SHA-256 350f3b2c726ae2053e9d740d292e38ff1d70938b0e5e8d510c90888971728f8c. V119 is an independent WebGL2 adaptation inspired by [Chlorophyll](https://www.youtube.com/watch?v=VC_NUxbeA0E), not a port of its private engine, a new voxel renderer, or a 10-million-tree simulation.

## Rendering changes and budgets

- 6 road material sets across all eight WRC stages use genuine Poly Haven 2048×2048 source detail in lossless RGB-packed scans. The normal/luminance/AO packing and metric UV repetition remain physically consistent with the prior shader. Five additional ground/stone scans use unmodified 2K publisher JPEG images. Four macro terrain charts gain 1024-pixel content in a lossless 2080×2080 atlas. Five road charts in Open World increase from 496 to 1024 pixels per chart, while the 25 other atlas charts are retained pixel-exact. The Open World atlas remains a single sampler (4160×3120). Not every texture is 2K; no fake upscaling and no claim that authored low-resolution sources suddenly gained detail.
- Source metadata and CC0 provenance: [downloaded scan ledger](full-source-manifest.json), [verified delivery manifest](full-delivery-manifest.json). The complete 13-image pack is 105,995,336 encoded bytes; 25 repo chunks each <=5,000,000 bytes. Three common textures ship same-origin. Other active maps are fetched individually from the user's public Rally World GitHub by verified content hash, size and dimensions, within one shared 15-second optional phase. Only mode/stage-selected maps are requested; one upgrade decode at a time, at most three concurrent chunk requests. If blocked, offline, corrupt, stale, oversize or timeout, retain the exact local legacy maps. Full resolution default; `fullTextures=0` restores V118 texture selection, `compactTextures=1` selects the conservative fallback. A genuinely low-memory Low preset keeps its older substitutions. Browser fallback is intentional, not a promise that every connection gets every HQ map.
- New forest hierarchy: 32m/64m stage nodes and 64m/128m world nodes from existing roots/crown volume. Coarse bounds skip unnecessary visibility checks. Candidate farther dense canopy is a 16-triangle three-dimensional cap with measured occupancy/shape; projected-error gating, dither transition, road/lake clearance and original near mesh detail. Existing tree and world placement, shadows, vehicle shapes, road/terrain, materials and gameplay unchanged except the intended texture and vegetation render work. Integrated High keeps current 320m WRC tree range; Ultra can extend eligible patches. World generation amortizes parent/child build work in frame-budgeted generator steps. No extra texture units, no new render pass or hardware RT. This is a modest first adaptation; dense proxies are not selected in every camera. Details, tests and representative actual Ultra render: [forest audit](forest-hlod.md).
- Actual Ultra Ouninpohja proof: eight aggregate patches, 120 fully represented original stems, 170.25 weighted stems, 128 patch triangles; 2,711 exact frustum tests avoided. Optional extra coverage is not free, and this occluded view was visually nearly identical. Default integrated High Fir example avoided 3,298 individual plane checks. The actual High Pinehaven forward frame selected zero complete proxy patches; coarse hierarchy still skipped 340 main-pass child bin tests. Neither claim means all those roots were formerly rendered individually at the old distance limit.

## Measured before/after

Native software GLES replays, same actual game poses, 1280×720 output / 960×540 internal (75%), fixed High integrated capability profile. Four routes each with 24 observed frames after warmup; alternate before and after order and CPU affinity on the same Mesa llvmpipe machine. These are real completed software render command streams plus Python dispatch; **not browser RAF or physical integrated-PC FPS**. [Raw metrics, P95 and decoded resource estimates](matched-performance.json).

| Matched view | V118 software FPS | V119 software FPS | P95 frame ms before → after |
|---|---:|---:|---:|
| Fir Pass wet chase | 4.44 | 5.00 | 262.1 → 221.5 |
| Ouninpohja roof | 8.62 | 7.22 | 127.6 → 164.7 |
| Sweet Lamb mud chase | 9.78 | 9.40 | 111.5 → 129.5 |
| Pinehaven Open World chase | 8.84 | 8.29 | 123.5 → 138.9 |

Combined throughput 7.18 → 7.07 software FPS (−1.6%). More detail at approximately equal aggregate render throughput, not a universal speed gain: the Finnish roof view became slower. Known texture and buffer/render-target allocation peaks in this fixture increased by ~64–75 MiB; Fir Pass 398→462 MiB and Open World Pinehaven 472→546 MiB. This is a conservative tracked allocation estimate, not driver VRAM telemetry. Texture slot maxima remain 31 WRC, 30 Open World (32 combined slots budget). Real PC performance remains to be measured on target device.

![Matched actual native game frames](matched-gameplay-before-after.jpg)

![Native close-road material diagnostic, identical lighting and scale](full-texture-native-comparison.png)

The material close-up is a controlled EGL material diagnostic, not gameplay footage. At gameplay distance, sharper texture differences may be subtle because mip filtering and speed blur still behave normally.

## Validation

- Actual production HTML entry smoke: 8 WRC stage packs + all seven Open World garage cars, world identity and swaps preserved; all selected HQ maps validated on available local files; 32-slot constraint. See stage-entry.json, world-entry.json.
- Native shader links: 95 unique stage program pairs; separate world shader log. Native matched game frames have no GL errors.
- Eight complete stage drive/replay paths: 15,940m and 587 measured keyframes. 120 prior fullscreen/controller navigation/cache checks. 10 texture-loader integrity/fallback tests and focused forest tests (20,000 page culling comparisons).
- Live browser preview displayed the clear existing WebGL2-unavailable recovery screen on the cloud browser. Native EGL software captures provide the full visual path, but the cloud browser cannot validate physical 3D FPS. No claim of real-PC 60 FPS.
- Deployment manifest keeps recent app entries, all active stage/car assets and exact live V66 atlas. Removed from the hosting projection only old inactive app entries and three proven authoring-only atlases; originals remain in GitHub.

## Reproduce

```sh
python tools/world/v66/materials/assemble_asset.py
python tools/audit-v119/assemble-full-v119.py
node tools/audit-v119/test_full_textures_v119.cjs
node tools/audit-v119/test-hlod.cjs
node tools/audit-v119/test-all.cjs --stages-only
node tools/audit-v119/test-all.cjs --world-only
```

The native benchmark is `tools/audit-v119/trace-benchmark.cjs`, `replay-benchmark.py` and `measure-residency.py`. For HQ candidate traces use `QA_FULL_TEXTURES=1`; actual saved maps are read and SHA-checked. At 1280×720, `RALLY_RENDER_SCALE=.75 RALLY_HDR_PROFILE=1 RALLY_RENDER_BENCH=24 RALLY_SEAT=chase`. World route adds `QA_WORLD=1 WORLD_X=-11246 WORLD_Z=-2602 QA_WORLD_WORKERS=1`. Compare against the immutable V118 filename, one replay at a time. The benchmark directly substitutes verified decoded image objects in the Node renderer trace; separate production-entry tests execute the genuine loader.
