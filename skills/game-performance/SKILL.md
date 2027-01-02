---
name: game-performance
description: Profile and optimize real-time games, especially WebGL/WebGPU and procedural 3D worlds, for stable frame pacing while preserving visual fidelity. Use for low FPS, stutters, streaming stalls, rendering costs, and performance acceptance tests; not for generic web page speed.
---

# Real-time game performance

## Start with evidence
- Inspect the shipping build, renderer, assets, and hardware target. Preserve approved visuals, original mesh shapes, existing controls, map and simulation.
- Profile a reproducible moving route, not just a stationary scene. Include dense scenery, turns, weather, traffic, new asset boundaries, camera swaps, and transitions. Match device, viewport, internal render resolution, graphics preset and replay inputs across A/B. Warm shaders and record startup separately.
- 60 Hz = 16.67 ms per frame; budget about 12–14 ms GPU and 2–4 ms main-thread work on the target machine, allowing compositor headroom. Capture median, p95/p99 frame time, 1% low FPS, frames over 25/33/50 ms, longest hitch, GPU/CPU/physics cost, draw calls, tris, uploads, and resident bytes. Do not confuse an FPS average with smoothness. Local software render or fake-GL timing is not physical hardware evidence.
- Diagnose the dominant problem: GPU fill/overdraw vs geometry vs CPU submission vs synchronous streaming/GC vs shader compilation. Test one major variable at a time. Revert ineffective or visible-regression changes.

## Optimization vocabulary and application
| Technique | Apply when | Guardrail |
|---|---|---|
| Frustum culling | Whole objects or clusters outside each camera/pass | Conservative bounds including motion, shadows and reflection cameras; never remove assets visible to another pass. |
| Occlusion culling | Hills/buildings hide entire clusters | Conservative horizon or hierarchical depth; fail open if uncertain; avoid synchronous GPU readbacks. |
| Draw-call batching | Many identical materials/nearby static objects | Merge spatially bounded groups, retain per-cluster culling, vertex attributes and UVs. |
| GPU instancing | Repeated foliage, roadside props, particles | Shared mesh/material with stable variation; use tight bounds and reusable buffers. |
| LOD/HLOD | Far meshes, shadows or distant particles | Screen-space error and hysteresis, silhouette consistency, gradual transitions. No low-detail near-car replacement. |
| Billboard impostors | Distant trees, cliffs or skyline | Multi-angle or depth-aware, alpha-tested and correctly mipmapped, match lighting and original silhouette. |
| Baked lighting | Static indirect lighting, AO, local emissive fixtures | Retain dynamic sun/weather and near contact shadows; no baked daylight into a night scene. |
| Object pooling | Sparks, spray, AI, runtime mesh/buffer objects | Reuse storage, no per-frame heap churn; cap work and avoid allocation spikes. |
| Mesh quantization | Disk, transfer and GPU bandwidth | Quantize in local coordinates with measured projected error; keep index bounds, normals, original car shape. |
| Texture compression & mipmaps | VRAM, bandwidth, aliases | Prefer GPU-compressed formats with capability fallback, adequate near-camera normal/roughness precision, anisotropic filtering. |
| Tree shaking / lazy assets | Unused code, startup and dependency cost | Keep real runtime features and deterministic builds; startup/bytes improvements are not FPS claims. |
| Procedural generation | Large repeated worlds | Seeded stable world; write worker-side geometry, prefetch along motion, cache deterministic results. |
| Audio synthesis & reuse | Many bespoke audio assets | Preserve audible quality and original/authorized music workflow. Asset-size reduction is not a graphics optimization. |

## Stutter-specific pass
- Inspect the worst frames. Avoid rebuilding terrain, vegetation, lake meshes, sky horizons, reflection probes, UI and shadow maps at once. Stream ahead by car velocity and route with slack; move pure computation to workers. Prioritize near-visible assets, keep old LOD alive until replacement is complete, spread uploads/deletes over a measured per-frame budget, prewarm shader variants and predictable asset jobs during loading.
- Keep reflections on complete published atlases, one face per frame, and schedule noncritical shadow/planar-probe updates on separate frames; do not recapture a full cube just because an overloaded frame advanced the car.
- Prefer a stable render scale with sustained-pressure hysteresis and cooldown; do not resize attachments on every isolated hitch. Offer explicit quality choices and report actual internal resolution. Never reduce visible quality silently to claim better performance.
- Preserve simulation time and use fixed steps/interpolation where appropriate. Bound physics catch-up; don't make car speed, grip or race clock depend on render FPS.
- Cache HUD geometry, avoid layout thrash, and only update data at appropriate cadence. Reuse typed arrays and object pools.
- Re-run the real game, review matched moving screenshots and worst-frame traces, quantify gains, and report untested hardware. Test at least a prolonged route crossing multiple streaming boundaries, weather transitions and fast driving. Treat regressions and unstable p99 as release blockers.
- For public releases, maintain existing deployment/repo and asset licensing; save reproducible tests and measurements. Do not publish speculative claims.

## Reference provenance
User-shared racing optimization reel by ali.builds.things: https://www.instagram.com/reel/Dha2gwVzMCY/. Its reported 16→60 FPS and 147→1.4 MB are creator-specific Chrome/M4 Pro measurements, not universal outcomes. The transferable vocabulary is the method checklist above; judge every change against the actual project's renderer and hardware.

## Rally World: measured PC frame-pacing patterns (V85)
- An optional tile decoration miss must not suppress a whole driving frame. Present already-resident roads/terrain/trees, record a fallback, and let the worker fill detail. Force the *closest* tile late in QA. Confirm the car, road and HUD continue, without hiding a real terrain/bootstrap failure.
- Accelerate foliage with conservative parent-bin tests and cached immutable per-root parameters, not density cuts. Preserve child/instance order and use the original exact shader and LOD calculations at all transition boundaries. Compare identical poses by native pixel readback and repeat moving CPU measurements in alternating order.
- Warm the first real cockpit/dash/mirror draw under the loading overlay, then restore the requested camera. An already linked program can still specialize on first draw. Distinguish shifted loading cost from actual work removed.
- Count only successfully drawn gameplay/replay frames for presented FPS, and separately log missed attempts. Test one presentation per two RAFs, pauses and backgrounding. Software driver timings prove behavior, not PC refresh-rate targets.


## Exact worker-to-GPU vertex handoff (V98)
Profile buffers by field and by camera distance before shrinking the view halo. At the Pinehaven start, more than 90% of the far typed-array bytes were double-precision road attributes and weights prepared for an already-Float32 GPU buffer. Compute all bounds and compact topology tests on their original doubles, then transfer exactly what WebGL consumes. Preserve a deterministic local fallback and validate any received alternate index against the local vertex count. Keep GPU bytes, individual camera views, collision queries, tile readiness, peak allocations and physical-device FPS distinct; a smaller transferable buffer is not a GPU draw saving or an internet download saving. See [V98](../../docs/audit-v98/README.md).

- Preserve immutable current and prior runtime/worker URLs, all authoring and fallback assets in source. Stage public assets with the reviewed REL02 omission ledger and verify exact dependencies, bytes, archive overhead and headroom; never infer an asset is unused from a single browser session. Packaging capacity is not game FPS. See `docs/audit-v100/README.md`.

## Twelve-technique implementation checklist (Johan Agentic reel, V108)
The user-provided summary reports 30 → 50 FPS under 7× CPU throttling and 0.57 MB for the creator's game. These are not Rally World measurements or a comparable asset budget. Never exchange a scanned-material, detailed 3D driving game for a tiny demo to chase download size. Apply each technique to the actual bottleneck, not merely to satisfy a buzzword.

| # | Technique | Implement and verify | Rally World V108 status |
|---|---|---|---|
| 1 | Frustum culling | Precompute conservative cluster bounds. Test parent, child and actual page; use per-pass view planes for mirrors, sun and probes. Reject an entire root bin by nearest-bound squared distance only if every root is beyond its existing distance gate. | Existing terrain, foliage, lakes and traffic culling; extra exact range rejection in WRC and Open World. |
| 2 | Occlusion culling | Use conservative heightfield horizon or hierarchical depth; opaque occluder only, bound the whole target. Never block on GPU query/readback or reuse stale visibility after a camera move. | Existing terrain horizon culls hidden foliage/terrain/props. Building-only occlusion is not added blindly: a bounding box of a house is not an opaque wall. Profile and prove actual building occluders first. |
| 3 | Batching/instancing | Merge only compatible visible draw runs; preserve original primitive order, VAO, state and index width. Prefer instancing repeated scenery. Probe optional extensions; identical fallback if absent. | Stage multi-draw, instanced plants and paged world terrain; V108 combines disjoint visible runs of the same terrain VAO using WEBGL_multi_draw when supported. |
| 4 | LOD | Screen-space error and distance plus hysteresis; no near-car shape changes, no visible pop; preserve road collision mesh. | Same-source botanical meshes/cards and road shoulders, traffic and terrain LODs remain. V108 skips only roots already past their LOD limits. |
| 5 | Impostors | Bake multi-angle or octahedral views from original geometry, include depth/normal/alpha when necessary, mipmap with alpha coverage, match sky and material. Check silhouette and transitions while orbiting. | Existing same-source octahedral tree impostors. Distant buildings use inexpensive textured 3D proxies: retain them where a flat card is less convincing and not a proven saving. |
| 6 | Light baking | Bake static ambient occlusion, irradiance and emissive trim into shared textures; keep moving sun, headlights, weather and dynamic contact shadows live. Separate lighting bake size and GPU time. | Existing scanned/baked AO, terrain masks, sky irradiance and cached shadows/lake geometry. No tunnel-light bake is necessary for a world without dozens of dynamic tunnel lights. |
| 7 | Object pooling | Fixed-capacity typed particle storage; reuse geometry/visibility/upload worklists, clear retired references, reset counters, cap sizes, dispose on reload. | Existing GPU procedural rain/snow, tyre spray and runoff pools, workers and instance buffers; V108 reuses foliage tile records and upload descriptors. |
| 8 | Mesh quantization | Compress in mesh-local coordinates, store scale/offset and signed normals, validate transformed position, silhouette, seams and GPU decode. Use 16-bit indices where possible. Do not down-quantize player meshes to meet an arbitrary file size. | Existing quantized botanical geometry and 16/32-bit indexed world meshes, exact Float32 road transport. Keep approved detailed models and geometry precision. |
| 9 | Trim sheets | Reuse a small mip-safe PBR material atlas for facades, frames, stone and roofs; pad tile edges; avoid repeating oversized unique maps. | Existing shared architectural/road/ground material atlases and mips. Preserve current texture texel density and the verified 32 texture-unit limit. |
| 10 | Tree shaking | Remove demonstrably unreachable code or lazy-load scoped modules; keep historical content-addressed runtimes immutable and verify offline entry dependencies. Do not use mass minification as a substitute for a source audit (function-source fingerprints protect baked data). | V108 removes an uncalled superseded traffic-budget policy; keeps current traffic, previous browser clients, physics, audio and all source assets. |
| 11 | Audio synthesis | Use original procedural engine harmonics/noise for fallback/effects on the audio clock; reuse persistent worklet/oscillator voices. Keep authentic recorded engine layers if replacing them worsens timbre. Measure audio CPU separately. | Hybrid recorded car-specific engine audio plus AudioWorklet and native synthesis, turbo, road and gear effects. Preserve the approved engine character and music. |
| 12 | Procedural generation | Store stable seed + authoring rules, use deterministic worker generation and offline bakes, retain old ready tiles until replacements finish. Check exact road graph, spawn, contact and replay data. | Seed 61 Open World terrain and ecology, 256 m streamed tiles, authored routes, prewarm, worker and bake paths preserved. |

### Release gate
- Test the baseline and candidate on identical routes, weather, quality, resolution, camera, traffic and inputs. Compare visible geometry/instance buffers, actual rendered pixels, GL errors (including 32 texture units), frame-time median and P95/P99 plus stalls and startup.
- Prove both extension and fallback paths; exhaust visibility-mask edge cases and compare exact draw order. Object pool records must not retain evicted tiles. Measure allocation high-water and CPU work separately from GPU timings.
- Show measurements honestly: submitted range savings do not equal FPS, offline GLES/CPU mocks do not equal physical integrated graphics, and package size is not gameplay speed. If there is no measured or credible benefit, keep the existing solution or roll back.
- User's target is stable desktop 60 FPS without sacrificing approved visuals; playable 30 FPS is preferable to a 5 FPS slideshow. Preserve the current real-world terrain, car models, engine sounds, menus, saves and original settings. See `docs/audit-v108/README.md` for evidence and limitations.

## Hierarchical scene residency and source-resolution materials

See the Chlorophyll-inspired hierarchy in [world-generation](../world-generation/SKILL.md#chlorophyll-inspired-hierarchical-vegetation). Reduce far object count, not just poly count: cull whole spatial clusters and represent subpixel forest patches with conservative, same-source canopy aggregates. Keep precomputed LOD data and bounded active tiles. Do not claim full voxel rendering, GPU-driven meshlet traversal, or dynamic voxel GI unless the implementation actually does it.

Keep source images at original useful resolution and avoid repeated lossy recompression or fake upscaling. A high-resolution near material and low-res mip levels for distant sampling coexist; atlas padding and source scale must match. Measure decoded GPU memory (including mipmaps), not WEBP/PNG download bytes. Load near-critical equivalents first, limit concurrent decodes/upload pressure, and retain the old material until replacements are ready. Validate at 32 texture units and keep a verified low-memory fallback. A higher pixel count is not inherently better quality if the original texture has no additional information.

### V127: temporal continuity is a performance requirement
- Drive the same route at different output scales and camera headings; adaptive resolution must never change tree identities or LOD decisions. Use reference-output angular size and a broad distance blend rather than current pixel count or camera-space depth.
- Use complementary coverage masks for tree meshes and impostors. One shared threshold gives one representation per covered sample; avoid multiplying two independent masks. Crossfade photographed view angles in premultiplied alpha and keep canopy lighting rooted to the tree.
- Fade cached shadow receivers in a camera-relative safe region before the atlas edge, not at its snapped refresh center. Keep stationary shadows cached.
- For streamed props, retain the completed outgoing mesh until the incoming mesh fades in; cap outstanding transitions and defer commits rather than dropping visible geometry. Warmed startup assets appear fully loaded.
- Interpolate panoramic terrain metadata in decoded 16-bit angle space, not packed byte channels. Incremental refresh produces complete target rows; preserve the old complete row while blending. No extra material sampler or screen pass.
- Compare the same moving viewpoint and use real GPU measurements. Native software render timings identify regressions but are not physical iGPU FPS.

### V128 camera and terrain continuity
Interpolate camera transforms in the moving vehicle's local frame, using quaternion slerp and optical parameters, not raw view-projection coefficients. When interior and exterior pipelines differ, pass through a shared unobstructed pose and retain one scene render per frame; smoothly gate windscreen optical effects at their physical surface. Verify rapid changes, recovery, and exact settled camera endpoints. Separate camera animation blur from speed-dependent shutter. Bake terrain erosion into the authoritative elevation field; radii/stripes for horizon updates must be benchmarked and aligned to the same DEM. Do not describe fixed photographic panoramas as physically eroded topology.

### Full-stage and offline regression gates

When long routes replace short challenges, inspect time, sample, storage and cache limits as well as render budgets. For bounded ghost history, compact samples in-place only at saturation, preserve first/finish poses and monotonic timestamps, verify interpolation and PB/recovery behavior. Add new optional terrain sidecars to actual boot dependency tracking and exercise service-worker offline navigation with the real selected stage; confirm valid and absent/corrupt asset paths independently. Keep immediate prior release rollback and remove only verified unreferenced older runtime/worker assets from bounded packages; never reduce visible asset quality merely to fit an archive. [V140 release audit](../../docs/audit-v140/README.md).

### Release archive headroom without changing visible quality

For versioned static deployments, statically and dynamically prove an asset truly retired before excluding it from a new deployment. Check exact SHA, both active and immediate rollback runtimes and workers, decoded gzip manifests, dynamic fallback paths, legacy modes, model geometry, actual boot asset path/hash lists, and offline bundles. Compare actual paired draw streams and native pixels; preserve source repository assets, licenses and saved rollback releases. Do not prune active texture quality tiers or assume missing literal references means unused. [V141 exact prune audit](../../docs/audit-v141/static-prune.md).
