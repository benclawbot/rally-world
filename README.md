# Rally World

![Rally World cinematic hero — photorealistic concept art](docs/hero.jpg)

*Hero illustration is photorealistic concept art; the gameplay and garage images below are actual engine renders.*

**[Play Rally World](https://fir-pass-rally.benclawbot.chatgpt.site/?v=147)** · PC-first, integrated-graphics target; mobile controls supported

Explore a 576 km² open world based on the supplied map's traced road network, or race 80 full-length reconstructed special stages from nine historical WRC rallies, or keep the eight short practice stages. Formerly Fir Pass Rally; the original public URL remains valid.

## V147 · Selectable shared race starts

Three endurance events share starting locations with shorter regional races. Their map pins are now separated visually, with connector lines and a distinct endurance symbol, so either event can be selected independently. Original route coordinates, car behavior and scenery are unchanged. [Release verification](docs/audit-v147/README.md).

## V146 · Ranked graphics roadmap

[Ranked implementation ledger and verification](docs/audit-v146/master-roadmap-ledger.md). Optional desktop effects remain opt-in. Physical integrated-GPU FPS remains unmeasured.

## V139 · Real mountain elevation and leaner snow geometry

17 Monte Carlo and Corsica full stages use measured 30m Copernicus DSM sampled at 35m, retaining the previous 80m visual fallback and original on-road physics. Adaptive straight-span snowbank sampling reduces needless triangles while preserving the actual ploughed shape and contact height. [Source attribution and validation](docs/audit-v139/README.md).

## V138 · Regional identity, ploughed snowbanks and weather material refinements

Mapped regional settlement clusters, vineyard-style plots and olive groves, documented Panzerplatte concrete slab material, consistent shallow Swedish off-road snowbanks and softer vehicle snow/dirty slush. Road geometry and on-road physics remain unchanged. [Audit and actual before/after captures](docs/audit-v138/README.md).

## V137 · Terrain continuity, natural foliage and faster stage preparation

Smoother Open World ridge shading, bounded WRC mountain detail, coherent forest floors, corrected photographic foliage lighting, softer daylight shadows, less mechanical snow verge materials and parallel stage data preparation. Original driving geometry and contact physics are preserved. [Ranked audit and matched before/after evidence](docs/audit-v137/README.md).

## V136 · Geographic scenery, physical rain droplets and wildlife

80 full stages receive ESA WorldCover-derived forest, shrub, farmland, stone and water distributions, region-specific surface detail, restrained rock relief, and coherent wooded patches. The fictional Open World retains its original roads and elevation while adding deterministic forest coverage and sharper selected distant ridges. The cockpit shows moving, refractive windshield droplets and physical wiper clearing, with no airborne rain; exterior rain uses individual moving droplets, not streaks. Wildlife stays opaque nearby and uses corrected natural colours. The detailed tyre/thermal HUD strip is hidden. [Validation and real in-engine rain captures](docs/audit-v136/README.md).

## V135 · Detailed distant terrain and simplified chase HUD

All 80 full stages now use separately loaded 80 m visual elevation grids with wider geographic coverage, stitched 64/128 m distant terrain, natural material patterns and bounded distant tree copses. The chase timer and route progress are at the top, and the long vehicle telemetry strip is hidden. Road/physics data remain unchanged. [Validation and real in-engine comparison](docs/audit-v135/README.md).

## V134 · Wider mobile steering dead zone

Neutral steering expands from ±7.5% to ±20% of horizontal throw. Cubic expo, full lock, throttle/brake and desktop controls remain intact. [Input checks](docs/audit-v134/README.md).

## V133 · More precise touch steering

Larger, inward-positioned mobile joystick with longer horizontal travel and cubic steering response. Throttle/brake, gamepad, keyboard and vehicle physics remain unchanged. [Tests and layout checks](docs/audit-v133/README.md).

## V132 · World Rally: 80 full-length stages

Nine country rallies, 1,463.066 km of source-route geography, individual special-stage selection, recce and a country-rally championship. Each route preserves full archived length and start/finish; minor duplicated trace loops and sharp digitization corners are locally repaired for drivability. Terrain uses 454 real Mapzen regional DEM tiles with 100% sampled coverage, not verified high-resolution LiDAR. Road grades and cross-sections are approximated from the DEM, while regional architecture, foliage and weather are illustrative. The original short stages live under Practice.

The engine loads only the selected compressed route, constructs spatially grouped terrain in a Web Worker, reuses existing PBR materials and authored scenery, culls distant/offscreen pages, and derives co-driver notes. Long-run replay sampling is 30 Hz with explicit event boundaries. [Data, licensing and validation](docs/audit-v132/README.md) · [Route provenance](docs/audit-v132/route-provenance.md).

## V126 · Browser console compatibility

Modern iframe permissions and mobile installation metadata remove redundant browser warnings. The V125 engine is byte-identical apart from the release marker, and the offline shell uses generation-specific cached scripts. [Diagnostic results](docs/audit-v126/README.md).

## V125 · Drive Select

A streamlined main menu with two directly selectable modes, photographic mode plates, garage and collapsible driving setup. Keyboard, touch and controller navigation remain available; the existing game simulation, stages and saved settings are unchanged. [Menu design and validation](docs/audit-v125/README.md).

## V124 · Competition, weather and rendering update

49-item audit across rendering, vehicle dynamics, stage weather, championship/recce, ghosts, endurance and telemetry. Standard handling and budget-friendly graphics remain default; new advanced simulation and experimental render effects are selectable. [Full implementation and measured performance ledger](docs/audit-v124/README.md).

## V123 · Startup compatibility and regression audit

Fixes a dry WRC-stage shader compilation regression caused by a legacy windscreen decorator referring to removed variables. Keeps physical rain, crack optics, handling, assets and saved data unchanged. The release gate captures and actually compiles emitted shaders across graphics profiles instead of accepting mocked compile status. [Audit and verification](docs/audit-v123/README.md).

## V122 · Physical windshield clearing and laminated impact glass

Rain no longer drives an independent bright sweep. Actual blade contact clears rain particles, including endpoint reversals and high-refresh display intervals. Impact fractures are finer, progressively branched and respond to scene lighting with subtle localized refraction. [Native validation and tests](docs/audit-v122/README.md).

## V121 · Grounded vegetation, natural relief and suspension load transfer

Open World adds guarded terrain relief and a layered, climate-lit horizon from the same elevation field without changing roads, lakes or stage handling. Vegetation roots follow the actual streamed terrain and shoulder triangles, including LOD transitions. Foliage receives softer sky bounce and leaf transmission; exterior chassis and wheel travel now respond to measured acceleration/braking, with replay continuity for all seven cars. [Native comparisons and regression results](docs/audit-v121/README.md).

## V120 · Sunny cockpit glass correction

Clear weather no longer produces an artificial wet wiper sweep or water fringe. The windscreen effects use the real precipitation, residual droplets and physical wiper motor phase; wet weather and snow movement remain intact. [Matched native render and state tests](docs/audit-v120/README.md).

## V119 · Source-resolution surfaces and hierarchical forests

Full-resolution licensed 2K road scans replace lower-resolution packed road maps across the eight WRC stages, with higher-resolution ground and near-road charts in Open World. Original-scale UVs, texture mipmaps, vehicle designs, roads, weather and controls stay intact. Larger verified texture maps load per active stage or mode, with a bounded startup phase, local fallback, and explicit low-memory mode. Hierarchical foliage culling is active in both modes; eligible dense far stands use 3D aggregate canopy geometry and projected-size detail selection. The Ultra profile allows additional mature far forest candidates; integrated-friendly profiles retain the guarded original draw range.

[Technical implementation, memory estimates, comparative FPS tests and limitations](docs/audit-v119/README.md). For a local clone, reconstruct the exact material assets with `python tools/world/v66/materials/assemble_asset.py` and `python tools/audit-v119/assemble-full-v119.py`. Full-source textures are default; append `&fullTextures=0` to use the prior selection policy, or `&compactTextures=1` for a more conservative texture budget.

## V118 · Braking and steering response

With Brake Assist on, steering rack response is faster under service braking, high-speed rack travel is modestly increased, and the front ABS controller preserves lateral tyre capacity under combined braking and cornering. Actual tyre grip limits, yaw integration, straight acceleration and braking, and the direct-pressure/handbrake profiles are retained. The change applies to all cars in both modes. [Handling regression evidence](docs/audit-v118/README.md).

## V117 · Persistent fullscreen

A permanent same-origin fullscreen shell remains in place through menu, map, garage, stage, Open World and results navigation. Fullscreen is on by default; an explicit toggle off persists. Browsers still require a genuine gesture for initial fullscreen or recovery after a system exit. [Navigation and offline regression checks](docs/fullscreen-v117.md).

## V116 · Live rain particles and world-scale erosion

- Actual pooled 3D rain particles use droplet-size-dependent terminal velocity, drag and wind/gusts; streaks project their motion relative to the camera. Car-surface runoff persists longer and cockpit droplets respond to wind and acceleration. Puddles get short-lived expanding impact ripples. One existing precipitation draw, no added texture units; local ground-plane recycling and depth occlusion rather than full per-triangle fluid collision.
- Open World now uses a compact offline hydraulic, wind and thermal signed-height bake generated from the actual seeded world. Terrain and streamed worker share identical samples, with exact road, lake and settlement guards. Existing drainage facies enriched with incision and deposition; scenery remains grounded through the same terrain-height function. WRC V114 erosion remains unchanged.
- [Technical audit and actual render comparisons](docs/audit-v116/README.md).

## V115 · Snow settles on the car

Integrated [feature/snow-on-car](https://github.com/benclawbot/rally-world/tree/feature/snow-on-car) into V114. Falling snow accumulates on upward-facing painted bodywork; airflow scours it and engine warmth clears the bonnet. Vargåsen has falling snow and active wipers. Winter wheel impressions retain the existing compacted-snow, slush and ice shading while extending their bounded history to up to 22 seconds. All V114 terrain and finish changes remain. No added render passes or texture units. [Merge audit](docs/audit-v115/README.md).

## V114 · Eroded terrain and flying finish

- Removed all 32 decorative numbered marshal panels and posts; preserved real navigation and pace notes, tape, spectators and shelters. Offset canopy crossing braces to avoid overlapping depth surfaces.
- Offline hydraulic runoff/sediment transport, wind deflation/deposition and thermal erosion for all eight rally stages, applied to the real stage terrain meshes, with terrain-adapted material facies. Road and collision-array geometry stay exact; existing vegetation roots stay seated and Sweet Lamb's LiDAR-derived detail remains. Erosion is baked compactly, not a new per-frame graphics pass.
- At the finish, one stationary trackside pass-by of the actual recorded run, then fade to results. Skippable by keyboard, controller or touch. Original result and full replay preserved.

![Actual native pass-by frames from the finish sequence](docs/audit-v114/finish-pass-by-native.jpg)

[Technical audit and actual comparison images](docs/audit-v114/README.md). No physical integrated GPU FPS claim.

## V113 · Rally road, winter, chassis and sound realism

- More natural gravel/tarmac transitions, irregular drainage and worn shoulders, smoother physical Swedish snowbanks, broken compacted ruts and mixed slush, tyre-velocity aligned powder and wet gravel wakes. Shared changes cover WRC and Open World without a new render pass or textures.
- Individual tyre loads and load-sensitive grip, proper inner/outer wheel speed, damped pitch and roll. Straight acceleration, top speed and braking calibration retained; steering/oversteer controls preserved.
- 32 terrain-adapted WRC marshal/checkpoint pockets with numbered boards, shelters and event furniture, no new textures or collisions on the route.
- Existing authentic recordings retained. Subaru straight-cut synthetic gearbox restored; real shift-window gain, cockpit/exterior acoustic filtering, directional tyre slide/contact sounds.
- Sweet Lamb terrain includes a modest offline **Welsh Government LiDAR-derived relief pilot**, preserving the existing authored road and surrounding 16 m. Not an exact geographically surveyed route. OGL attribution: [terrain data](dist/assets/stage-tour/LIDAR-SOURCES.txt).

![Working stage reference comparison, native engine render](docs/audit-v113/stage-story-before-after-native.jpg)

See [V113 audit](docs/audit-v113/README.md) and [LiDAR study](docs/audit-v113/LIDAR.md). Native renders and automation are software compatibility/functional checks, not a physical integrated-GPU FPS measurement.

## V112 · Rally pace notes and broadcast replay cameras

Original icon-driven rally co-driver HUD and two distinct automatic replay directors (TV Broadcast and Dynamic), including telephoto trackside, low passes, body-mounted views, and deliberate shot continuity. [Native replay and HUD evidence](docs/audit-v112/README.md) · [Comparative reference audit](docs/audit-v112/REFERENCE-AUDIT.md).

## V111 · Integrated-GPU cinematic lighting pass

Calibrated AgX-derived color, exposure and unified depth-aware motion blur; weather-responsive local height fog, shadow filtering, reflections, headlights and tyre spray; WRC local indirect-lighting bake. [Full budget and accepted/rejected techniques](docs/audit-v111/DECISIONS.md) and [native matched screenshots](docs/audit-v111/README.md).

## V110 · Real scanned vegetation and terrain

New CC0 Poly Haven pine/fir foliage materials and artist-made fern geometry, optimized for the same rendering budget. Scanned ground surfaces add natural variation to forest and rock terrain. [Matched native gameplay comparisons and audit](docs/audit-v110/README.md).

## V109 · Toyota Supra DEKZTRAX #34

Open World now includes TRINIKZ’s authentic gray widebody Supra, retaining its source decals, signature wing, staggered animated wheels, custom LEDs and original texture charts. Choose it on the map or in the garage. [Native gameplay capture, attribution (CC BY-NC 4.0 noncommercial only), and validation](docs/audit-v109/README.md).

## V108 · Visibility, batching and frame-stability improvements

[Conservative visibility and batching audit](docs/audit-v108/README.md) preserves the shipped visual quality and reduces redundant visibility scanning.

## V107 · WebGL startup fix

The renderer now fits within 32 texture units in both WRC Stages and Open World. Foliage and cockpit materials share two units across separate drawing passes. This fixes the 61% loading failure on affected GPUs without changing graphics preferences or saved times.

## V106 · Clean driving HUD

The temporary FPS metrics overlay is hidden by default in all driving views. Adaptive graphics and the optional PC benchmark are unchanged. Use `?fps=1` only when deliberately troubleshooting.

## V104 · Erosion-derived terrain geology

One million offline hydraulic droplets, coherent runoff/deposition material masks and slope-aware scanned mineral detail in Open World (Auto/Medium and Ultra) plus WRC steep-bank projection. No extra draw pass, texture fetch, collision or road changes. [Visual report and matched native frames](docs/audit-v104/README.md).

## V103 · Mobile analogue driving

Mobile driving has one left analogue joystick (up: throttle, down: brake/reverse, left/right: steer) and one right hold-to-handbrake button. Steering uses a progressive curve and neutral dead zone; both pointers can be held independently. Automatic gearing is used for touch without overwriting the saved desktop/manual setting. Physical keyboard and gamepad mappings are unchanged.

[Mobile input tests and design notes](docs/audit-v103/README.md).

## V102 · Rainline-inspired road and frame pacing

Retained puddles and local tyre wakes, projected asphalt-repair filtering, a gain-aware desktop Auto quality controller, and less repeated settled-world scheduler work. Original geometry, cars and handling remain intact. [Reproduction and verification](docs/audit-v102/README.md). The native tests use software WebGL; physical-PC frame pacing remains to be verified.

## V101 · Working garage previews on Low

The Subaru, Audi and Toyota now appear on the showroom turntable when Graphics is set to Low. The showroom verifies the exact livery it loads instead of comparing the smaller texture to the full-resolution one. Fitting a car, driving, and the cars’ original artwork are unchanged. [Reproduction and verification](docs/audit-v101/README.md).

## V100 · Room for future content, same game

The public archive is **15.47% smaller** and now has 42.05 MB (15.66%) of deployment headroom. All retained gameplay assets and runtime URLs are byte-identical; the full source and authoring files remain intact. No visual or gameplay changes, and no claimed FPS gain. [Pinned packaging audit and reproduction](docs/audit-v100/README.md).

## V99 · No phantom shifts when scrubbing a replay

Skipping from sixth to second on the replay timeline now sounds like a cut, not three seconds of driving squeezed into a gear change. Seeking, muting, and resuming no longer manufacture a gearbox clunk, turbo lift, or collision. Real shifts and impacts still trigger, and uninterrupted engine sound is unchanged. [Tests and scope](docs/audit-v99/README.md).

## V98 · Lighter road loading without cutting the view

Open World workers now send road surfaces in the format the graphics card uses. The same 953 tiles around the starting car take 38% fewer worker-buffer bytes, including all roads behind you. Road geometry, camera reach and surface detail are unchanged. This is a startup and streaming optimization, not a claimed increase in driving FPS.

[Exact measurements, precision checks and limitations](docs/audit-v98/README.md).

## V97 · Ready terrain no longer waits for a slow tile

Open World now installs the next finished terrain tile while the other workers keep building. The full surroundings still load before play, including roads behind the car for an immediate camera change. The number of workers, drawing distance, artwork, collision geometry and driving physics are unchanged. This improves the startup schedule, not the game's graphics or its sustained frame rate.

[What was measured, verified and deliberately left unchanged](docs/audit-v97/README.md).

## V96 · A loading screen that waits for the road

The progress bar now reports actual vehicle-model bytes, finished asset jobs and nearby terrain work. You can cancel a slow load or retry a failed one. The bar reaches 100% only after the selected scene has drawn a complete frame and is ready to use. On the full desktop world, the twelve lake meshes now come from checked precomputed geometry rather than being silently rebuilt at every launch.

[What changed, how to reproduce it, and measurement limits](docs/audit-v96/README.md).

## V95 — Keep your drive after a graphics interruption

If the graphics device resets, the drive pauses while Rally World rebuilds the scene. The car, weather, event progress and recorded replay stay in this tab. An interrupted timed run can continue as practice or restart as a fresh ranked attempt. Existing personal bests are not changed by an interrupted run. Closing the tab or choosing to reload is different: that discards the in-memory drive.

[Recovery details, checks and limits](docs/audit-v95/README.md).

## V94 — Natural Voicebox co-driver

- User-selected British neural preset Lewis (Kokoro via the official Voicebox backend), replacing the earlier robotic Flite voice. 60 locally generated original phrases at natural 1x, 138 original stage pace-note positions/meanings/captions retained.
- Gentle rally-intercom EQ and dynamics; no arbitrary real speaker cloning, cloud requests, subscription, or new music. Existing scheduling uses actual clip durations, same voice volume and enabled settings.
- New content-addressed 357 KB voice atlas; the previous voice file remains for outstanding immutable-version clients but the new runtime and WRC manifest only reference the new voice.

[Voice source, provenance and proof](docs/audit-v94/README.md).

## V93 — Cinematic tornado and original WRC co-driver

- Larger dark graphite tornado funnel, rotating coherent condensation and wide dust skirt blend naturally into a broad storm canopy. Warm sunset backlighting and darker overcast storm sky; explicit tornado preview opens on an actual tarmac road with a clear view of the storm.
- Uses the existing bounded depth-aware weather pass; normal weather, physical storm trajectory, and warm sandstorm treatment retained. Actual in-game captures, not generated concept art. [Drive tornado preview](https://fir-pass-rally.benclawbot.chatgpt.site/?mode=world&extremeV81=1&storm=tornado&view=chase).
- Includes V92 original co-driver feature below, fully tested in the final V92 integration before the storm-only patch.

![Actual V93 storm preview](docs/audit-v93/tornado-close-road-optical-close-road-0000.jpg)

[Storm implementation and measured evidence](docs/audit-v93/README.md).

## V92 — Original spoken WRC co-driver

- 138 speed-timed geometry-derived pace notes for all eight stages, using 60 original spoken phrases; captions, independent voice volume and enabled toggle. Tight bends, crests, jumps, ice, water and surface changes take priority where supported by actual game geometry.
- Pause, seek, replay, recovery and finish use correct note lifecycle. Voice smoothly ducks engine audio, not menu music. WRC-only voice asset ~329 KB; offline support; Open World remains voice-free.
- Original offline synthetic voice; explicit captions still work with voice disabled or unsupported audio decode. No copied rally recordings or music.

[Implementation and proof](docs/audit-v92/README.md).

## V91 — Connected Open World roads

- 107 new drivable links, adding 108.87 km of roads to the original Open World. The physical network has 684 edges and 488 junction nodes, covering 537.06 km, with zero degree-one road ends and one connected component.
- Corrected three previously disconnected at-grade crossings. New links follow terrain contours and use real turning/grade/shoulder geometry, not decorative map lines.
- The eight original regional race routes and grids, all original authored road geometry and the 12 lake outlines remain exact. Navigation, traffic and terrain generation share the new physical graph; the atlas reflects it directly.

[Road network implementation and test evidence](docs/audit-v91/README.md).

## V90 — Four-wheel surface traction and chassis calibration

- Material contact sampled at all four actual tyre positions, allowing mixed grip when one side crosses tarmac, gravel, snow or ice. Braking and cornering forces follow local grip and tyre capacities.
- Per-car wheelbase, track, mass distribution and inertia; smoothly weighted pavement influence instead of an Open World default-stage bias. Preserved approved gear ratios, speed envelopes and car models.
- Verified 2,240 actual material samples, mirrored split-braking behavior, 86,400 synthetic combined-force checks, six-car profiles, all eight WRC stages and regional trial lifecycle.

[Chassis source and exact rebased test evidence](docs/audit-v90/README.md).

## V89 — World Atlas and PC benchmark

- 4.6K aerial-style map based on the actual terrain and lake boundaries; distinguish road surfaces, region labels and all eight race locations. Separate Free Drive and Regional Races panels, controller navigation, large click targets, zoom, and clear launch actions.
- All 562 roads, 476 junction nodes, 12 lakes, 11 regions, eight race routes and world coordinates unchanged. Larger atlas loads only when the map opens.
- Loading bar reflects completed asset and preparation steps, stays monotonic and reaches 100% only when ready.
- Optional two-minute local PC benchmark (Graphics menu or `?benchmark=1`) records frame times, sustained stutters, settings and graphics adapter for download. This does not claim a physical-PC FPS result.

![Actual V89 World Atlas race selection](docs/audit-v89/after-1920x1080-race.jpg)

[Implementation and proof](docs/audit-v89/README.md).

## V88 — Race integrity, audio and optical fixes

- Separate clean/recovery-assisted WRC records per car and class, preserve historical records. Flying finish records actual crossing speed/replay; Finnish crest advance caution and safe-line guidance without auto-steering.
- Normal rain and snow now receive real headlight scattering, smooth near-field road beams, narrow blended distant tree angles and calibrated MSAA policy on modern integrated GPUs (Auto/High optics unchanged).
- Replay camera-correct sound, seven-gear native shift cue, actual impact event metadata on replay, bounded WAV loading/cache, lazy menu soundtrack.
- Three independently tested patches merged; all original geometry/asset files unchanged, V87 eight regional races retained.

![Native matched V88 headlight edge](docs/audit-v88/V88-headlight-before-after.jpg)

[Implementation and verified evidence](docs/audit-v88/README.md).

## V87 — Regional races and five-level head-to-head

- Eight selectable Open World challenges on existing roads: 18.785 km of staged routes, including Copper Creek's 176 m climb.
- Choose Solo or Head-to-Head, select opponent difficulty, start from a shared grid after a 3-second countdown, follow route and checkpoint directions on the minimap, finish/retry/leave. World stays resident on event switches.
- Fair event records separated by car/conditions/rules; recoveries, swaps and lost simulation time cannot qualify. Closed courses restore traffic upon return to free roam. No online multiplayer or new assets.

![Actual map with eight selected challenge markers](docs/races-v87/map-to-duel-map.png)

[Event details and evidence](docs/races-v87/README.md) · [V86 audit roadmap](docs/races-v87/audit-roadmap.csv)

## V86 — Living exterior rain

- Six model-specific drainage profiles derived from the original car meshes. Persistent droplets coalesce, linger at sills, leave thin trails and drain. Airflow carries them rearward at speed; gravity, cornering and braking affect runoff. Fine pinned beads are shaded as water lenses, not luminous dots.
- Bounded 24 Hz water update, shared persistent texture, no additional scenery or car draws. The existing interiors, car geometry and weather systems are retained.
- Genuine matched 1080p game frames, original native rain clips and signed direction checks. Software QA is not a physical-PC FPS claim. A [legacy A/B option](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=sweet-lamb&start=1&bodyRain=legacy) is available.

![Actual parked rain comparison](docs/rain-v86/parked-water-comparison.jpg)

[Reproducible implementation and technical limits](tools/rain-v86/README.md) · [Validation](docs/rain-v86/README.md)

## V85 — Full-game audit upgrades (V83–V85 consolidated)

- **Correctness:** Fixed-step physics with an honest race clock at low frame rates, separate legacy PBs, continuous brake/steering response, model-sized and height-aware contacts, rear-wheel-drive street-car behavior.
- **Frame pacing:** Resident scenery no longer stops whole frames when an optional decor tile is late; cached foliage work and driver-view warm-up; wet glass avoids blocking replay/camera transitions.
- **Open World:** Exact map selection with optional road snap, safe water and remote recovery, continuous biome grip, globally consistent terrain normals, updated traffic intersection reservations, rebaked lake surfaces and a verified content-addressed geometry worker.
- **Weather and art:** Wiper phase shared by model and water simulation; wind and night audio follow conditions, deterministic storm field and headlight scattering. Richer close terrain on desktop Auto/High, wet optics, high-precision horizon, natural ground cover, non-repetitive road wear, readable GR cockpit.
- **UI/release:** Gamepad map action access, correct stage/garage launch and URL settings, scoped startup recovery, complete offline bundles and automated acceptance workflow.

![Corrected actual in-game Subaru on flat wet road](docs/audit-v85/v85-level-wet.webp)

![Corrected actual in-game Ferrari on flat canyon road](docs/audit-v85/v85-level-canyon.webp)

These captures recompute wheel contact after positioning the test vehicle; the historical comparison image retained an unrelated starting slope and is not evidence of vehicle banking.

[Implementation and verification results](docs/audit-v85/README.md). Native software renderer, deterministic controls and mock-GL diagnostics are separate; physical PC 60 FPS and controller feel remain to be checked. No map-scale or source-car model substitution.

## V82 — ProcThreeTree regional vegetation

Twenty regional plant models are generated from the pinned MIT-licensed [ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree) tool: detailed branching conifers, birches, oaks, olives, stone pines, ferns, grasses and climate-specific shrubs. Source-derived localized needle sprigs, bark, cutout atlases and compact near/mid/distant levels improve variety and foliage structure. Sparse and dense regional profiles follow the existing world and stage geography. The new art is enabled by default; [legacy vegetation fallback](https://fir-pass-rally.benclawbot.chatgpt.site/?procTrees=0) remains available.

![Actual in-engine Open World and Finland comparisons](docs/vegetation-v82/warm-before-after.jpg)

![Actual in-engine Sardinia and Sweden comparisons](docs/vegetation-v82/seasonal-before-after.jpg)

Native software-rendering comparisons (same cameras): Open World median 56.11 → 52.72 ms and P95 69.83 → 59.17 ms (18 measured frames); Finland median 63.84 → 59.38 ms (6 frames). These are not physical PC FPS measurements. Thin ground cover and canopy transitions still have visible game-rendering limitations. [Implementation, source notices and tests](docs/vegetation-v82/README.md). [World-generation skill](skills/world-generation/SKILL.md).

## V81 — Optional extreme-weather preview

Try the two live scenarios: **[Tornado](https://fir-pass-rally.benclawbot.chatgpt.site/?mode=world&extremeV81=1&storm=tornado&view=roof)** · **[Sandstorm](https://fir-pass-rally.benclawbot.chatgpt.site/?mode=world&extremeV81=1&storm=haboob&view=roof)**.

This is a controlled Open World preview: a layered, asymmetric storm canopy and rotating tapered funnel; a turbulent rolling haboob front, ground saltation and suspended dust. The rain/snow system and original blue paint remain unchanged; warm amber car reflections are restored during the sandstorm. Both start at a tested scene with advancing simulation time. The regular game retains V80 weather, and WRC stages are unchanged.

![Actual matched extreme-weather gameplay comparison](docs/extreme-weather-v81/storm-comparison.jpg)

[Design, screenshots, test results and reproducible implementation](docs/extreme-weather-v81/README.md). Physically inspired procedural simulation, not full computational fluid dynamics. Physical PC FPS remains unverified.

## V80 — Moving vehicle collisions

Open World car-to-car contacts use swept oriented collision geometry and finite-mass impulses. Both vehicles exchange momentum, and off-centre impacts generate yaw. Gentle sideswipes no longer stop the player, equal-speed/separating overlaps correct position without braking, and impacted traffic returns safely to its lane. The existing true high-energy Full damage path still produces a wreck and safe recovery; WRC and static roadside physics are preserved.

![Actual rear-end collision sequence](docs/traffic-contact-v80/rear-end-before-after.jpg)

[Collision design, independent tests and in-engine evidence](docs/traffic-contact-v80/README.md).

## V79 — Night traffic and vehicle headlights

All six player vehicles and the current NPC traffic models use their original optical surfaces for visible lamps. Headlight intensity follows the existing dusk/night/weather state; nearby traffic projects dipped light onto the actual road with a two-car illumination budget. Tail/running and brake lights remain distinct. Daylight renders are unchanged in matched native QA.

![Six actual model headlights](docs/lamps-v79/six-car-front-proof.jpg)

[Source optical audit, road light comparisons and native results](docs/lamps-v79/README.md).

## V78 — Weather in motion

- Thin gravity- and airflow-driven water rivulets on the car, rather than repeated white dots.
- Real world-space rainfall and snow; changing speed and direction affect their visible trajectories. Fine tyre projections travel with ambient wind, grip, throttle and slip.
- Windscreen runoff responds to forward/reverse motion and side-slip, keeping the physical wiper and V77 glass damage.
- Corrected an inherited wet-weather damage shader fallback.

[Weather design, before/after in-engine captures and tests](docs/weather-v78/README.md). Physical PC FPS remains to be measured.

## V77 — Full damage and severe wreck hardware test

- Three selectable damage modes: **Off**, **Surface** (cosmetic), and **Full** (progressive real mechanical effects). Existing physics is identical when healthy, Off or cosmetic; Full damage degrades torque, grip, steering and wheel response. Damage locks for timed events.
- All six original player vehicles have calibrated catastrophic body packs. A genuine severe collision can visibly shorten and crumple an end panel, buckle the hood/trunk, crush a side and fracture optics. Windshield stress-fracture appearance remains anchored to the interior glass, leaving the road sightline clear.
- Full-mode wrecks cause DNF with no personal best in WRC; separate completed Full PBs. In free roam a wreck repairs at a checked clear road pose after three seconds of simulation, without reloading the world. Replay remembers persistent damage and restores it on both-way seek.
- Smoke from damaged engine and bounded, short-lived contact sparks/fragments in Full; no healthy particle draws. All six wreck meshes validated offline; selected model's compressed sidecar is checked/loaded during preparation, never rebuilt at impact. Missing/corrupt sidecars safely retain V76 deformation.
- **Prototype limitations:** no live soft-body physics, actual detachable bumper/part collision physics, NPC vehicle deformation, or visual wheel loss. Final interleaved software benchmark: +2.06 ms average (+4.38% while fully wrecked with smoke); physical Windows integrated-GPU FPS is still a hardware-test gate. See [V77 QA, performance and known limitations](docs/damage-v77/README.md).

## V76 — Surface damage hardware test (all six vehicles)

- Body dents, localized paint abrasion, and cosmetic lens fractures accumulate in genuine contacts, using existing geometry, original wheel roles, paint and controlled GPU deformation. No new car mesh, per-impact mesh upload or handling change. Choose **Damage: Surface / Off** from the menu; Open World toggles repair the current damage state in-place, and WRC choices take effect on the next run.
- Actual pre-response contact telemetry uses closing speed along the contact normal, vehicle profile and a bounded per-object impact episode. Real and relative traffic collisions plus hard landings are tracked without modifying the established physics. Six car profiles and four rally chassis × eight stages × three update rates were tested.
- Subaru A/B on native software GLES, final visible material variant: same-context 192 Off / 192 damaged frames, mean 44.62 → 45.73 ms (+1.11 ms, 2.49%). Geometry, render submissions, and upload bytes matched. A physical Windows GPU benchmark is still required. See [damage QA and limitations](docs/damage-v76/README.md).
- This is the first cosmetic release: Full mechanical failures, detached parts, localized windshield cracks, cockpit damage rendering and time-indexed replay damage are not yet implemented. The clean original cockpit and replay remain available.

## V75 — PC frame stability and car upgrades

- Background world geometry and feature generation, atomic streaming uploads, and conservative stale-job revalidation. Desktop frame pacing diagnostics report 1% lows and P95/P99 in addition to average FPS.
- Desktop Auto starts at the existing resolution and scales toward native resolution only after sustained headroom. The game retains the user's selected quality policy and scene detail.
- Resident car switching in Open World, preserving location, route, time, weather and traffic. BMW and LaFerrari offer a functional shared rally cockpit, not an OEM recreation.
- Model-specific acceleration, gearing and top-speed envelopes replace the universal 200 km/h clamp; the six tested flat-road results are 231.1 (Subaru), 226.0 (Audi proxy), 201.1 (Toyota), 204.7 (Hyundai estimate), 250.0 (BMW stock limiter) and 349.7 km/h (LaFerrari). [Vehicle references and test scope](docs/vehicle-speed-references.md).
- [Performance and verification](docs/world/pc-performance/README.md).
- [Next-phase roadmap and staged trial/visual prototypes](docs/roadmap-v76/README.md) (not activated in V75).

### Reusable game-development skills

| Skill | Purpose |
|---|---|
| [Game performance](skills/game-performance/SKILL.md) | Frame-time profiling, render budgets, buffering and evidence-based optimization |
| [World generation](skills/world-generation/SKILL.md) | Routes, biomes, surfaces, terrain, waterways and grounded deterministic assets |
| [Lighting and rendering](skills/lighting-rendering/SKILL.md) | PBR, HDR lighting, photographic materials, optics, LOD, reflections and visual QA |
| [Vehicle dynamics](skills/vehicle-dynamics/SKILL.md) | Engine, gearing, steering, braking, grip, suspension and launch calibration |
| [Sound design](skills/game-sound-design/SKILL.md) | RPM-driven engines, gear changes, ambience, surface audio and effects |
| [Controllers and haptics](skills/controller-haptics/SKILL.md) | Standard mappings, deadzones, cameras, vibration and verification |

## V74 driving and cockpit update

Use **Auto** for adaptive resolution and reduced reflection work. In **Driver** or **Behind**, open the four-arrow camera control and adjust **Seat height**. The two views save their own heights. The lowest positions move the rear camera clear of the harness when necessary. The interior mirror is gone and both doors have inner panels.

Rain builds on the paint and changes reflections across the asphalt. The sky, spray, rain and snow ease through changes in conditions. Traffic follows curved paths through junctions and slows for tighter turns.

![Lowered behind-driver view in Vargåsen](docs/v74-cabin.jpg)
![Rain on the car and asphalt in Pinehaven](docs/v74-rain.jpg)

The static entry in `dist/index.html` uses a SHA-256 fingerprint of `dist/rally.js`. Terrain lighting combines a 128 m baked visibility and single-bounce field with filtered scene probes. Auto spreads tile uploads and reflection captures across frames. Integrated Intel graphics use cheaper optical effects and batched terrain even with manual quality presets. Under prolonged overload manual presets can also reduce antialiasing and internal resolution.

Run these checks from the repository root with Node.

```sh
node tools/test_pwa.cjs
node tools/test_stage_entry.cjs --direct-stage
node tools/test_interior_camera_v74.cjs
node tools/test_traffic_turns_v74.cjs
node tools/world/bake-light-v74.cjs
```

## V70 • Greenvale, GPS and sound

Open the [Greenvale Sprint](https://fir-pass-rally.benclawbot.chatgpt.site/?v=70&mode=world&event=greenvale&view=chase&car=bmw&graphics=auto&start=1). Press N or click the minimap to plan a trip. Choose A and B, then Start route. Reset and Free drive leave the timed event.

- Lake bank geometry now merges beneath both terrain detail grids.
- Adaptive graphics, sharper Low, simpler terrain shading and a lower chase camera.
- Rotating minimap, fastest estimated road route, turn guidance and chase tachometer.
- Six RPM-driven engine profiles and surface, weather, jump, landing and collision audio.
- Timed 1.54 km sprint, ten gates and personal bests.

![Chase view](docs/world/v70/moving.jpg)

![GPS route planner](docs/world/v70/planned.jpg)

Matched Chrome hardware tests on Intel Iris Xe at a 2560 × 1600 viewport recorded stationary Greenvale Auto at 60 FPS (previously 6.7), Low at 60.2 FPS (previously 23.3), moving Auto at 49.8 FPS and native High at 18.5 FPS. These are short warmed samples. See [geometry and routing results](docs/world/v70/verified.log).

## V69: Graphics presets and mobile performance

Choose Auto, Low, Medium, High or Ultra from Graphics in the main menu or while paused. Auto targets 30 FPS on phones and 60 FPS on desktop, lowering render resolution under sustained pressure (including the severe frame times previously ignored). Low uses optimized distant geometry, simpler optics and a memory-saving texture tier; High/Ultra retain source texture detail. Exact selected-roof frustum culling preserves the original BMW shape.

![Native software graphics comparison](docs/world/v69/mobile-graphics-comparison.jpg)

[Mobile performance verification](docs/world/v69/release-audit.md) · [Direct Auto hardware test](https://fir-pass-rally.benclawbot.chatgpt.site/?v=69&mode=world&car=bmw&view=roof&graphics=auto&x=-3778&z=89&start=1). Matched software replay average of two median frame times: 99.14→43.36ms. Physical Android FPS remains to be measured.

## V68: Original BMW source shape, grille and glass

The BMW now uses original Blender source geometry and transparent windows with a real interior, rather than the simplified traffic silhouette. Its full playable source model retains all 334,322 triangles; the desktop 241,730-triangle close model is budgeted against the existing traffic ceiling and appears before it becomes visually large.

![BMW full source vs native game](docs/world/v68/bmw-original-vs-game.jpg)

![Selected BMW in actual Open World gameplay](docs/world/v68/bmw-playable-native.png)

[Moving native proof](docs/world/v68/bmw-moving-proof.jpg) · [V68 verification and limitations](docs/world/v68/release-audit.md)

## V67: Source-faithful cars and Open World car selection

Corrected traffic seams at large world coordinates and aligned wheels to the actual road. The Ferrari retains original styling and uses a budgeted 84k close-up mesh on desktop and the corrected lightweight mesh on mobile; the BMW source livery and body geometry are preserved. All four rally cars have corrected wheel optics. Choose any of the six cars directly on the Open World map before driving.

![Native Ferrari moving-camera detail transition](docs/world/v67/moving-LOD-proof.jpg)

[BMW source comparison](docs/world/v67/bmw-source-comparison.jpg) · [Ferrari source comparison](docs/world/v67/ferrari-source-comparison.jpg) · [Rally wheel optics](docs/world/v67/rally-wheel-comparison.jpg) · [V67 validation](docs/world/v67/release-audit.md)

## V66: Photographic landscapes, restored traffic and exact visibility

New CC0 photographic foliage and terrain surfaces, terrain landforms, true source BMW/Ferrari near-traffic details, and local baked vehicle occlusion. Open World hidden-landscape culling preserves visible geometry and the full default horizon. Both modes skip mathematically unused reflection samples. All eight WRC stages and eleven Open World regional driving checks passed with unchanged tested behavior.

[WRC before/after](docs/world/v66/wrc-comparison.jpg) · [Open World before/after](docs/world/v66/open-world-comparison.jpg) · [Technical evaluation](docs/world/v66/next-visibility-and-gpu.md)

For a local checkout, run `python tools/world/v66/materials/assemble_asset.py` once to recreate the exact large terrain texture from its verified source chunks. The published Site already contains the full texture.

[Hardware FPS diagnostics](https://fir-pass-rally.benclawbot.chatgpt.site/?v=66&perf=1). The matched 1280×720 HDR 4× software render benchmark improved median frame time by 11.9%; physical Intel Iris Xe FPS remains to be measured. No claim of achieving 30 FPS yet.

## V65: Natural landscapes and clean car rendering

The landscape update applies to both Open World and the eight WRC stages: permanent biome-aware woodlands and open glades, locally appropriate vegetation, 17 optimized original tree families, topographic terrain masks, representative geological rocks and fallen wood, and regional architecture for existing Open World house plots. The new vehicle shader removes false triangular panel artifacts while retaining true reflections, livery and multisample anti-aliasing. WRC paths, landmarks, weather and handling are preserved; two stages have more organic rock meshes.

![Native V65 WRC stage gallery](docs/world/v65/wrc-stage-gallery.jpg)

![Native V65 Open World regional gallery](docs/world/v65/open-world-gallery.jpg)

[Release verification and performance evidence](docs/world/v65/release-audit.md) · [Next improvements](docs/world/v65/roadmap.md).

## V64: Open World performance

Same visible scenery, texture resolution, lighting and vehicle detail. Exact spatial queries and indexed terrain, conservative foliage preparation, visibility buckets, bounded reflection updates, and parallel world geometry generation reduce redundant work and loading stalls. The boot screen now reports completed terrain/road tiles rather than a simulated percentage. WRC stage gameplay and render commands were unchanged in V64.

[Performance audit and reproducible comparisons](docs/world/v64/performance-audit.md) · [Open local diagnostics](https://fir-pass-rally.benclawbot.chatgpt.site/?v=65&mode=world&perf=1). Physical-device 60 FPS remains to be measured; the diagnostics are opt-in and send no telemetry.

## Two ways to drive

- **Open World:** click or tap anywhere on the zoomable map to spawn. Drive freely through eleven named regions, twelve individually shaped lakes, mountains, forests, farmland, dunes and red-rock canyons. The traced route network has 562 sections and roughly 428 km of smoothed roads, with 313 rounded junctions and up to 13.2 m of paved width. The original 476 junction/control locations are retained; rounding removes small raster-trace zigzags and shortens the measured length. Measured terrain relief exceeds 1,000 metres.
- **WRC Stages:** eight existing timed stages, personal bests and cinematic replays. Existing cars, controls and weather remain unchanged.

![Actual map generated from the playable geography](docs/world-map.jpg)

Open World has an accelerated solar cycle: **one hour of active gameplay = one full day**, with moving sunlight/shadows, blue sky, clouds, fog, rain, snow, sunrise, sunset, blue hour and night headlights. Wet and snowy conditions alter tyre response. Rare tornadoes and sandstorms introduce spatially varying wind and visibility. Severe-weather physics are a bounded game simulation rather than computational fluid dynamics or building destruction.

Open World also includes road-going BMW M4 F82 and LaFerrari concept player models (exterior chase and roof views; no fabricated source cockpit), plus two-way NPC traffic using those same two higher-detail street models with varied paint, following connected road edges, yielding at junctions and slowing for nearby vehicles. The simplified generic vehicles were removed from the active fleet. Licensed source adaptations are documented in [traffic credits](dist/assets/world-traffic/CREDITS.md). The two supplied models without redistribution information are not included in the public build.

The world streams terrain geometry around the player and reuses original regional houses and botanical assets. Six new original desert house models and six desert scenery assets are included. [Road geometry and elevation tests](docs/world/geography-v62.md) · [Desert assets](tools/stages/world-assets/README.md).



## Choose your car

![Current race meshes in the updated rotating garage](docs/v54-qa/garage-fleet.jpg)

Open **Cars** from the stage preview, pause menu or finish screen. Drag the 3D model, use the right stick or turn on automatic rotation. Changing cars restarts the stage in chase view. The browser remembers your pick.

Select a screenshot to drive that car and stage.

| Toyota GR Yaris Rally1 | Hyundai i20 WRC |
|---|---|
| [![Toyota at Monte Lerno](docs/gr.jpg)](https://fir-pass-rally.benclawbot.chatgpt.site/?car=gr&stage=monte-lerno&view=chase) | [![Hyundai on snow at Vargåsen](docs/i20.jpg)](https://fir-pass-rally.benclawbot.chatgpt.site/?car=i20&stage=vargasen&view=chase) |
| Monte Lerno · Strong acceleration and extra grip | Vargåsen · Quick turn-in and gentler acceleration |

| Audi A3 Sportback · Pegasus 3 | Subaru Impreza 22B STi |
|---|---|
| [![Audi at Fafe](docs/a3.jpg)](https://fir-pass-rally.benclawbot.chatgpt.site/?car=a3&stage=fafe&view=chase) | [![Subaru Impreza 22B STi at Ouninpohja](docs/works.jpg)](https://fir-pass-rally.benclawbot.chatgpt.site/?car=works&stage=ouninpohja&view=chase) |
| Fafe · Steady at speed with slower rotation | Ouninpohja · Balanced steering and grip |

The handling presets are tuned for gameplay. The Audi setup is fictional.

### V63 · Natural worlds and lighting

- Twelve continuous organic shorelines, sandy and rocky beaches, physically layered water and weather-dependent planar scene reflections. The map and road graph remain unchanged.
- Scanned PBR ground materials combine grass, humus, exposed stone, dunes, snow and weathering; extra CC0 Poly Haven scans are applied to suitable terrain in both modes, and real relief/roughness adds age to stone and plaster buildings. [Material sources and reproducibility](docs/world/v63/polyhaven-v63.md).
- Real HDR sky captures span clear, cumulus, overcast, sunset and night; weather changes the sunlight, soft shadows and atmosphere. World-only vehicle reflections, clearcoat, optical motion blur and self-shadow correction.
- Layered WRC foliage and instanced, deterministic ground plants improve forests and roadside landscape. More natural spectator variations retain the existing stage geometry and draw count.
- [Visual driving audit and limitations](docs/world/v63/drive-audit.md). Every open-world road section receives a systematic geometry/camera check; actual continuous test drives are reported separately. Software GPU captures are not physical device FPS or a claim of commercial-game graphical parity.

**V63 native in-game images** (actual running renderer, not promotional art). [All-region audit and before/after fixes](docs/world/v63/drive-audit.md).

| Pine Lake | Glacier Tarn |
|---|---|
| ![Shoreline and reflections](docs/world/v63/lake-shore-reflection-native.png) | ![Snowy lake](docs/world/v63/lake-glacier-native.png) |
| Forest traffic | Longwater |
| ![Improved forest](docs/world/v63/native-polyhaven-forest.png) | ![Water and mountains](docs/world/v63/lake-longwater-native.png) |

### V62 · The roads and the world

- Smooth continuous centerlines, wider major roads, 313 rounded intersections and shared contact surfaces. Original topology, region and lake counts retained. [Measured changes](docs/world/geography-v62.md).
- Biome-specific terrain relief from actual geometry: eroded alpine ridges, striated canyons, varied dunes and forests. Scan-based material treatment, finer road detail and natural shoulder blending, with additional natural roadside plants and loose stones; 71 new road-facing placements of original detailed regional house models. Nine original roadside assets add village shelters, wayfinding, markets, sheds, mailboxes, benches, drains, stone walls and crates.
- Roads of different materials crossfade through shared physical weights, including smooth road feel, grip and markings.
- Road infrastructure includes solid, terrain-aligned steel guardrails on selected paved corridors and utility poles with suspended cables; open verges remain freely driveable.
- Active traffic is restricted to the higher-detail BMW/Ferrari meshes, with seven stable paint variations per model and distance-adaptive geometry. Road-arc following and junction reservations improve traffic separation; lower-detail generic vehicles are removed.
- [Current active licensed fleet](docs/world/traffic-v62-qa/active-licensed-fleet-native.jpg).
- [Visual target and acceptance criteria](docs/world/visual-target-v62.md), [continuous shoulder and wheel-contact tests](docs/world/v62/shoulder-continuity.md), and [render validation](docs/world/v62/render-quality.md). Commercial game fidelity remains a target, not a claim of feature or graphics parity.

**V62 actual native in-game captures** (test traffic seeded on actual road lanes; not promotional art).

| Forest road and traffic | Village street and driveways |
|---|---|
| ![Rally World forest](docs/world/v62/native-final-traffic-forest.png) | ![Rally World village](docs/world/v62/native-final-traffic-village.png) |

![Yaris wheel-contact continuity](docs/world/v62/native-yaris-shoulder-continuity.png)

[Gravel-to-paved transition](docs/world/v62/native-gravel-to-paved.png) · [Refined original prop model sheet](docs/world/v62/roadside-props-refined-final.jpg) (standalone Blender geometry/material preview, not a gameplay screenshot).

### V61 · Rally World Open World

- Reference-derived routes, a 32 × 18 km map, named regions, terrain elevation and twelve lakes.
- Free-drive physics reuses the existing 120 Hz chassis solver without locking the vehicle to a stage route, plus exact map spawning, open-world collisions and terrain-aligned suspension.
- New dynamic weather, severe storm fields, time-of-day display and a zoomable atlas. Timed stages retain their authored weather and race mechanics.
- 288,000 exact V60/V61 timed-stage state comparisons across four vehicles and eight stages.

### V60 · Panzerplatte continuous tarmac

- Replace the slab grid with worn asphalt, dark gray aggregate, and subtle irregular resurfacing. Remove the simulated periodic joint impacts while preserving actual road relief, traction zones, and roadside hinkelsteins.
- Updated the roadbook photo and route map to reflect the user-requested asphalt interpretation. [Native roof-camera screenshot](docs/v60-qa/panzerplatte-roof.jpg).

### V59 · Live dashboard stopwatch

- The auxiliary blue instrument now displays the real stage clock in MM:SS.hh, matching HUD timing, pausing and resetting with the race, and following recorded time during replay. Six physical seven-segment digits render in all four cockpits.
- [Actual cockpit render at 01:12.34](docs/v59-qa/audi-stage-timer.jpg).

### V58 · One-action stage selection

- Select any stage with one click, tap, Enter/Space, or A/Cross to immediately begin a new run. Selecting the current stage restarts it. No extra Load stage or Drive button.
- Mouse hover, arrow keys, and the D-pad keep the roadbook preview, route map, relief, and personal best available without starting a race; Back cancels.
- Validated all eight direct-entry paths, same-stage restart, keyboard selection, controller selection, and the existing stage-entry/replay tests.

### V57 · Reference-inspired competition cockpit

- Rebuilt the visible dashboard as a continuous curved 3D fascia and recessed instrument cluster, with real carbon control panels, physical toggles, auxiliary dials and trip-meter hardware.
- Refined the behind-driver camera and roof/cage geometry toward the supplied competition-car reference; three-spoke steering wheel and gold centre, original steering/hand rig and live display retained. Subaru remains right-hand drive; four distinct seat/camera fits. The redesign is reference-inspired, not an exact OEM interior reproduction.
- [Actual game screenshots and testing](docs/v57-qa/cockpit.md).

### V56 · Regional architecture, botanical detail and roof camera

- Ten existing buildings replaced with nine original editable regional Blender templates: asymmetric entrance wings, barns, chalets, dormers, balconies, recessed windows, moss and scanned weathered surfaces. Four active stage packs preserve all unrelated scenery, road geometry, collision records and vegetation placements.
- Ten detailed tree species with articulated branches, varied crowns and stable preloading; lower mobile vegetation submission budget.
- Reference-inspired behind-driver view with physical carbon electrical panels, switch rows, fasteners, auxiliary dials, action-camera mount and twin roof vents. Per-car steering assembly and live instrumentation retained.
- Centre-top windscreen roof camera available while driving and replaying, with a restrained speed-dependent blur at the screen edges and sharp centre/bonnet. **C** or the existing change-view command cycles all four driving views.
- [Original model sheet and rebuilding notes](docs/v56-qa/ARCHITECTURE-NOTES.md) · [Native visual QA](docs/v56-qa/preview.md).

### V55 · Real HDR environments and wet materials

- Recover scene-linear sky radiance from the original CC0 Poly Haven panoramas in all seven daytime stages. The actual environment probe and wet mirror now retain the bright canopy/sky detail that the old display-compressed JPEG could not carry. Stage-specific cosine-weighted sky fill, sunlight and the V54 indigo pigment remain distinct.
- Natural rain: water Fresnel (IOR 1.33), darker shallow puddles and ripples, fine rain droplets and tyre-driven mud that changes normal and roughness, soft overcast clearcoat and more transparent Subaru front glazing. The Monte-Carlo night stage is unchanged at the matched render pose.
- Eight stage previews, eight route screenshots, all four vehicle gallery views and the cockpit views are current. [Native before/after comparisons and QA](docs/v55-qa/hdr-lighting.md).

### V54 · Indigo and deep-shadow daylight

- The accepted lighting proposal 09 uses a saturated indigo Subaru 22B finish, a more focused clearcoat, local true-environment reflection detail and restrained broad reflectance. Monte Lerno retains the exact approved stronger daylight and deeper shadows; rain, snow and night retain their distinct weather.
- Only the Subaru’s blue paint region is retinted. Original geometry, decals, lights, interior, accumulated surface dirt, handling and V53 handbrake recovery remain unchanged.
- All eight stage previews and the Subaru garage card were regenerated from the native game renderer. [Visual QA](docs/v54-qa/lighting.md).

### V53 · Continuous steering at handbrake exit

- Preserve the V52 rear-wheel lock, tyre forces, catch-assist calibration and ordinary driving. Fix an incorrect transition condition: after the lever is released, a settled, rolling car can return to normal steering while the driver is still turning, rather than having to nearly center the steering wheel.
- Require matched yaw rate, sideslip and wheel/contact speed, a finite settling interval and no significant braking, wheelspin, residual catch or power-turn demand before switching models. No velocity or yaw reset. [Measured regression and diagnosis](docs/v53-qa/handbrake-exit.md).

### V52 · Authentic detail and stage-dependent vehicle weathering

- Richer original 22B dashboard and steering-wheel molded grain with subtle handling wear; retained source gauge faces, live needles, driver animation and original geometry.
- Fitted fictional **FP 22B STI** rear registration, actual source tail-light reflector textures and filtered optical fluting with analogue brake response.
- Fleet-wide tire-driven contamination: dust, wet spray, mud and snow accumulate independently around front/rear wheel paths, side sills and rear wake; remain while stopped, follow the car in replay, and stay light on upper bodywork.
- Physically restrained dielectric base paint and clearcoat; bright stage probes no longer overwhelm the coloured paint, while clearcoat highlights and metallic/glass materials remain distinct.

![Actual matched Sardinia render comparison](docs/v52-qa/clearcoat-comparison.jpg)

[Material, rear detail and weathering validation](docs/v52-qa/details.md).

### V51 · Subaru Impreza 22B STi (1998)

- The corrected supplied coupe replaces the V50 hatchback. Authentic blue body, gold wheels, original badges, front/rear lamp geometry and independently animated wheels; the old saved car key still selects the Subaru.
- The supplied right-hand-drive cockpit now provides its original dashboard, vent and door details, steering-wheel badge, analog gauge faces and moving RPM/speed needles. The original animated race driver, attached steering hub, digital race display, helmet, paddles, wipers and worn material treatment remain. All car-specific camera settings continue to work.
- Current hero is photorealistic concept art of the 22B; all gameplay, garage and stage images below are engine captures. [Source and validation](docs/v51-qa/subaru22b.md). The supplied model and its adaptations are by [Ddiaz Design](https://sketchfab.com/3d-models/1998-subaru-impreza-22b-sti-69fcc7e96cc74acc90daa03b0c133ea4), licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); noncommercial.

### V50 · Subaru Impreza WRX STI (superseded historical release)

- Replaced the former Works sedan exterior with the supplied 2008 Subaru Blender model, including its gold rims, badges, glazing and genuine brake-lamp geometry. Existing wheel animation, driving physics, engine audio and textured cockpit retained.
- Removed terrain triangle-edge artifacts in multisampled chase rendering.
- Updated garage and stage screenshots. Adapted Subaru model, texture atlas and previews: [lubomircenovsky, Blend Swap](https://www.blendswap.com/blends/view/47523), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

[Conversion and QA](docs/v50-qa/subaru.md).

### V49 · Natural atmospheric depth

- Clearer sunny forests and stronger real shadow contrast, without flattening stage weather or using a screen-wide saturation filter.
- Distance- and weather-specific atmospheric density; restrained, canopy-shadowed forward sunlight scattering; rain, snow and long-distance haze retained. Night scene unchanged.

![Matched actual Ouninpohja background comparison](docs/v49-qa/background-comparison.jpg)

[Atmosphere and native rendering audit](docs/v49-qa/atmosphere.md).

### V48 · Exterior anti-aliasing and richer ground materials

- Compatible HDR multisampled geometry in chase as well as cockpit, color/coverage-aware fallback, and steadier reflected highlights. Automatic frame-time budgeting; [sharp-priority desktop mode](https://fir-pass-rally.benclawbot.chatgpt.site/?graphics=sharp).
- More clearly resolved road aggregate, tyre-bed marks, snow grooves and rough shoulders, while preserving smooth puddle reflections.
- Less aggressive low-speed chase motion blur. V47 handling unchanged.

![Matched actual V47/V48 exterior chase renders](docs/v48-qa/chase-comparison.jpg)

[Native validation, performance and material audit](docs/v48-qa/exterior-and-ground.md).

### V47 · Higher-resolution adaptive rendering and cockpit anti-aliasing

- Native-pixel output, greater high-DPI resolution limits, supersampling and optional HDR cockpit MSAA when frame times have headroom.
- Directional edge resolve and filtered thin highlights, without globally softening the cockpit materials.
- Scenery CPU submission, hidden background shading and rain-buffer work optimized without removing landscape geometry. The renderer targets smoother frame timing and recovers resolution after pressure falls.

![Actual V46/V47 dashboard edge comparison](docs/v47-qa/dashboard-comparison.jpg)

[Render measurements and limitations](docs/v47-qa/rendering.md).

### V46 · Power-on rotation, trail braking and road feel

- Throttle during meaningful cornering now uses the actual combined-slip axle solver and rear-biased torque allocation, with progressive transfer back toward the front when the rear spins or the driver countersteers. Loose surfaces rotate more under power; firm tarmac retains a more restrained response.
- Assisted heavy braking with steering reserves more front contact-patch capacity for lateral grip. The extra cornering priority tapers as sideslip builds and speed falls; straight service-brake stopping distances, direct pressure and hydraulic rear lock are unchanged. [Measured dynamics](docs/v46-qa/cornering.md).
- Light pulsed vibration returns on smooth tarmac, packed snow is more tactile, and gravel remains roughest. Actual impacts, lock, landing and bump cues are retained. [Surface feedback measurements](docs/surface-feedback-v46.md).

### V45 · Natural windshield wiper

- The mounted telescoping blade parks just below the lower windshield edge in dry stages, makes a smooth near-180° sweep in rain, and clears the droplets using its actual changing rubber contact envelope. Central driving-glass coverage increased from 71.67% to 86.82%. [Actual render comparisons and measured sweep](docs/windscreen-wiper-v45.md).

### V44 · Rally braking, road feedback and route book

- Proportionate threshold service-brake assistance retains rolling front wheels under a full pedal; shorter stops and more steering authority. Direct pressure and rear-only hydraulic lever remain. [Measured braking and real-stage challenge](docs/v44-qa/braking.md).
- Lower road-induced cockpit and controller/phone vibration on smooth tarmac. Real crests, bumps, slab joints, gravel, snow, impacts and genuine skids remain distinct. [Surface feedback measurements](docs/asphalt-feedback-v44.md).
- Photographic route book with actual gameplay thumbnails, true stage-shape maps and elevation, conditions and personal best. Pause controls and handling fit to the left, keyboard/controller guide to the right in a responsive layout. [Menu screenshots and verification](docs/v44-qa/menus.md).

### V43 · HDR photographic light

- On WebGL2 devices exposing float colour buffers, the scene, mirrors and moving reflection probes use half-float linear light. Highlight compression is deferred to the final SDR camera resolve; RGBA8 compatibility is retained where the float extension is absent.
- Stronger directional daylight, actual shadow-atlas single scattering in sunny forest air, local ground-scan bounce, high-range real environment reflections, bright backlit dust and improved headlight falloff. This is a lightweight real-time approximation, not Unreal Engine Lumen, Nanite, or full path-traced GI.
- [Actual matching camera renders, moving dust, measurements and limitations](docs/v43-qa/hdr-lighting.md).

### V42 · Glossy vehicle paint

- Separate finer-mip clearcoat reflection for painted panels; dark saturated blue paint is treated as painted metal rather than neutral matte trim. Gloss follows the actual projected terrain/sky probe and remains muted by dirt, preserving livery, rubber, glass and lamp behavior.
- [Actual matched chase-camera captures and checks](docs/v42-qa/clearcoat.md).

### V41 · Reflective rain puddles

- Shallow irregular pools on Fir Pass and Sweet Lamb collect on flatter patches of road, reflecting the actual scenery and sky with animated rain ripples. The existing stream crossing remains intact. No handling or audio changes.
- [Actual matched V40/V41 gameplay captures and verification](docs/v41-qa/reflective-puddles.md).

### V40 · Photographic stage lighting

- Stage-specific direct light, sky and ground bounce approximations, shadow filtering, foliage transmission, winter snow and true night headlight contrast. Vehicle paint, glass and cabin materials respond to their actual surroundings.
- Dust, powder, wet spray and gravel react to stage lighting and the chassis headlights without changing the emitter or particle physics. Subtle camera exposure and depth-of-field only in cinematic replays.
- [Matched actual gameplay captures and QA](docs/v40-qa/lighting-overview.md) · [Vehicle lighting](docs/v40-qa/vehicle-lighting.md) · [Particle optics](docs/tyre-spray-v40.md).

### V39 · Driver handling settings and cinematic replay

- **Handling** in the pause menu has two independent, persistent five-level sliders: steering sensitivity (Very low to Very high) and handling balance (More understeer to More oversteer). Reset handling returns both to the tested V38 default without altering vibration, gearbox or brake assist. [Handling settings and measurements](docs/v39-qa/handling-settings.md).
- The replay director retains oblique aerial, tracking and roadside shots. The straight-down drone camera is removed; cinematic camera pitch is limited to 55° below horizontal. [Camera comparison and native QA](docs/v39-qa/cinematic-replay.md).
- **Vibration: Full** is the default on new or reset storage; deliberate Low and Off choices remain saved. [Road feedback settings and checks](docs/vibration-v38.md).

### V38 · Braking stability, roadside interaction and vibration

- More progressive hydraulic handbrake pressure, less amplification of steering at speed, and better rear-axle reserve during braking and release. Real rear-wheel locking and useful rotation remain available for hairpins. [Measured handling comparison](docs/v38-qa/braking-stability.md).
- Flexible roadside guide poles bend easily, stay down while the car is over them and spring back after it clears. Low stones provide finite deflection and suspension contact. Guardrails, walls, trees, buildings and fixed concrete remain solid. Pole movement also matches the recorded replay. [Roadside measurements](docs/v38-qa/roadside-contacts.md).
- Restored persistent **Vibration: Full / Low / Off** in the pause menu, with J/L3 shortcuts and support for compatible controller actuators and phone vibration APIs. [Settings and validation](docs/vibration-v38.md).

### V37 · Tactile cockpit materials

Passenger-side dash trim and auxiliary panels now show satin woven carbon, granular powder-coated/painted surfaces, subtly rubbed vent and switch bezels, and fine local scratches. The worn material is attached to the actual cabin surfaces and fades at distance rather than flickering. [Native close-up comparison and material QA](docs/cabin-materials-v37.md).

### V36 · Physical stage previews

The menu preview is now driven by the same production car solver as the playable stage. Automatic steering, braking, gears, wheel rotation, suspension and camera/driver poses remain synchronized, with a curvature-aware route follower instead of independent scripted movement. [Preview validation](docs/preview-drive-v36.md).

### V35 · Adjustable cockpits, layered tyre projections and sprint tuning

- Corrected steering wheel-to-column alignment across the fitted cockpits, preserving the original animated gloves and natural steering response. Use genuine supplied parts where clean; otherwise retain the original detailed cockpit with distinct wheel colors. [Mounting and actual source details](docs/v35-qa/steering-mount.md).
- Adjust the driver and behind-driver views individually, just like chase: right stick changes look angle, click R3 switches to distance/pan, and hold R3 resets. Open **Adjust this camera** for mouse/touch sliders. All view settings persist, including replays. [Camera controls and checks](docs/interior-camera-v35.md).
- Layered tyre spray combines the older wide plumes with a denser field of smaller, surface-specific physical particles. [Surface projection tests](docs/tyre-spray-v35.md) · [Native comparison](docs/v35-qa/tyre-spray-native.jpg).
- The Works Sedan (Impreza engine profile) matches the Audi's sprint shift cadence while retaining its handling and recorded engine identity. Common six-speed ratios and the 200 km/h maximum are preserved. [Measured gearbox comparison](docs/works-audi-gearing-v35.md).

### V34 · Landscape, car-specific cockpits, spray and sprint response

- Richer world-space foliage, layered canopies, textured bark, terrain microdetail and more natural snowbanks; predictive background coverage stays enabled. [Landscape validation](docs/v34-qa/landscape.md).
- Four cockpit treatments preserve the original detailed wheel, glove, helmet and driving rig. Audi and Hyundai use verified parts of the supplied models; GR Yaris uses the available trim and a reference-inspired fitted cockpit, not an exact complete factory model. [Actual rendered cockpit views and provenance](docs/v34-qa/cockpits.md).
- More distinct surface-specific tyre projection: lingering powder, angular grains and gravel, fine road mist, mud clods and deeper water fans. [Tyre spray and flight checks](docs/tyre-spray-v34.md) · [Native comparison](docs/v34-qa/tyre-spray-native.jpg).
- Recorded engine playback follows real shaft RPM much more closely before the existing high-rev shifts, with stronger actual downshift rev-matching even off-throttle. Sprint gearing and the 200 km/h limit are unchanged. [Measured source-only audio validation](docs/sprint-audio-v34.md).
- Automatic transmission engages reverse at a standstill with brake alone, including steering and partial pedal input. Both pedals still allow stationary engine revs; manual reverse remains an explicit gear choice. [Reverse input and safety tests](docs/automatic-reverse-v34.md).

### V33 · Realistic braking and hydraulic handbrake

- Service braking now uses genuine front/rear wheel slip and axle load transfer, with progressive response, lower wet-tarmac longitudinal grip, and distinct gravel/snow/ice behavior.
- The hydraulic handbrake locks the rear axle progressively, leaves the front wheels rolling when service braking is released, rotates the car with steering input and preserves momentum on release.
- A persistent **Brake assist** toggle in the pause menu allows either the default threshold assistance or direct unassisted pedal pressure.
- [Measured tests and real rally/vehicle dynamics references](docs/braking-v33.md).

### V32 · Cinematic replay, garage, camera and audio update

- Replay your actual completed run with four views, including a broadcast-style automatic director with roadside tripods, panning, side tracking and aerial shots. Seek, pause or replay again while preserving your finish result. [See cinematic renders and validation](docs/v32-qa/replay.md).
- The garage uses the exact current race geometry and checked liveries, with improved materials, sorted glass and newly rendered thumbnails. [Garage proof](docs/v32-qa/garage.md).
- Nine source-derived coast loops extend the four distinct engine banks; improved load, whine and turbo mixing. The new Sound-generated ambient/impact pack remains pending plugin access. [Audio measurements and remaining Sound asset request](docs/recorded-engine-v32.md).
- Raised default chase angle with a 23% smaller average screen width than V31. Right stick controls orbit/elevation. Click R3 to switch to distance/pan; hold R3 to reset. Chase preferences persist locally.
- The surrounding landscape is prepared along the predicted route 1.12 seconds ahead, including terrain, roadside structures and stable foliage. Full offscreen geometry is not blindly submitted; the visible terrain, mirrors and probes use world-space pages. [Lookahead coverage and cost](docs/v32-qa/landscape-lookahead.md).
- Reflections now sample the real textured terrain instead of the encoded vertex material metadata, removing unrelated purple/blue tint while retaining paint detail.
- Four distinct rear-lamp layouts respond progressively to brake pressure. Automatic brake-first staging no longer gets trapped in reverse; repeated throttle blips while holding the brake stay parked and actual recorded limiter audio starts at physical redline.
- Face-button shifting follows the [EA WRC controller preset](docs/v32-qa/controller-layout.md). Shoulder paddles are still supported. The right stick is purely camera control.

[Actual comparison and QA](docs/v32-qa/visuals.md).

![Actual cinematic replay shots](docs/v32-qa/cinematic-replay.jpg)

### V31 · Local vehicle lighting and individual engine sounds

- Real surroundings now reflect in the car’s paint and glass, with material-specific clearcoat, roughness and more grounded contact shadows. [See matched native screenshots and lighting QA](docs/v31-qa/car-lighting.md).
- Separate engine sample banks for Works Sedan (Impreza), Audi A3, GR Yaris and Hyundai i20. The twelve acceleration bands were edited from the owner’s supplied demo recordings, not newly recorded steady RPMs. [Audio implementation and validation](docs/recorded-engine-v31.md).
- The original four cars, chassis geometry, V30 handling and close chase camera are retained.

### V30 · Solid barriers, correct directions, predictable handling, closer chase camera and installable app

- Install from a compatible Android browser using the browser menu, or the game’s Install App button when offered. A dedicated launcher icon and versioned service worker are included. See [PWA installation notes](docs/v30-qa/pwa-install.md).
- The collision system uses visible side barriers and walls rather than treating every roadside object as an isolated small point.
- The chase camera brings the car visibly closer, without zooming the lens or cropping the bumper; both cockpit views remain unchanged. See [the native before/after captures](docs/v30-qa/chase-camera.md).
- Directional boards follow the actual road bend and camera-facing orientation. Both left and right arrows are checked across the entire World Tour. See [the Panzerplatte reproduction](docs/v30-qa/turn-signs.md).
- Rear-axle grip and steering response have been rebalanced during normal steering, lift-off and trail braking. The dedicated handbrake still locks the rear and permits deliberate entry rotation. See [collision and handling validation](docs/v30-qa/handling-and-barriers.md).

### Driving updates since V23

- Brake and steer together with load-sensitive brake balance. Lift off or trail brake into a turn to start rotation, then countersteer to catch the slide.
- Surface texture, suspension movement and tyre slip change dual-rumble feedback. Click the left stick or press **J** for full, low or off.
- Hold both pedals in a forward gear at rest for a burnout. Release the brake to launch. In manual mode the limiter sounds at 8,600 RPM under throttle.
- Wet Fir Pass reflections have softer highlights. Suspension samples rendered terrain off the road.

**[Chase at Monte Lerno](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=monte-lerno&view=chase)** · [Driver](https://fir-pass-rally.benclawbot.chatgpt.site/?view=driver) · [Behind the driver](https://fir-pass-rally.benclawbot.chatgpt.site/?view=behind)

Press **C**, tap the camera button or press **Y / Triangle** to change views. Chase is the default for new players. The game remembers your choice.

### V23 · Stable scenery, true handbrake rotation and tyre spray

Landscape geometry and the forest retain their shape throughout the approach, including the original Fir Pass. Distant solid terrain no longer turns into a sky photograph, and trees keep the same world-space model instead of swapping profiles near the camera.

Rear-wheel lock now follows brake torque, load transfer and surface grip, leaving the front wheels steerable. The car carries its actual momentum through the slide and recovers progressively. Hold Space, HB on touch, or B/Circle. Analogue face-button pressure is preserved on controllers that report it.

![Actual native-renderer V22 Monte Lerno test sequence](docs/v22-qa/handbrake-sequence.jpg)

![V23 actual native render: gravel, snow, wet asphalt and ford tyre effects](docs/v23-qa/tyre-spray.jpg)

[Surface spray design and tests](docs/v23-qa/tyre-spray.md).

[Handbrake tests and physics notes](docs/handbrake-v22.md) · [Landscape before/after](docs/v22-qa/landscape-before-after.jpg) · [All eight stages](docs/v22-qa/landscape-eight-stages.jpg) · [Continuity measurements](docs/v22-qa/landscape-measurements.json). The sequence is from recorded game inputs, not a human drive or a concept image.

| Driver | Behind the driver |
|---|---|
| ![Driver in the rain](docs/driver.jpg) | ![Looking past the driver on Fir Pass](docs/behind.jpg) |

## World Tour — all eight stages

The gallery shows the V21 game running in Chrome. The header captures a staged slide in the same WebGL renderer. The maps use the playable road geometry and elevation. Seven courses interpret real rally locations, including a combined Turini and Entrevaux route. Fictional Fir Pass draws on Japanese forest roads. See the [footage and photographs](tools/stages/REFERENCES.md) behind the scenery.

| Stage | Surface | Length |
|---|---|---:|
| [Fir Pass](#fir-pass) | Wet tarmac | 1.85 km |
| [Ouninpohja](#ouninpohja) | Fast gravel | 2.16 km |
| [Fafe](#fafe) | Gravel / tarmac link | 1.88 km |
| [Monte Lerno](#monte-lerno) | Rocky gravel | 2.05 km |
| [Col de Turini / Entrevaux](#turini-entrevaux) | Tarmac / patchy ice | 1.96 km |
| [Vargåsen](#vargasen) | Packed snow / ice | 2.24 km |
| [Panzerplatte](#panzerplatte) | Tarmac | 2.00 km |
| [Sweet Lamb](#sweet-lamb) | Wet gravel | 1.80 km |

<a id="fir-pass"></a>
### SS 01 · Fir Pass
**Original forest stage · Wet tarmac · 1.85 km · Rain**

Narrow curves in a dark, rain-soaked forest.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/)

![Fir Pass gameplay screenshot](docs/stages/fir-pass-screenshot.jpg)

![Fir Pass playable route map and elevation profile](docs/stages/fir-pass-map.png)

<a id="ouninpohja"></a>
### SS 02 · Ouninpohja
**Rally Finland · Fast gravel · 2.16 km · Summer daylight**

Thread a chain of blind crests in the Finnish forest, pass a yellow farmhouse and brake for the farm junction.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=ouninpohja)

![Ouninpohja gameplay screenshot](docs/stages/ouninpohja-screenshot.jpg)

![Ouninpohja playable route map and elevation profile](docs/stages/ouninpohja-map.png)

Map landmarks: 1. First flying crest (170 m) · 2. Yellow house crest (565 m) · 3. Farm junction (1207 m).

<a id="fafe"></a>
### SS 03 · Fafe
**Rally de Portugal · Gravel / tarmac link · 1.88 km · Sunny and dry**

Drop from open scrubland onto the dark tarmac link at Confurco, then crest into the crowd-lined Fafe finish.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=fafe)

![Fafe gameplay screenshot](docs/stages/fafe-screenshot.jpg)

![Fafe playable route map and elevation profile](docs/stages/fafe-map.png)

Map landmarks: 1. Confurco tarmac link (786 m) · 2. Pedra Sentada finish jump (1763 m).

<a id="monte-lerno"></a>
### SS 04 · Monte Lerno
**Rally d’Italia Sardegna · Rocky gravel · 2.05 km · Dry and dusty**

Pick a line through jagged granite and low Mediterranean scrub. Micky’s Jump hides its landing beyond the brow.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=monte-lerno)

![Monte Lerno gameplay screenshot](docs/stages/monte-lerno-screenshot.jpg)

![Monte Lerno playable route map and elevation profile](docs/stages/monte-lerno-map.png)

Map landmarks: 1. Micky’s Jump (825 m) · 2. Rock-cut hairpin (1508 m).

<a id="turini-entrevaux"></a>
### SS 05 · Col de Turini / Entrevaux
**Rallye Monte-Carlo · Tarmac / patchy ice · 1.96 km · Alpine night**

Climb stacked switchbacks in the headlights. Long shaded strips of ice cut the grip between clear asphalt stretches.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=turini-entrevaux)

![Col de Turini / Entrevaux gameplay screenshot](docs/stages/turini-entrevaux-screenshot.jpg)

![Col de Turini / Entrevaux playable route map and elevation profile](docs/stages/turini-entrevaux-map.png)

Map landmarks: 1. First switchback (284 m) · 2. Shaded ice (735 m) · 3. Summit approach (1555 m).

<a id="vargasen"></a>
### SS 06 · Vargåsen
**Rally Sweden · Packed snow / ice · 2.24 km · Winter daylight**

Follow the dark studded ruts between ploughed banks and snow-dusted spruce. Colin’s Crest rises over an open glade.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=vargasen)

![Vargåsen gameplay screenshot](docs/stages/vargasen-screenshot.jpg)

![Vargåsen playable route map and elevation profile](docs/stages/vargasen-map.png)

Map landmarks: 1. Winter sweep (360 m) · 2. Colin’s Crest (985 m) · 3. Last rise (1815 m).

<a id="panzerplatte"></a>
### SS 07 · Panzerplatte
**Rallye Deutschland · Tarmac · 2.00 km · Overcast**

Brake on the continuous weathered asphalt for square junctions. Rough hinkelsteins mark the edges and resurfaced stretches change the grip.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=panzerplatte)

![Panzerplatte gameplay screenshot](docs/stages/panzerplatte-screenshot.jpg)

![Panzerplatte playable route map and elevation profile](docs/stages/panzerplatte-map.png)

Map landmarks: 1. Tarmac junction (360 m) · 2. Right junction (817 m) · 3. Stone-lined cut (1380 m).

<a id="sweet-lamb"></a>
### SS 08 · Sweet Lamb
**Rally GB · Wet gravel · 1.80 km · Rain and low cloud**

Dive into the open bowl, cross a shallow splash and climb back through a wet, heather-lined Welsh hillside.

[Drive this stage](https://fir-pass-rally.benclawbot.chatgpt.site/?stage=sweet-lamb)

![Sweet Lamb gameplay screenshot](docs/stages/sweet-lamb-screenshot.jpg)

![Sweet Lamb playable route map and elevation profile](docs/stages/sweet-lamb-map.png)

Map landmarks: 1. Bowl jump (620 m) · 2. Water splash (840 m) · 3. Moorland climb (1254 m).

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| Steer | A/D or arrows | Left stick |
| Accelerate / brake | W/S | RT/LT (R2/L2) |
| Shift down / up | Q/E | X/A (Square/Cross); LB/RB (L1/R1) also work |
| Rear handbrake | Hold Space | B/Circle |
| Change camera | C | Y/Triangle |
| Adjust chase angle | — | Right stick left/right (orbit), up/down (elevation) |
| Chase distance/pan | — | Click R3 to switch; move right stick; hold R3 to reset |
| Auto/manual | G | Gearbox button in preview or pause menu |
| Reverse | Z | Brake at stop in auto; shift down from first in manual |
| Pause | Escape | Menu |
| Navigate menus | Touch/mouse | Left stick or D-pad |
| Select / back | Touch/mouse | A/Cross / B/Circle |

Menu music starts automatically where allowed, otherwise on the first permitted tap or key press. Driving sound remains independent. Browsers may restrict autoplay and fullscreen.

## Run locally

Requires a current browser with WebGL 2 and Web Audio. No npm build or server-side application is required. Serve the static game over HTTP; do not open index.html via file://.

```sh
python3 -m http.server 8080 --directory dist
```

Open http://localhost:8080/. The readable runtime is `dist/rally.js`. The page loads its identical, content-hashed copy specified in `dist/index.html`.

## How it works

```mermaid
flowchart LR
    Blender[Blender car and wheel rig] --> Mesh[Packed model]
    GLB[Converted GLB exteriors and liveries] --> Mesh
    Mesh --> Garage[3D turntable]
    Mesh --> Renderer[WebGL 2]
    Packs[Stage geometry and scanned materials] --> Renderer
    Controls[Keyboard, touch or gamepad] --> Physics[Vehicle physics]
    Physics --> Motion[Steering, suspension, camera and tyre effects]
    Motion --> Renderer
    Physics --> Sound[Web Audio]
```

The browser animates the selected exterior and its four wheel joints from live vehicle physics. The Blender script also builds a separate keyframed scene for Cycles. See [scenery, car and rebuild instructions](tools/stages/SCENERY.md) for the source assets and workflow.

## Development & verification

**Fresh GitHub checkout:** before serving `dist/` or running tests, run `node tools/release-v85/assemble-assets.cjs` to restore and verify the split Open World texture atlas. The deployed Site already includes this exact assembled asset.


V38 balances trail braking and handbrake recovery, introduces yielding roadside props, and restores vibration settings. Current release tests compare braking against the immutable V37 implementation, check full rear-wheel lock and actual hairpins, and retain hard-barrier collision coverage. Earlier version-specific minimum slide-angle targets are historical and deliberately superseded by V38.

V23 builds on V21 (Sites source `bcf443bce6f021c989e08443725cdb530f2c78f4`). It retains the eight stage routes, ballistic jumps, damped landings and impact audio while correcting terrain continuity and rear-axle skid dynamics. The original V21 gallery is retained for comparison. V23 adds surface-specific rear-tyre dust, stones, snow powder and wet spray driven by local wheel velocity and yaw, transferred into world space.

```sh
node tools/test_garage.cjs
node tools/test_launch.cjs
node tools/test_road_feedback.cjs
node tools/test_terrain_contact.cjs
node tools/test_stage_entry.cjs
node tools/test_stage_entry.cjs --gamepad
node tools/test_stage_entry.cjs --early-music
node tools/test_pad_menu_geometry.cjs
node tools/test_stage_tour.cjs
node tools/test_side_barriers.cjs
node tools/test_full_geometry_drive.cjs
node tools/test_turn_signs.cjs
node tools/test_handling_options_v39.cjs
node tools/test_replay_cameras.cjs
node tools/test_braking_balance_v38.cjs
node tools/test_roadside_v38.cjs
node tools/test_vibration_v38.cjs
node tools/test_pwa.cjs
node tools/test_chase_closeup.cjs
node tools/test_landscape_continuity.cjs
node tools/test_tyre_spray.cjs
node tools/test_jump_landing.cjs
node tools/verify_200kmh_gearing.cjs
```

With Playwright and Chrome installed, run `node tools/test_views_browser.cjs` for desktop and touch viewport checks. Supply a deployed URL as the first argument to check a hosted copy. Set `RALLY_SCREENSHOTS` to a directory to capture the gallery. The stage maps were generated with `tools/export_stage_gallery.py`. See [technical documentation](tools/README.md) for additional tools.

## Credits

[Model credits and licences](dist/assets/car-credits.txt) cover the Hyundai by amogusstrikesback2 and Toyota by vecarz under CC BY 4.0, and the Audi by Ddiaz Design under **CC BY-NC-SA 4.0**. The limiter effect was generated with Sound.

[Poly Haven](https://polyhaven.com/license) supplied CC0 sky panoramas and scanned terrain materials. See the [per-stage asset list](tools/stages/SCENERY.md).

Menu music: **Nightly Build Sprint** by Neon Husky, produced by Kristian Arvidsson with Mureka, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Track and license](https://neonhusky.dev/tracks/nightly-build-sprint/) · [Asset attribution](dist/assets/MENU-MUSIC-LICENSE.txt). Game code and assets are published here by their owner; no blanket third-party license is implied.

### V108 — real-time optimization audit
Conservative range culling, optional world terrain multi-draw, pooled foliage worklists and narrowly scoped dead-code removal, without changing approved graphics or sound. All twelve techniques, their current implementation and quality guardrails are documented in [the game-performance skill](skills/game-performance/SKILL.md); see [V108 validation](docs/audit-v108/README.md). Previous immutable builds remain available.

### V140 audit
Measured Highland erosion pilot, nine additional Copernicus stage elevations, improved Corsica road/ground light, and long-stage ghost save. See [verified audit](docs/audit-v140/README.md).

### V141 audit
Real White Ridge relief, regional road and verge calibration, natural Highland treeline, folded mountain shoulder fix, and strictly verified inactive deployment-file pruning. [Measured audit](docs/audit-v141/README.md).

### V142 audit
Snow road grain and evergreen color, deterministic Redstone arid terrain, two verified road-shoulder repairs, and four selective genuine elevation upgrades. [Measured audit](docs/audit-v142/README.md).

### V143 — visual roadmap increment
Corrected WRC nighttime skies and reflected lighting, added budgeted HDR soft-knee bloom/exposure and regional grading, cap-aware road/terrain anisotropy and specular AA, optional three-band shadows and contact AO, full-stage roadside kit, separable ODbL Dhrontal vineyards and curvature-driven existing road wear. [Audit, actual matched screenshots, measured limits, and remaining roadmap](docs/audit-v143/README.md). Physical iGPU performance remains unverified.

### V144 — master visual roadmap second increment
Open World retained-tile relocation, stage crowds and guarded timing shelters, measured Oittila canopy height, rain-washed car grime and live weather/tail/headlamp trail lighting, and optional single-disk physical atmosphere LUT. [Actual validation, remaining experiments, and source attribution](docs/audit-v144/README.md). Physical integrated-GPU frame timing remains unverified.

### V145 — geographic scenery and optional GPU pipeline
Four source-mapped ODbL scenery pilots, dynamic night window/sign illumination, opt-in measured Alpine horizon and experimental KTX2/meshoptimizer/coverage mipmaps with exact original default fallback. Gamepad access to advanced options. [Audit, matched native evidence, and limits](docs/audit-v145/README.md). Physical integrated-GPU frame timing and real browser codec validation remain unverified.

## V146 — Regional geography and final graphics audit
23 additional mapped buildings, 449.69 m source stone walls, 41 declared Finnish crop parcels. [Implementation and 28-rank evidence ledger](docs/audit-v146/README.md).
