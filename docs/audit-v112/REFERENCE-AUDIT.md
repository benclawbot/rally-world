# Rally World vs Assetto Corsa Rally — comparative art and simulation brief

Reference supplied by the player: [Rally Hub, Jännerrallye 2026 Highlights](https://www.youtube.com/watch?v=7mkl6J_qdMk). The actual player remained buffering in the cloud browser; these observations are from visible seek-preview stills, not a full motion/audio review. The timestamps are approximate preview positions.

| Preview | Observed visual idea | Transferable replay direction |
|---|---|---|
| 0:18 | Close side of car, mirror and bodywork visible | Body-mounted side camera looking forward |
| 0:40 | Car receding into snow plume | Rear roadside long-lens shot, let the spray reveal speed |
| 0:59 | Tight profile at roadside | Panning tripod, stable optical focal length and smooth target |
| 1:25 | Front view through nearby snowy branches | Foreground layering with visibility checks; never let scenery obscure the car for long |
| 1:44 | Front three-quarter composition | Telephoto approach, hold through arrival before cutting |
| 2:06 | Rear wide view showing curved wheel tracks | Wide scenic establishing shot on bend |
| 2:25 | Low front three-quarter pass | Low safe roadside shot angled toward exit |
| 2:57 | Rear-side frame and snow spray | Follow-exit frame, preserve visible tyre effects |
| 3:18 | Long-lens head-on on wet dark road | Roadside compression, strong shape and wet contrast |

## Highest-impact differences
1. **Actual geography and authored details**. Official ACR materials describe laser-scanned stages and vehicle CAD/scan capture. Rally World is a procedural reconstruction: scanned PBR alone cannot create the irregular road edge, drainage rut, embankment, camber and natural placement of real roadside assets. Future candidate: one authentic corridor, reconstruction from lawful public elevation/aerial data or user capture, baked meshes and ground masks; preserve route/physics unless deliberate validation.
2. **Surface interaction**. In the supplied stills, exposed dark wheel paths cross white snow; wet road texture, slush banks, visible tyre contact and heavy wake sell the car's weight. Build a small local deformation/mixed snow mask, layered spray/soft particles with velocity direction and weather, and repeatable wheel-contact tests. Geometry and textures should stay local to the road corridor.
3. **Vehicle dynamics**. ACR describes refined AC physics calibrated using real-world data and professional driver feedback, with surface/tyre setup choices. Rally World already has per-car handling, suspension, surface and grip logic. Benchmark actual steering, brake, slip, wheel loads, crest and touchdown instead of changing values by taste. No claim of like-for-like measured physical parity.
4. **Cinematic language**. ACR montage uses telephoto compression, low road-level panning and occasional body-mounted shots. V112 adds original independent camera options, no third-party audiovisual assets. Need event-aware cuts, stable focal length, reliable car visibility and no extra render work during driving.
5. **Sound**. ACR developer reports real recordings across engine/transmission/tyre and cabin/exterior. Rally World has owner-supplied edited engine bands and synthesized responsive layers. Expand only licensed clean on/off-load engine and gravel/snow spray recordings; spatialize exterior replay microphone distance and directional response. Full playback of the reference was unavailable, so this is a documented product difference, not listening judgement.
6. **Art direction and realism**. Scanned backgrounds need distinct local groups, brush, winter branch accumulation, textured signs, gates, fences, crowds and barriers; layout should feel hand-authored. Avoid simply increasing density or global saturation.
7. **Budget**. ACR uses a customized Unreal Engine 5 and lists a discrete 8 GB GPU for minimum/1080p high baseline. Rally World targets integrated GPU WebGL. Prioritize offline bakes, tight LOD corridors, instanced foliage, raster reflections and measured performance. Avoid hardware path tracing, heavy volumetrics and untested passes.

Sources:
- [Official Assetto Corsa Rally project](https://assettocorsa.gg/assetto-corsa-rally/)
- [Official launch technical feature summary](https://assettocorsa.gg/assetto-corsa-rally-early-access-out-now-on-steam/)
- [505 Games announcement](https://505games.com/introducing-assetto-corsa-rally/)
- [Official 0.7 Swedish snow stages and handling update](https://assettocorsa.gg/assetto-corsa-rally-ea-07-out-now/)
- [Steam system requirements](https://store.steampowered.com/app/3917090/Assetto_Corsa_Rally/)
- [EA WRC replay camera tuning](https://www.ea.com/games/ea-sports-wrc/wrc-24/news/patch-231)
