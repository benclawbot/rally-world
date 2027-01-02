# Rally World V146 — actual geography and roadmap completion audit

Source-only regional expansion and material-level measured crop fields, built on exact V145. V146 retains the existing controls, terrain route, audio, full screen, dynamic weather, and all earlier graphics options. The 28-rank ledger explains what is implemented, experimentally validated, rejected or pending device/asset dependencies. A design-roadmap checkbox is not evidence of implementation.

## Geographic additions
- Corsica SS13: 10 footprint-fit buildings and 47.53 m mapped stone walls.
- Estonia SS03: six footprint-fit buildings.
- Finland SS15 Leustu: seven footprint-fit buildings.
- Portugal SS16: 402.16 m mapped walls.
- Totals: 23 source-aligned buildings and 449.69 m actual walls. Combined with V145, 91 new mapped buildings across eight source corridors in eight countries. Roof detail/heights are inferred. Data: OpenStreetMap contributors, ODbL, attribution in game and asset directory.
- 83,952 existing colliders unchanged, 182 independent placements, 3,101 source/line checks, 76,248 vertex checks, at most 3.64% gross geometry increase, minimum 17.064 m road clearance. Rejected source features excluded, not disguised as mapped objects.
- Oittila Finland SS02: 41 declared active 2021 Finnish crop parcels from Finnish Food Authority / FTW, CC BY 4.0. 607,472 m² 4m raster; 33,624 material cells independently checked. 14,931 existing off-road color vertices changed; 885,204 vertices, 311,712 road/shoulder vertices and 27,533 colliders exactly preserved. Visible crop boundaries and inferred row material; no additional draw, geometry or sampler. Runtime gzip 5,849 bytes.

## Evidence and limitations
- Existing source-only extension passed actual hashed real Node stage worker and offline/missing/corrupt/unrelated source tests (93 service-worker cache checks); native combined source rendered Leustu, 27 programs and 4,426 commands, no GL errors.
- Oittila geographic pilot: 25 native programs/no errors, two actual matched chase views changed 8.78% and 5.16% of pixels, command counts unchanged. The exact V146 hashed entry and real new V146 stage worker passed both combined geographic suites, two separate 93-check service-worker cache runs, valid/offline, missing/corrupt and unrelated fallback, and retained V145 scenery and prior canopy. See combined logs.
- Existing crowd animation verified on 76 actual authored card meshes, 19 start/finish cards, root vertices exactly fixed. No duplicate code.
- Native GLES is llvmpipe software, not the physical integrated graphics card; managed Chrome WebGL2 unavailable. Physical PC 1080p FPS, temporally stable upscaling and complete national imagery remain unresolved.
- True octahedral spruce impostor pilot evidence is kept as a research artifact, not a public gameplay change. Source silhouette IoU 0.491→0.680, 30 native programs/13,458 GL commands and no errors, but only 0.44% of matched gameplay pixels changed, visual improvement too marginal for 6 samples vs 1–2 or potential angle transitions. No ship. Terrain triplanar and RCAS/TAA experiments were not published when matched reference tests regressed. No claim of "99% perfect."

Independent research evidence references available in the documented test archives: crowd QA, field-pilot QA, octa-impostor NO-SHIP, WebGPU backend feasibility, actual temporal resolve and RCAS NO-SHIP. All results are part of the 28-rank review.

Final exact combined runtime SHA: `63a3b6330dae61443ccb5c2f499b649bbc5c5dae3c113b799cdcebbf667350a1`; actual native Oittila HDR trace linked 27 programs, 3,686 draw/state commands, zero GL errors; 40 shell/controller/PWA and 80 WRC selection contracts passed. Static distribution 673 files, under 256 MiB.
