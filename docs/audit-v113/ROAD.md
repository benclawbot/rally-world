# Rally World V113 shoulder / roadside transition candidate

Base released V112 SHA256 d11d2b171178bbf590f2540488183c54bf4812557a26fa6b3c5effea120da651. No changes to road centerlines, physical widths, route graph, pace notes, authored stage packs, vehicle physics, tyres, or dynamic storm shaders.

- Sweden existing ploughed berm: smooth transverse curvature only in existing tag2 snow-bank rows outside the road, with ±10cm maximum adjustment, shared row identity and corrected normals. Inner and outer edge coordinates/heights preserved, shared contact index built afterwards. No extra vertices/indices. Seven stage packs tested, 28,194 interior height queries unchanged, 134,400 existing Sweden berm vertex heights adjusted, max 0.1000004m (Float32 roundoff), max observed off-road contact height delta 0.0926166m, centerline/road array identical, max measured edge height delta 0.000022386m due triangle interpolation. Other stages all geometry identical. This is bounded conditioning of authored analogues, not actual surveyed real-world geography. No change to collision objects; roadborne driving remains geometrically identical, off-road bank contact now follows modified rendered shape.
- WRC road fringe (except Sweden, separate weather agent) and outside shoulder use existing sampled shingle/soil/clod scans with stage-specific tints. Variable width loose gravel/detritus edge and small disconnected moisture sediment visual stains, no physical road deformation. Rejected initial pale uniform shoulder candidate; final keeps warm existing forest litter and adds irregular mineral edge only. Sweden toe mask limited to outside tag2, complements separate weather material and particles.
- Full/lean Open World verge: same existing material readings and existing grass scan fetch, matched macro scale to terrain; fragmented mineral deposition, varying lateral spill widths and drainage stain. Native scene improvement modest because narrow shoulder is small fraction of screenshot. No new terrain material fetches, samplers, draw calls, geometry, texture buffers or new assets. Existing roadside object layout already uses seeded bands, biome-aware terrain clearance, existing sourced vegetation, and geological boulders/logs; not altered to avoid changing worker/main topology or raising geometry budget. No claim physical drainage sim or surveyed actual bank.

## Actual native production renders
All comparisons same exact camera/fixture, 1200×675, hardware capability profile recorded production commands, software llvmpipe GLES replay. This validates shader/geometry/rendering, **not physical iGPU FPS**. WRC Sweden & Fir Pass station 180m; World highway -11250,-2600.

| Fixture | MAE RGB/255 | % pixels with channel diff >5 | GL commands | draws | max texture index | bufferData bytes |
|---|---:|---:|---:|---:|---:|---:|
| Sweden | 2.401 | 14.60% | 4,062 | 1,266 | 31 | 47,941,484 |
| Fir (final) | .528 | 4.67% | 4,246 | 1,269 | 31 | 37,366,988 |
| World Auto | .118 | 1.56% | 10,037 | 444 | 30 | 61,769,000 |

All resource counts identical before/after per fixture; World retains 129,849 terrain/world quads. Draw totals exclude the two drawBuffers state commands. Submitted triangles across all recorded passes (not unique visible geometry): Sweden 1,955,251, Fir 1,742,816, World 1,255,711; exactly same in both candidates. Native screenshots: `vargasen-comparison.jpg`, `fir-final-comparison.jpg`, `world-comparison.jpg`.

Apply unified patch `road.patch` or `patch-road.py` anchor-based transforms to current combined runtime. No extra runtime assets. `test-berm.cjs` reproduces packed-stage geometry/contact invariants. `trace.cjs` records production commands including texture subimage bytes (and graphics override). Do not apply generated candidate as wholesale replacement over other agents. Integrate before story patch; `prepareBackdrop` anchor retained.
