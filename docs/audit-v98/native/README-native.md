# V98 independent native QA
**Verdict:** V98 C2 preserves the sampled game geometry and cuts the bytes handed from Open World geometry workers to the page. It does **not** show a defensible gain in whole-startup speed or gameplay FPS. The test used Chromium 158 and ANGLE/SwiftShader with the production V97/V98 bytes; it was not run on the player’s PC.

| Pinehaven measurement | V97 | V98 C2 |
|---|---:|---:|
| Total worker data, High (953 tile results) | 148,081,912 B | 91,972,472 B |
| Subset farther than 2.65 km (619 tiles) | 83,583,148 B | 45,109,548 B |
| 95th-percentile individual High handoff | 651,972 B | 372,292 B |
| Total worker data, compact (292 tile results) | 44,845,336 B | 29,464,116 B |
| Initial High vertex/index data submitted to WebGL | 75,733,708 B | 75,733,708 B |
| Cold time until first controllable frame, median | 32.394 s | 33.235 s |
| Primed return time until first controllable frame, one comparison | 30.395 s | 29.958 s |

These are **worker backing-store bytes**, not network transfer, peak process memory or GPU frame time. Of the 953 High tile handoffs, 314 shrank and 639 were unchanged; none grew. Cold terrain-only medians vary with the sample: 8.270→8.150 s in the original three, 7.714→8.025 s in three strictly version-matched cold pairs. The return pair was 7.199→6.936 s. The [timing receipt](timings.json) includes raw runs, main-thread installation, worker waits and first-GPU-fence waits.

**Play and render checks.** Four cameras and a 360° look-around retained the same starting GPU inputs, mesh bounds and 675 returned collider entries across 49 query sites. All 7 compact Open World and 4 Fafe WRC in-game images were pixel-identical. An ordinary player can drive and cycle four cameras in both modes with no test parameters. Real WebGL loss/restore preserved the same run/course. Invalid packed length, out-of-range compact index and disabled workers all recovered the original compact world with 7/7 identical images apiece. Cancel during terrain build and retry, and cancel at GPU 99%/silence/retry were also verified. See [fault cases](lifecycle.json).

**Motion is explicitly split into two tests.** On the same live-scheduled 300 m outward-and-back road-369 fixture, both builds had zero near/under-car holes and the same missing cells at the photographed poses. Both had 40 potentially frustum-intersecting, not-necessarily-visible guard-cell observations at 4.18–4.34 km; these already occurred in V97. Work arrival briefly changes which LOD is ready mid-motion: the worst pair differed by more than two luma levels in 0.3073% of pixels, not a byte-perfect moving-video claim. At the same nine positions deliberately held until both live queues drained, all 953–998 resident cells had identical actual vertex/index buffer signatures, mesh bounds and flags. Actual world/shadow draw sequences were identical, neither run had a missing cell, and every changed route pixel was confined to a tiny bottom-left corner with at most two channel levels of difference. See [live screenshots and pass counts](look-comparison.json) and [drained comparison](settled-comparison.json).

[Machine-readable verdict](release-verdict.json) · [Per-pass and per-pose proofs](independent-native-receipt.json) · [Compact](compact-comparison.json) · [Fafe](fafe-comparison.json)
