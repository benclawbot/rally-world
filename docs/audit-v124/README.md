# Rally World V124 — 49 requested gaps, implementation and performance assessment

The supplied document enumerates 49 distinct numbered items despite its “top 100” title. All were assessed against the V123 production source. The existing WebGL renderer, public map, authored stages, cars and save data are retained. Standard handling remains the default; advanced competition simulation and expensive photographic effects are explicitly opt-in for integrated graphics.

**Status definitions:** Existing = verified in V123 and retained; Added = working implementation of the requested gameplay effect; Partial = specific scope or method remains missing. Performance figures are local native software-rendering/CPU fixture measurements, not measured hardware FPS on a Radeon 780M.

| # | Assessment |
|---:|---|
| 1 | Added: optional half-resolution depth SSAO (8 bounded samples), not a third-party N8AO import. |
| 2 | Existing: threshold HDR bloom and night gain. |
| 3 | Added: eight-sample jitter, depth-reprojected history, rejection/clamp and cut reset; native adaptive mode retained. |
| 4 | Added: edge-limited sharpening/spatial upscale at reduced render scale; not branded FidelityFX. |
| 5 | Added: optional half-resolution bounded wet-road SSR using actual road wetness and roughness; probe/planar fallback. |
| 6 | Partial: optional volumetric density integration and cloud shadows in Open World; WRC stage photo skies preserved with dynamic stage lighting. |
| 7 | Existing: bounded forest canopy light shafts and height haze. |
| 8 | Added: optional lens dirt/flare and droplet bokeh-like highlights; not optical path tracing. |
| 9 | Added: existing AgX film LUT with weather-responsive grade and optional fine grain. |
| 10 | Existing/improved: replay-car depth-aware DOF, now toggleable. |
| 11 | Added: optional genuine near/far cascaded shadows with shared depth atlas, independent caching and 32-unit limit; default shadow pipeline retained. |
| 12 | Existing/improved: player/NPC contact shadows, baked scenery light and optional screen-depth AO. |
| 13 | Added: bounded persistent skid/rut decals and visual track memory, with replay reset. |
| 14 | Partial: raised snow/mud shoulder and depressed rut impression mesh; no physical base terrain collision deformation. |
| 15 | Added: stage and Open World gradual wetness and rain effects; Advanced tyres respond to conditions. |
| 16 | Existing/improved: shoreline wet banks, water reflections and animated windward foam. |
| 17 | Partial: snow/ice glints and cold grazing tint; not volumetric subsurface scattering/refraction. |
| 18 | Added: existing ground cover gains near-car wind wake; roots remain planted. |
| 19 | Partial: crowd sway, flag holders and camera flashes; no articulated spectator retreat. |
| 21 | Added: distant flocks plus real source-derived CC0 directional deer and cattle impostors, securely placed off-road. No animal collision. |
| 22 | Partial: weekly seasons, temperature-dependent snowline and far canopy palette; not all detailed leaf meshes recolored. |
| 23 | Partial: authentic CC0 Poly Haven Mountainside photo-scan (UV-preserving 21,485-triangle mesh, baked source AO and albedo) integrated roadside in Monte Lerno; not a scan of Monte Lerno or a full pass/village. |
| 24 | Added: replay photo mode accumulates 16 true raster samples into PNG; not path tracing. |
| 25 | Added: optional heat shimmer, cold exhaust vapour and longer dust residence. |
| 26 | Added: Advanced four-corner tyre heat, pressure and wear coupled to grip/load. |
| 27 | Added: five compounds plus Auto, two spares; Advanced championship allocates eleven sets across eight stages. |
| 28 | Added: pressure leaks and tyre/rim failure, choose continued driving or wheel replacement with timed penalty. |
| 29 | Added: running-order sweeping, bounded in-tab 20 m wear bins and polished ice/loose grip; not a 100-layer persistent collision terrain solver. |
| 30 | Added: loose-surface drag at speed/slip. |
| 31 | Added: per-car drivetrain split and estimated adjustable differential characteristics. |
| 32 | Partial: per-corner camber/toe estimates, damper/bump/rebound and anti-dive; no manufacturer suspension linkage simulation. |
| 33 | Added: brake and handbrake temperatures and progressive fade. |
| 34 | Added: coolant/oil heat and damage-linked overheating torque reduction. |
| 35 | Added: altitude/temperature power loss and bounded turbo response/anti-lag. |
| 38 | Added: additional speed-dependent downforce and drag; rear damage estimates wing damage rather than modeling a separate wing. |
| 39 | Added: water-depth/pressure/tread/speed-based aquaplaning approximation. |
| 40 | Added: temperature-dependent snow/ice traction and wear. |
| 41 | Partial: true detached original wheel source groups, gravity, bounce and terrain collision; no independently indexed bumper or wing in original meshes and no debris/traffic collisions. |
| 42 | Existing/improved: bent steering and suspension pull; Advanced asymmetrical tyres add pull. |
| 47 | Added: full recce/practice mode, editable location notes and transition to ranked stage. |
| 48 | Added: three forecast uncertainty tiers linked to actual deterministic weather. |
| 49 | Added: smoothly changing WRC fronts and weather-aware stage rendering. |
| 50 | Added: accelerated stage day/night with dawn/dusk and working headlight illumination. |
| 51 | Added: eight-stage championship, cumulative points, local class benchmark rivals, Power Stage and DNF handling. |
| 56 | Added: sector PB/class deltas and live comparison. |
| 57 | Added: sampled game trajectories, personal/shared ghosts and validated share codes; lightweight ghost overlay rather than additional expensive full vehicle. |
| 62 | Added: genuine streamed Open World routes of 11.2, 13.4 and 18.9 km, solo endurance events. |
| 70 | Added: 10 Hz bounded live stage telemetry, graphs/analysis and CSV export; raw UDP unavailable in standalone browser. |
| 71 | Added: opt-in wheel/pedal/paddle calibration, disconnect/neutral lockout and browser-supported haptics. No claim of device-native directional torque FFB or unverified vendor WebHID protocol. |

The separate introductory technology table mentions WebGPU/TSL as a reference but item 98 is absent from the supplied numbered details. The tested WebGL path and 32-unit compatibility are retained, rather than an unvalidated engine migration.

## Matched performance and release validation

Native EGL/GLES 3.2 llvmpipe rendered the game's recorded production draw stream, at 960×540, High, HDR, full source textures, Supra, four warm frames and eight measured frames per route, matched camera/position, Standard setup, optional expensive effects disabled. Mean completed software FPS includes Python dispatch; it is **not your physical integrated-GPU FPS**. Short-run software timings vary; compare relative cost rather than extrapolating a hardware number.

| Scene | Median frame ms V123 → V124 | Software FPS V123 → V124 | Median draws V123 → V124 | Median triangles V123 → V124 |
|---|---:|---:|---:|---:|
| fir-pass | 282.8 → 252.2 | 3.50 → 3.81 | 314 → 315 | 772,121 → 772,173 |
| ouninpohja | 184.6 → 182.8 | 5.19 → 5.39 | 211 → 213 | 754,324 → 754,329 |
| sweet-lamb | 213.0 → 237.2 | 4.35 → 4.17 | 241 → 242 | 794,366 → 794,452 |
| vargasen | 214.2 → 220.0 | 4.63 → 4.23 | 274.5 → 274.5 | 880,266 → 880,287 |
| world | 213.4 → 203.3 | 4.74 → 4.82 | 80 → 82.5 | 698,956 → 698,967 |

Average across these five fixtures: **4.48 → 4.48 software FPS**. Sweet Lamb and Vargasen were slower in this run; Fir Pass, Ouninpohja and Open World improved. The full 32-unit compatibility limit remains. Photogrammetry anchor (Monte Lerno only) was separately measured, see [scan provenance](PHOTOGRAMMETRY-V124.md); it adds one visible draw and 21,485 triangles, not a global cost. Actual PC FPS and wheel force-feedback require physical hardware validation.

Standard vehicle trajectory parity across seven cars was verified. Advanced adds roughly 0.062ms per 60Hz frame in the isolated CPU fixture. Optional cascade/SSAO/TAA/SSR/photographic effects are not forced on integrated hardware. The historical texture-atlas failure now triggers the real legacy fallback; 108 existing startup/menu/recovery checks passed. Championship accounting, ghost/recce state, tyre allocation, detached wheel geometry and telemetry calibrations have focused regression scripts.
