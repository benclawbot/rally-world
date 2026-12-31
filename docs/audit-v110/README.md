# V110 scenery realism

Genuine CC0 Poly Haven fir/pine photographic needle and bark maps, source fern_02_a/d geometry (Blender-decimated), recalibrated foliage lighting and lower arched fern silhouettes; matched two-view LOD cards. Terrain uses four scanned surfaces, elevation and slope-aware irregular substrate patches; existing road layout, physics, cars and weather stay intact. New runtime textures reuse the same sampler slots; no extra passes.

WRC matched 1600×900 native render: 23 linked programs, 1,323 draws unchanged, 5,833,298 → 5,821,046 submitted triangles across all passes (0.21% fewer), texture units 0–31, no GLES errors. Mesa software renderer, not physical integrated-GPU FPS. Native comparisons are not Blender renders or concept art. Some distant terrain grazing-angle streaks remain; further optical realism and physical PC testing remain desirable.

See vegetation-sources.json and terrain-sources.json for source URLs and digests. Raw source downloads are not bundled in the runtime. Tools are build recipes; original baseline and source art are required. The full packed source trees remain in version history. No protected car geometry or licenses changed.

Combined V110 Open World Auto, 1600×900, same camera and car as V109: 25 linked programs, 10,029 draw/state commands, 444 drawing calls (unchanged), 1,257,533 → 1,255,711 submitted triangles across all passes, max texture index 30 (31 units), no native GL errors. This is the production GLSL/frame stream executed in native Mesa GLES and not a measurement on the user's integrated GPU. All eight WRC stages start and drive; Open World garage retains seven cars including Supra, and hot-swap preserves world, route and run. Existing offline service worker remains entry-hash scoped. The static deploy preserves all V109 assets and V108/V109 entry bundles; only the three older inactive V100–V102 scripts are omitted from this deployment, retained in source.

## Matched gameplay frames

![WRC vegetation comparison](Rally-World-Forest-Before-After.jpg)

![Open World scenery comparison](Rally-World-Open-World-Before-After.jpg)
