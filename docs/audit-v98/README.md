# V98: keep every road, move its final packing off the main thread

**What changed:** Open World geometry workers now hand the page the finished interleaved road vertex buffer, rather than two large double-precision arrays it must rebuild. A route behind the driver is still ready on the first frame. No view cone, smaller radius, particle cut, lower road LOD, removal of colliders or change to vehicle physics. The WRC stage renderer does not use this road worker.

**What did not lose precision:** Road sampling, the original eight-coordinate cull bounds (six extents plus two leading sentinels), and the compact tier's transverse-UV/morph/height error tests are calculated on the original JavaScript doubles. Only values that V97 already converted to Float32 for WebGL are converted on the worker. The existing compact shoulder triangle indices and maximum error are sent explicitly. The index type, values, triangles, asset bytes, draw order and PBR attributes are unchanged. Object, ground, foliage, features and collision payloads are not approximated.

**If a worker fails:** The content-addressed runtime and worker negotiate the wire version. A missing or mismatched worker, wrong array type/length, inverted/nonfinite bounds, invalid compact index, or cancellation takes the existing queued fallback path; a malformed tile is not partially uploaded. One scan is confined to the optional compact alternate index list. No repeated scans over the full vertex buffer on the main thread.

## Reproducible measurement

Pinehaven, seed 61, exact same V97 queue and full 360° coverage. This table counts the bytes of typed-array backing stores handed off by the initial workers. Browser transfers move buffer ownership; these numbers are **not** downloads, network bandwidth, peak browser memory, GPU upload sizes, loading-time or FPS gains. Feature-object clone overhead and tiny JS metadata such as bounds are excluded.

| Data set | Tiles | V97 | V98 | Reduction |
|---|---:|---:|---:|---:|
| Full desktop, entire start | 953 | 148,081,912 B | 91,972,472 B | 37.9% |
| Full desktop, centers beyond 2.65 km | 619 | 83,583,148 B | 45,109,548 B | 46.0% |
| Compact desktop adapter (decoration enabled) | 292 | 54,764,612 B | 39,383,392 B | 28.1% |
| Native low/compact browser (no extra PC decoration) | 292 | 44,845,336 B | 29,464,116 B | 34.3% |

In the far subset alone, V97 transported 50,015,680 bytes of 13-field doubles and 26,931,520 bytes of seven-channel road weights. The new road buffer is 38,473,600 bytes; all other far fields remain intact. Full-tier initial WebGL tile data is still 75,733,708 bytes.

The CPU adapter also tracks JavaScript object identity at the real road `bufferData` call. V97 created **314 separate page-side Float32 vertex arrays, totaling 56,109,440 bytes over the full launch**. V98 submits the very same worker-transferred views in all 314 cases; zero separate road vertex arrays. In compact mode all 90 are reused (15,689,920 bytes). This is a cumulative main-thread allocation eliminated, not a simultaneous RAM saving.

Of 953 full-tier handoffs, 314 became smaller, 639 stayed equal, and none became larger. The 95th percentile dropped from 651,972 to 372,292 bytes and the 99th from 1,138,760 to 699,988; the median remains 10,692 bytes. These are per-tile worker buffer sizes, not frame times.

## Load time and frame rate: no proven improvement

Three local, interleaved cold browser launches per build gave median tile phases of 8.270 s (V97) and 8.150 s (V98). Median time until control went from 32.394 s to 33.235 s. Main-thread tile submission was 1.146 s versus 1.695 s; worker-await was 6.381 s versus 6.451 s. Ranges overlapped. A separate single primed return visit went from 30.395 s to 29.958 s until control. The strictly matched cold sensitivity check even changed the direction of the tile-phase difference. No faster loading or higher FPS is claimed. These are native Chromium/SwiftShader measurements, not a physical desktop benchmark, a physical GPU timer, or the user's WAN/CDN/cache profile. [Raw timing receipt and limits](native/timings.json).

## What rendering actually costs at the pinned camera

At the Pinehaven chase camera, the native WebGL main world pass submitted 157 draws and 94,360 triangles for the tile terrain, roads and objects. Of those, 80 draws and 25,896 triangles came from beyond 2.65 km (61 terrain draws, 18 road draws and one object draw). Other geometry such as cars and trees, and shadow passes, are counted separately. V98 does not reduce or hide those distant draws. These are submitted workloads, not GPU-millisecond measurements. [Native camera and pass data](native/look-comparison.json).

[Actual Pinehaven chase view](native/v98-native-pinehaven-chase.png) · [Actual roof camera pointed right](native/v98-native-roof-right.png). These are unchanged visual targets, not before/after beauty claims.

## Independent native checks

The full-tier camera test followed the same road 300 m outward and back while the ordinary asynchronous LOD queue ran. The same outer guard-band coordinates were missing on both builds at each capture, and neither build missed a cell under the car or within the near tier. Completion timing of a few LODs still differed: at the worst sampled moving pose, 0.307% of pixels exceeded a two-level luma difference. This is not a claim that the existing renderer never pops. In a separate check, each of nine route positions was held until its queue drained: every loaded mesh/index signature, bounds and actual main/shadow draw order matched, no cell was missing, and zero pixels exceeded that luma threshold at any of the nine positions. All seven compact captures and all four WRC Fafe control captures were raw-pixel identical. [Normal moving comparison](native/look-comparison.json) · [Queue-drained comparison](native/settled-comparison.json).

Six native failure and recovery cases passed, as did normal, uninstrumented WRC and Open World launch, control and camera checks. A bad compact alternate index on the first tile triggered a complete 292-tile synchronous fallback; an invalid packed length on the fourteenth preserved the 13 good handoffs and rebuilt the other 279. Neither failure introduced a partial draw, a collider difference or a picture change in the seven compact views. [Faults and controls](native/lifecycle.json) · [Independent verdict](native/README-native.md) · [Test receipt](native/independent-native-receipt.json) · [Browser reproduction](native/native-reproduction/README.md).

The static set contains 425 files, 267,464,604 bytes, with 970,852 bytes to spare under the 256 MiB cap. [Per-file staging manifest](native/static-manifest.json).

## Tests and reproduction

All 21 command groups from the checked-in release workflow passed in a local isolated V98 checkout, including the complete V97 baseline parity and new V98 transport suites. This is a local release-gate result, not a GitHub-hosted CI or physical-PC run. [Exact tested source hashes and per-group receipt](native/release-acceptance.json).

From the repository root with Node 22+:

```sh
python3 tools/audit-v98/build.py
node tools/audit-v98/test-wire.cjs
node tools/audit-v98/verify-geometry.cjs
node tools/performance/test-worker-exact.cjs
node tools/audit-v97/test-scheduler.cjs
node tools/audit-v96/test-entry.cjs
node tools/audit-v95/lifecycle.cjs
```

The V98 geometry test hashes the actual VBOs/IBOs including compact pages, terrain horizon tables, exact double bounds, compact alternate indices/error, seeded placements, collider queries and canonical tile order in both tiers. It observes actual worker threads and intercepts WebGL uploads, not physical GPU execution. Hashing is deliberately excluded from timing conclusions. `QA_EVIDENCE=/existing/folder` writes detailed parity receipts. `python3 tools/audit-v98/stage-static.py /fresh/path` makes a size-gated public-asset folder without publishing, keeping V97 and V98 entry/worker pairs. The private-workspace acceptance helper can recover historic comparison inputs from the owned source's V97 history, verifies their SHA-256, and never includes them in public staging.

V97 input Site `cb0fcac87499602ddbb935a64e465a92b575d250`, GitHub `68bff0b2d717f8c8eced79744968f22062ba81a5`; V98 runtime `cfb335d48d91ed8f10e7168be262e7308c0861a33f843bba9a5eebd6403085ab`, worker `dc08d8df6ab9e47f6775c2bacdcf410e90713c2de6c09792b2e90731981752a4`.
