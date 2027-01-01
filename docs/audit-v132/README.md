# Rally World V132 — full-stage country rallies

**80 unique historical physical routes · 9 rallies · 1,463.066 km**. Routes range from Great Orme (5.103 km) to Castagniccia (47.096 km). The old eight short stages remain accessible under Practice; Open World remains intact. Select a country and stage, view route/elevation, drive/recce or complete the selected rally's distinct stages with cumulative championship results. Repeat passes and superspecials shorter than 5 km are not counted as new routes.

## Sources and fidelity

[Full provenance](route-provenance.md). 454/454 regional Mapzen DEM tiles downloaded, 144,248 route points, 468,739 terrain samples, full sample coverage. Not high-resolution LiDAR; exact historical timing controls, craters, features, banking, buildings, vegetation and weather are not independently surveyed. All 80 source lengths are retained. Road grades are capped at 29% to prevent coarse DEM errors, short duplicated backtracking trace loops removed and tight digitization corners locally reconstructed; 18 coincident minor overlaps removed across the complete set. The scene uses the existing PBR, trees, weather, vehicle, replay, audio and authored regional house assets. Outer terrain beyond the measured DEM apron uses smooth estimated continuation, not surveyed geometry. New stages use the existing sky-only HDRI atlas, never a photographed unrelated ground panorama.

## Implementation

- Compressed per-stage route and DEM payloads, SHA-256 checked before use, ~3 MB for the whole catalogue including reusable regional building assets; only the selected route is loaded.
- Worker-generated road rows, shared-height tile terrain, kilometre-scale coarse perimeter and spatial page culling. Road physics remains the existing WRC solver. Static geometry for one selected stage is resident; it is not a full-survey streamed map.
- Route-derived co-driver instructions using existing voice bank, original cars and physics. Long-stage replays sample at 30 Hz with event/finish boundaries to stay within the recorder's bounded memory budget.
- Country/rally stage menu with the actual route map, stage length, elevation profile and data provenance. Desktop, portrait, landscape and D-pad selection are supported; former workflow still available under Practice.

## Validation

The full set passed automated generation, all length/endpoints, grade, every road quad orientation, finite poses at five stations and actual engine finish-gate checks (80/80, 1,471,871 road quads, 16,875 generated co-driver notes). This is not an end-to-end manual run of every stage. See verify-0/1/2.json (initial V132 geometry before the final display-only extended terrain perimeter). The final perimeter is independently exercised in the native render trace. Browser tests used actual menu markup, all 80 routes across three screen sizes, seven viewport layouts, D-pad navigation and live Sweet Lamb launch in software WebGL; hardware FPS has not been measured. See menu images (actual data in UI fixture, not gameplay screenshots). 

[Actual final Castagniccia frame](castagniccia-gameplay.jpg): native GLES3.2, 25 linked programs, 3,224 commands, no GL errors. Actual real-browser earlier geometry build launched 26.47 km Sweet Lamb, held fullscreen, and accepted D-pad stage navigation; final clean-sky change validated separately in native rendering.
