# Rally World V89 — game atlas cartography
Independent map-only patch. The existing map is re-styled as a vivid, high-contrast racing-game atlas using the supplied map reference as art direction, not replicated geographic content. The new image draws the original world shape and elevation and adds illustrative tonal surface texture, not new navigable terrain.

## Integration
`python install.py PATH/TO/dist/rally.js` after the map menu/UI installer. Guarded exact anchors patch a single WorldGeography 2D renderer, map texture path, offline prefetch asset path, and WorldMenu.draw crop. No gameplay physics, roads, event data, 3D assets, terrain or navigation rules are modified. Retains the exact worldToMap/mapToWorld transform, including all route/race/spawn coordinates and 1×/2×/4× viewport. WorldMenu passes viewport to drawMap directly; actual roads, terrain, names and scale are rendered at correct view coordinates, separately from existing route and pin UI. Storm marker projection uses the same viewport (no extra scaled crop). Optional `sync-geography.py PATH/TO/tools/world/geography.js` mirrors the map-only module in canonical source template.

The WebP is 4608×2592, 481,908 bytes, SHA256 4fa464638c2fbc5cbdae9fb9d9036c8a63e7915156b268b566d4abe07498046e. Cache uses versioned filename. Peak decoded texture ~45.6 MiB if fully decoded; map-only, no full-world new graphics resources. Old 1280×720 WebP 244,654 bytes; can retain for prior hashed bundles, or remove only if no live reference remains. Does not require network or external art.

## Regeneration
```
node sample-geography.cjs /path/to/old/dist/rally.js geography-1152.f32 1152
node extract-locations.cjs /path/to/old/dist/rally.js locations.json
ATLAS_FACTOR=4 ATLAS_QUALITY=84 python atlas.py geography-1152.f32 map-atlas-61-v89.webp 1152
```
Dependencies: Node, NumPy, SciPy, Pillow. 746,496 real world samples (64 s in local run). Actual terrain/biome source is used; broadly shaded and locally generalised near shores to avoid the old radial emboss appearance. Exact 12 original polygon masks (830–2074 vertices each) are rasterised at native 4.6K output; depth shading follows the source depth curve. Fine canopy texture, weathered rock colour and settlement-local agricultural-tonal patchwork are purely cartographic aesthetic cues. There are no added roads, trails, water bodies, settlements or geography changes. Sampled vector lake trim follows original shore; terrain and sharp road vectors remain crisp when zoomed.

## Validation
`node test-geometry.cjs OLD/dist/rally.js PATCHED/dist/rally.js`
- 562 road edges, 476 nodes, all 12 lakes, 11 regions, 11 settlements and junctions exact pre/post geometry hash.
- All eight regional race routes, start/finish/gate and road-point coordinates identical hash.
- 3,267 viewport/map round trips at 1×, 2× and 4×: zero numeric error; 121 sampled exact spawn/elevation pairs unchanged.
- All 12 lake centers validated dark blue in actual output.
- `python preview-map.py OLD/dist PATCHED/dist outputs` renders actual production WorldGeography JS in native Chromium 2D Canvas (not full game). Four before/after viewport images and two 4× images, visual inspection completed. Actual full game screenshots/keyboard and marker regression verified separately by the collaborating map-menu agent; final review on integrated candidate pending parent handoff.
- Native local Chromium rough JS draw call timings cached map redraw 2–4 ms in final high-res harness; first actual raster upload 132–260 ms in software. These are not PC GPU/frame time or gameplay FPS results; rendering only in map menu.

## Files
install.py, sync-geography.py, map-atlas-61-v89.webp, cartography.js = exact reproducible patch
sample-geography.cjs, extract-locations.cjs, atlas.py, locations.json = art generator and inputs
test-geometry.cjs, geometry-evidence.json, lake-raster-evidence.json, preview-map.py = reproducible checks
final-hi-preview/ = actual source canvas render screenshots (not composited gameplay)
