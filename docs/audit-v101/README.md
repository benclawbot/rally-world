# V101 · The right livery on the Low showroom turntable

**What failed.** In V100, the showroom fetched the existing 1024×1024 atlas on Low, then checked it against the SHA-256 of the larger atlas. Authentic data was rejected for the Subaru 22B, Audi A3 and Toyota GR Yaris. Hyundai already uses one 1024² texture across presets; the BMW uses the supplied PNG and the Ferrari is vertex-coloured. No model, decal or texture has been changed. This affects the showroom preview rather than car physics, fitted-car appearance or driving speed.

**What changed.** Each showroom request snapshots the exact approved mesh/livery combination and selects a single concrete file from the effective graphics tier. The immutable identity includes its byte length, full SHA-256 and decoded dimensions. The original Low *and* original-resolution byte paths remain unchanged. The BMW now also has an expressly pinned atlas identity. A wrong-tier, truncated or corrupt response is rejected, not retried with a different file or silently accepted. A legacy inline bundle intentionally containing only a full-size livery uses and verifies that actual full-size payload. A corrupt bundled Low cannot downgrade even when both are present.

Changing selection, closing the garage or losing its graphics context invalidates pending requests. A stale bitmap is disposed rather than replacing the current preview. The same car can be retried after an error. Failed integrity/decode validation does not allocate another WebGL context. In a browser without WebCrypto the showroom fails closed; use HTTPS/localhost. No production test hooks or new requests for unrelated scenery were added.

| Livery | Effective Low | Medium / High / Ultra |
|---|---:|---:|
| Subaru Impreza 22B STi | 1024² | 4096² |
| Audi A3 Sportback | 1024² | 2048² |
| Toyota GR Yaris Rally1 | 1024² | 2048² |
| Hyundai i20 WRC | 1024² | 1024² |
| BMW M4 F82 | 2048² PNG | 2048² PNG |
| LaFerrari concept | Original mesh colours | Original mesh colours |

## The three restored Low previews

| Subaru Impreza | Audi A3 | Toyota GR Yaris |
|:---:|:---:|:---:|
| ![Subaru Impreza rendered by the Low showroom](previews/low-works.png) | ![Audi A3 rendered by the Low showroom](previews/low-a3.png) | ![Toyota GR Yaris rendered by the Low showroom](previews/low-gr.png) |

These are the native game canvases, captured at 881 × 245 on the Low preset. They are not concept pictures. The images live in the audit documentation, outside the shipped game. [See all six cars on Low](previews/six-cars-low.png) or [read the independent browser acceptance, including all 12 resident-world swaps, the previous-version control, fault injection, offline and replay checks](native-acceptance.md).

## Reproduce (no deployment)

Run in the complete Site checkout or the portable GitHub checkout. On GitHub first run its existing `node tools/release-v85/assemble-assets.cjs` for the split source atlas. Start with a fresh destination for the first staging command.

```sh
python3 tools/audit-v101/build.py
node tools/audit-v101/test-garage.cjs dist
node tools/audit-v101/test-ui.cjs
node tools/test_garage_entry.cjs
python3 tools/audit-v101/test-pack.py
python3 tools/audit-v101/pack.py build
python3 tools/audit-v101/pack.py build --verify
node tools/audit-v101/test-garage.cjs build
```

The Node matrix exercises **production** selection, fetch, SHA checks and decoder-dimension validation with actual image/model bytes. Its decoder double reads the size independently from the true PNG/WebP file header. It reproduces the three Low failures on the exact previous runtime, then tests six cars × four presets on the candidate. Negative controls cover wrong/short/bit-flipped textures, wrong mesh, unknown tier mapping, dimensions, HTTP errors, missing crypto, inline sources and recovery. The separate WRC UI test holds actual promises across selection/close and verifies discarded bitmaps and retry, using the released JS with a DOM/WebGL double. These are not physical-PC visual or FPS measurements.

## Deployment projection

The original 131 audited omissions are identical, down to path, digest and reason. All images, models, driving code outside the garage, audio, workers and routes retain their original bytes. Relative to the hosted package, the shell and current entry change; the older V98 immutable runtime rotates out while the V100 runtime remains hosted alongside V101. Every older source alias remains in Git, including the separately pinned 112 historical files in the portable GitHub tree; nothing is deleted. The V100 packaging tools and historical ledgers remain available at the V100 commit.

- **295** hosted files, **226,149,928** raw bytes, **226,396,160** actual uncompressed tar bytes; **42,039,296 bytes** of headroom below 256 MiB (**15.66086%**).
- [Reviewed omissions and scanned roots](omission-ledger.json) · [Actual runtime file selection proof](runtime-paths.json) · [Per-file static receipt](static-manifest.json).
- Exact current entry: `e8f096ff53d451954535d3d9537e0cabc61b635b0040e5dac6485baced33d7ec`
- Previous entry: `19538af1b1d5d1c04add3b25489d4938d1758f6ad17bffed128270cd52087c06`
- Shell: `cd03d61cb27d784faceea214165113e2af9b7faf9fb376fb8012ce9429e8e234`
- Static manifest: `03bcad4b7d8049f9f1971c618143cf2f27e488446d9cbe117ea5a7af6c543120`

Retain the exact current+previous entry, including old worker/worklet URLs, and serve `build/`, not the full authoring `dist/`. The packer checks both archive layouts and refuses unreviewed source, references, identities, or reductions in required headroom. There is no claim of improved driving FPS.
