# V91 — Connected Open World

Exact integrated runtime `ed1ea8d8e8dea21a7a4330484844f568a8d20a25a0b8918a3750e693dbc9af90`; worker `world-geometry-worker-a030aaa26fbb87cd.js` SHA-256 `a030aaa26fbb87cdbc5af958bd471ab6ebccb30dd70bcaf382d7f1c95d99328b`.

![Actual map after road network expansion](atlas-final.jpg)

![Road network topology rendered from actual commissioned geography](final-road-network.png)

- 562→684 physical road edges, 476→488 junction nodes, 428.19→537.055km road length, 138→0 degree-one nodes, 107 actual new connections adding 108.869km. One contiguous connected component. Three real at-grade crossings repaired and nine new T-junction splits.
- Original authored road geometry hash, all 8 regional race routes/grids, 12 lake outlines unchanged. Existing road elevations exactly unchanged at 4,280 sampled centers more than 35m from new junctions; intersection support only near actual new crossings.
- Terrain routing reduced raw earthwork deviation; continuous locally weighted elevation blending eliminates detected nearest-road terrain seams. Final five tested 2m vertical transect steps 0.60, 1.01, 1.42, 1.36, 1.88m vs initial 3.46, 0.63, 2.29, 16.20, 15.15m. 3,539 road contact checks, no flooded/off-road centers, max added-road grade 12.04%, no unjoined crossings. See smoothed topology JSON.
- 11 actual production-physics runs through real new junctions, total 2,385m driven, zero contacts/offroad/recovery/invalid camera states. Native game captures confirm connected map and naturalized terrain bank. Handcrafted steering input driver and software renderer; not a physical PC benchmark.
- Main thread terrain/road/vegetation geometry matched real worker byte-for-byte on 14 varied tiles; 278 route checks and 75,000 NPC poses / 447,600 pair checks, zero overlaps, no invalid state or 25-second livelock. Specific node266 opposing-lane yield problem corrected through appropriate junction receiver clearance. Sunset Mesa Elite guardrail contact fixed via safer corner entry reserve and solid obstacle retained.
- Source: `tools/audit-v91/roads/install.py` and `road-network.js` plus compact deterministic packed plan. First apply terrain/geography patch to V90 runtime, then `apply-traffic-rival.py`. Stamp new content-addressed runtime, keep exact new worker. Atlas vector road drawing already derives all physical edges, so no decorative drawing-only roads or additional external base map assets.
- V89 historic pin diameter test updated to faithfully apply Canvas scaling; tests actual 22–26 px droplet bodies and 17px pick at every viewport. Existing exact geography test now checks original authored shapes/coordinates rather than forbidding intentional additional roads.

See source/test JSON here and original V86 audit roadmap. Physical PC FPS remains unverified.

Final integrated release gates: all 40/40 rival races finished all checkpoints; each route has strictly monotonic Rookie→Elite results, zero contacts or wrong-way. Separate Elite wet Mesa and snow White Ridge both passed. The two fixed matched CPU-only main-pass runs yielded V90→V91 P95 2.319→2.021ms (edge269) and 3.103→2.629ms (edge84); medians .569→.729 and .908→1.044ms. The extra roads increase worker CPU/payload work in some tiles; the quiet paired main-thread runs did not reproduce the concurrent stutter spike. These are native V8/real worker/no-GPU-submission measurements, not PC display FPS. All raw results included.
