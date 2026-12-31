# V108 — Visibility, batching and allocation audit
Baseline: the V107 public runtime 9244ac61e9379782 (32-unit integrated graphics guard). User request: apply 12 optimization techniques from Johan Agentic's reel and retain them as reusable repository skills. See the complete implementation/status matrix in [game-performance](../../skills/game-performance/SKILL.md#twelve-technique-implementation-checklist-johan-agentic-reel-v108).

Changes to the real runtime:
- Precomputed, conservative root range rejection for WRC foliage pages and Open World tree/verge bins. Exact legacy per-root tests remain the authority. WRC prewarm readiness is unchanged; fixed vegetation models are not removed just because a card's distance limit is shorter.
- Existing paged terrain VAOs now optionally batch multiple individually visible index runs via WEBGL_multi_draw. The fallback submits the same ranges in the same order. No hidden cell is submitted or visible cell removed. No added shader or sampler.
- Reusable foliage tile worklist/records and instance-stream descriptors; retired tile references are cleared. Remove temporary tile mesh arrays. No geometry, material, wind or LOD threshold change.
- Remove one provably uncalled superseded traffic budget helper. Older hashed runtimes stay unchanged.
- No physics, controls, road, lighting, texture, engine audio, weather, saves or internal render scale changes. Keep existing quantization, procedural generation, light baking, atlas materials, traffic/foliage LODs, leaf impostors, particle pooling and hybrid audio.
- Deliberately retain 3D distant building proxies rather than inaccurate flat cards; existing conservative hill occlusion remains, without using a building bounding box as an opaque occluder.

Validation:
`python tools/audit-v108/build.py` derives the candidate from the SHA-pinned immutable V107 source.
`node tools/audit-v108/test-visibility.cjs` checks 30,000 root-bin configurations, 1,000 boundary cases, and all 65,536 page masks in both batching modes.
`node tools/performance/draw-parity.cjs dist/rally-9244ac61e9379782.js` vs current runtime validates observed Open World foliage stream byte hashes over four moving positions and all four passes.
`python tools/audit-v108/pack.py DEST --receipt docs/audit-v108/static-manifest.json` preserves V107's entire published path inventory, changes shell entry, and adds only the new immutable runtime. 256 MiB deployment cap; 12 MiB minimum headroom for this release. No removed sources or assets.

The reported reel FPS and package size are not directly comparable. A software rendering check cannot prove the Windows integrated GPU frame rate. Device-side P95/P99 remains the decisive benchmark.

Results so far: the Open World moving foliage trace at four road stations × four passes (16 cases) was exactly identical in draw counts, instance counts, submitted byte count and SHA-256 of the vertex upload. Sweet Lamb chase at 640×360, station 950 m, replayed through Mesa llvmpipe native GLES 3.2: 23 programs linked, 3,250 commands without GL errors for each build; the entire draw/state stream and binary buffer payload were identical. Both final screenshots SHA-256: `1b05459f33d55439479819f2216282eb8c9acefcc42c4e1710bbe588b28ef9f8`. This is native replay of production draw data, not a physical Windows FPS measurement.

Eight contiguous production Sweet Lamb render poses: landscape frustum checks 17,774 → 6,290 (64.61% fewer); individual plant-plane tests unchanged at 63,194. All 5,996 recorded draw/state commands and binary payloads exactly identical. This is a CPU work-count reduction, not a 64.61% FPS improvement. `node tools/audit-v108/measure-roots.cjs` instruments the existing native recorder without changing the shipped runtime.
