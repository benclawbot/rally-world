# V139 measured terrain and snowbank performance
## Real higher-resolution terrain
17 full Monte Carlo/Corsica stages use a new visual-only 35m lattice sampled from public 30m Copernicus GLO-30 DSM, with 3,836,744 classified/geographic elevation cells, full source coverage and 544 independent source interpolation checks. The compressed selected-stage sidecars are 2,694,847 bytes overall, with independent SHA256. These are real measured surface elevations (including canopy/buildings), not a LiDAR survey or historical road-contact data. The existing 80m data and source physical road remain unchanged; malformed/missing higher-resolution assets fall back to the original.
Adaptive outer-cell refinement is bounded to measured breaklines, not generic synthetic ridge noise. Coarse geometry outside the active road/shoulder corridor is refined; the original physical course stays authoritative. See [source attribution and acquisition](dem-provenance.md), [data audit](data-audit.json), [license attribution notice](../../dist/assets/full-wrc-v139/ATTRIBUTION.txt).

The actual mountain roof-camera comparisons expose more pronounced real left-bank crest detail at Monte SS14. This is a measured geographic improvement, not a claim that every background is photorealistic. Forest-obstructed views naturally show smaller differences. Same-coordinate 80m to 35m source visualizations illustrate stronger ravines and breaklines, not actual gameplay output.

## Snow performance
V138 physically consistent snowbanks now use 4m longitudinal samples only on nearly straight, low-curvature spans; curves/crests preserve original 2m tessellation. Physical bank height and all on-road data remain exact; pre-existing vegetation unchanged. No camera-driven LOD or extra texture/pass. Sweden SS08 full-stage terrain vertices 549,780→439,988 (−20.0%); SS02 1,183,736→933,368 (−21.2%). Non-snow Germany SS13 original terrain bytes identical. [Math/geometry checks](snow-budget-report.log).
Actual matched SS08 screenshot changed by 0.149 RGB codes/pixel mean, only 91 of 230,400 pixels changed >15. Rounded ploughed banks still visible. Actual 8-frame software draw trace: 286→286 median draws, 430,108→369,660 submitted triangles (−14.1%). Software frame times under contemporaneous cloud audit load are not reliable physical FPS; [before](sweden-before-native.json) · [after](sweden-after-native.json).

## Loading
The selected mountain sidecar is fetched alongside other WRC assets, SHA-verified and optional. Existing stage fallback is retained. Eighteen mocked-request/load checks (five concurrent maximum, independent manifest cache, timeout/retry, SHA failure, route identity) passed: [report](load-test.json). 
One stale Sweet Lamb archive (4.15MB) is omitted from the Sites static package only after verifying both active and rollback runtime plus stage manifest reference the actual LiDAR-derived practice pack instead. It remains in repository history/source. Static deployment stays within its existing byte cap.

## Open World experiments
Two actual adaptive ridge mesh variants were rejected because matched real frames showed too little visual change for increased geometric work. Retain V137 visual shading continuity. Next: a bounded real procedural erosion/elevation bake in the existing Highland terrain, with exact road/shore/settlement guard and shared physical/visual height sampling.

Physical PC integrated graphics FPS remains unmeasured while the user's PC is offline; do not confuse software EGL/Mesa timing with it.

Full-mountain actual geometry gate: 17/17 passed, exact course and road/shoulder SHA in all stages, exact old geometry with fallback, 26,741 physical-height and 15,421 protected rendered-height checks identical. Aggregate terrain vertices 18,114,188→18,604,680 (+2.71%, max +4.60% per stage); tree count 312,534 unchanged. [Full geometry report](geometry-audit.json).
Actual WRC selector regression: 80 stage choices across nine country menus launch the intended stage via existing fullscreen host with no independent exit. [Test log](wrc-menu-test.log).

Native actual render gate: all 19 selected scenes succeeded (17 mountain stages, Portugal and Sweden), 25 shader programs, no GL errors. [Render log](native-stage-results.log), [contact sheet 1](mountain-contact-1.jpg), [contact sheet 2](mountain-contact-2.jpg).
