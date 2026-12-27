# Rally World V91 — connected world roads

## Scope and reproducible application

This package closes unnecessary dead-end Open World roads using the **actual road graph**, map drawing, road mesh, terrain contact, navigation and native geometry worker. It is not a map-only drawing or an enlargement/recreation of the world. The existing 32 × 18 km world, all eight regional race courses/grids, twelve lakes, WRC stages and existing terrain styling remain intact.

Baseline: V90 `dist/rally.js` SHA-256 `d217b26197f7e9759c01435af184c3caddd646a1eb93d43668b2cb820f2a291e`.
Standalone road package result SHA-256: `5d1b37bb606d8e558a464be44f6b44b75c50712cfbe3fffce7c65df110acb08b`.
New worker: `world-geometry-worker-a030aaa26fbb87cd.js`, SHA-256 `a030aaa26fbb87cdbc5af958bd471ab6ebccb30dd70bcaf382d7f1c95d99328b`, compiled shared worker fingerprint `5e50e9ac9554c8181e754b65ec0bcd6980069339add68f977e30f6b443dbe407`.
The separately implemented traffic-intersection reservation/rival correction can be applied afterward; it changes the merged runtime hash but not this geometry.

```sh
python install.py /path/to/checkout/dist/rally.js
python install.py --geo-only /path/to/checkout/tools/world/geography.js
```

Installer uses cardinality-guarded original string anchors and refuses double application. For dist it writes a standard content-addressed geometry worker sibling, updates the shared fingerprint and worker target, injects graph and earthwork code, and changes only the three regional scenario readers to consult immutable `authoredEdge(id)`. The installer does not alter HTML, Site snapshots, runtime cache manifest, version names, PWA release references or GitHub publication. The release integrator must fingerprint the new runtime and update asset/publication entries and documentation as usual. The shared geography source can independently be patched with `--geo-only`. Packed plan is 76,162 characters; no new model, texture, asset-pack or atlas raster downloads. The atlas dynamically renders all actual physical roads and road count from the runtime, so the existing high-quality background remains.

## Commissioned network

| Measure | Before | After |
|---|---:|---:|
| Road links in physical graph | 562 | 684 |
| Junction/end nodes | 476 | 488 |
| Degree-one terminals | 138 | **0** |
| Total drivable road length | 428.186 km | 537.055 km |
| Connected components | 1 | 1 |
| New physical connectors | 0 | 107 |
| Added actual road length | 0 | 108.869 km |
| At-grade crossing defects detected by intersection sweep | 3 | 0 |
| Lake shorelines / shapes | 12 | 12 (exact hash) |

The 122 physical-link increase consists of 107 wholly new links plus 15 physical graph splits at old-road junctions. Original authored full-road objects and points remain exactly recoverable. All 562 original full-edge shapes, road classes, width and distances hash identically before/after. 9 real T intersections are made on existing road vertices and 3 formerly disconnected geometric X intersections are made graph-connected; old race geometry and station offsets are preserved through the authored-edge alias. All race route/gate hashes and eight grids are equal; all 12 lake geometries hash exactly. New road centerlines keep a minimum 120.33 m distance from the existing shores. The original maps, world bounds and location names are unchanged.

Initial minimum-distance terminal pairings were evaluated against actual terrain and found unsuitable in steep sectors. Terrain-aware A* contour routing, smoothing, rematching, and branch junction insertion redesigned the outliers. The raw-old-ground profile initial maximum exceeded 200 m in the first draft; final grading stage's maximum cut from its pre-grade plan dropped from 143.428 to 30.813 m, and median RMS from 11.285 to 2.559 m (`grade-final.json`). This is old-ground-vs-road deviation, not an exposed vertical road cliff. Road surface/tyre tests use the actual blended terrain and road support.

### Local terrain continuity

`earthworks.js` does not use a hard new-nearest-road switch or simply flatten whole regions. It composites the original terrain and graded connectors with a smooth, distance-weighted segment kernel and sparse 128m influence-cell indexing. Every relevant new segment contributes, including both sides of hairpins (which avoids a closest-station seam); existing road cores are preserved. No new terrain work outside the sparse influence grid. Five actual transverse profile checks over ±200 m with 2 m sampling reduced the formerly hard discontinuities:

| Connector | Earlier max 2m vertical step | Final max 2m step |
|---|---:|---:|
| 437→63 | 3.458 m | 0.604 m |
| 163→389 | 0.632 m | 1.010 m |
| 232→293 | 2.285 m | 1.423 m |
| 435→184 | 16.196 m | 1.361 m |
| 267→284 | 15.152 m | 1.877 m |

The final quantized grade maximum is 12.044%. Across all 107 added roads, 3,539 center/contact probes report zero off-road, water or non-finite states. Maximum sampled centreline support-vs-profile delta (includes junction shaping) is 0.992 m. At 3 m outside road edge maximum sampled terrain height difference is 3.311 m; at 10 m 7.628 m; no failed critical shoulders. The separate old-road center sample confirms all **4,280** original edge-center points at least 35m away from new junctions remain exactly equal (0m change); 172 legitimate junction-near samples changed up to 0.65m from revised intersection support. Native software WebGL before and after the local blend confirms the visible artificial left cut bank on 437→63 disappears; other worst-cut sites are visually continuous. This is a local engineered-terrain approximation, not a fully engineered road tunnel or real geospatial survey.

## Validation / evidence

- `test-network.cjs`: exact whole runtime and actual WorldRender contact/projection/GPS algorithms; all 107 connector route queries passed; all 488 nodes reachable; 3 new X crossings route directly ~51m vs pre-change detours; no unjoined at-grade crosses above specified angle and endpoint tolerance. `commissioned-topology.json` is the complete result.
- `test-preserved-contact.cjs`: exact old-road contacts, 4,280 points unchanged; `preserved-contact.json`.
- `drive-new-junctions.cjs`: eleven separate representative regional drives, spawned once each then driven by ordinary steering/throttle/brake inputs into production `Sn.tick` at 120 Hz, with production asset collision bounds registered. 2,384.9 m actually travelled, 11/11 targets reached. Zero impacts, off-road ticks, contacts, invalid states, or recoveries. Max path error .357m, minimum tyre clearance .833m, max speeds 31.7–48.8km/h. Deterministic game control/physics harness, not a physical GPU capture. `junction-drive/drives.json` contains exact hash and runs. It is not a continuous whole-map race or human controller test.
- `native-cameras.py`: actual headless Chromium WebGL2 SwiftShader at 960×540, legitimate direct world entry for worst three raw-ground grade cuts and prior sharp hairpin. Screenshots are actual runtime, not generated. Native ArrowUp input and actual world/road count/GL state are recorded; no FPS target claim on this slow software backend. `native-smoothed/` contains results, screenshots; `native/` documents before the earthwork smoothing. `native-smoothed/atlas-final.png` is actual map menu and shows 684 roads. `final-road-network.png` is a comparison diagram generated from actual before/after graph exports and the existing atlas, not a screenshot or generated art.
- Independent engine pass on merged traffic/rival variant `ed1ea8d8…`: 14/14 byte parity main vs worker; 25 NPC scenario total 75k pose samples with zero overlap/nonfinite and no 25s stalls; previously identified node266 livelock fixed separately. Initial Mesa Elite contact/overtake time corrected by related collision-reservation patch. Scope of this archive: road/terrain implementation, not separate engine agent's changes or merged release. Physical PC FPS remains unmeasured; independent worker fixture totals for 14 tiles ×2 rounds warm 466→661ms with extra physical road geometry in old empty tiles, max combined payload 6.04→5.89MB across fixed tile sample. New junctions necessarily carry somewhat more mesh geometry.

### Rerun exact road contract

```sh
node test-network.cjs /path/to/V90/dist/rally.js /path/to/V91/dist/rally.js > commissioned-topology.json
node test-preserved-contact.cjs /path/to/V90/dist/rally.js /path/to/V91/dist/rally.js > preserved-contact.json
node drive-new-junctions.cjs --bundle /path/to/V91/dist/rally.js --out junction-drive --mode drive
python native-cameras.py /path/to/V91 native-smoothed final-camera-scenes.json
node export-world.cjs /path/to/V90/dist/rally.js world-before.json
node export-world.cjs /path/to/V91/dist/rally.js world-after.json
python final-network-preview.py world-before.json world-after.json /path/to/existing-map-atlas.webp final-road-network.png
```

`graded-final.json` is uncompressed full actual designed plan; `encode-plan.py` produces the compact 10cm coordinate-delta plan. Planning scripts are provided for accountability and future reconstruction, including export, initial pair, crossing, terrain raster, routing, profile grading, and rematch. The fixed, reviewed compact plan is canonical input to installer, not rerunning optimization on an unknown environment.
