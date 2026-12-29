# Rally World V100 | Release archive headroom (REL02)

The V99 hosted archive was only **608,256 bytes below** the 256 MiB upload ceiling. With such little room, any useful new asset risked blocking the next update. This pass is explicitly packaging-only. No gameplay, textures, meshes, shaders, lighting, recording, audio, physics, preferences, clocks, worker behavior or frame-loop bytes changed. The browser still executes the exact V99 runtime; the shell title is V100.

| Exact deployment package | V99 | V100 |
|---|---:|---:|
| Public files | 426 | 295 |
| Payload bytes | 267,485,005 | 226,146,625 |
| Uncompressed tar including directories | 267,827,200 | 226,385,920 |
| Space below 268,435,456 byte cap | 608,256 (0.23%) | 42,049,536 (15.66%) |

The tar is 41,441,280 bytes smaller (15.47%). The 131 omitted files total 41,338,381 bytes: **128 historical fingerprinted geometry/artwork files** and three obsolete logical foliage texture filenames. All remain in the complete original source tree. The one retained file whose contents change is `index.html`, solely its three-character-to-four-character V99→V100 title. All 294 other retained files match V99 hashes exactly. This is release capacity, not a claim of faster startup, less downloaded bytes during a drive, or improved PC FPS.

## Safety and reachability

- The [explicit, reviewed omission ledger](omission-ledger.json) pins the V99 public baseline, 37 network/root files, each exact omitted path and its source SHA-256. Every prior published asset is verified unchanged before making the build. Newly introduced assets or changed roots reject this frozen release policy rather than auto-pruning; non-published historical entry scripts remain in source.
- Fingerprint matching uses the token, not just full filename. The audit therefore retains names generated via hash slices (including the 12 lakes and 16 roadbook images), manifest fields and relative paths. All JSON files, shell, PWA, scripts and both distinct worker aliases are kept. Every retained compressed geometry payload is also scanned after decompression for omitted tokens: none were found.
- The only three non-fingerprint omissions, `forest.webp`, `boughs.webp`, and `bark.jpg`, are logical keys. The actual V99/V98 `ks` loader unconditionally resolves them to immutable foliage atlases, and then optionally to their Low texture maps. The same original key can consume an explicitly supplied embedded BUNDLE entry, but never requests the obsolete original filename from the network. All three original files are still available to offline authoring tools in `dist/`.
- [Runtime path proof](runtime-paths.json) executes the actual loader, stage/texture expressions and filename construction from both immutable entries: **216 stage/graphics/foliage combinations**, 7,836 observed path-stub requests, **648 alias cases** (each checked normal, empty-BUNDLE fallback and supplied inline payload), 237 distinct required paths. It verifies actual model and manifest-derived file hashes, including the decoded lake hashes. This is a path-level test using stub responses; native QA uses the real staged assets separately.
- All six selectable player models, NPC model tiers, paints, damage sidecars, cockpit packs and variants, legacy split cockpit companions, WRC packs, full and low material atlases, old co-driver audio, all recorded-engine/ambient sounds, menu audio, license/credit files and all JSON remain available. The current V99 and previous V98 entries, both worklets, all earlier audio worklets and both distinct geometry-worker URLs remain byte-identical. No live audio or music is regenerated or removed. The previous entry continues to be served at its original URL. Older release entry bundles stay in source (not newly promised as public aliases).

## Reproduce and author in the canonical Site checkout

For this GitHub clone, use the [public-source commands below](#reproduce-from-this-public-github-source). From the canonical Site project root with Python 3.11+ and Node 22+:

```sh
python tools/audit-v100/test-pack.py
python tools/audit-v100/pack.py build
python tools/audit-v100/pack.py build --verify
```

The destination must be fresh for staging. The canonical Site’s tracked hosting manifest selects the generated **build/** directory; it is ignored by git. `dist/` remains the complete authoring, development and portable/local build tree (same paths and payloads). Historical scripts may be reproduced from their own versioned git checkout. The [final exact static manifest](static-manifest.json) includes the hash and byte count of every staged file and a measured uncompressed tar size. It is not a file-size estimate. The deployment helper must package `build/`, not the full authoring tree.

For a subsequent actual runtime or asset edit, refresh the previous-release manifest, entry-pair identities and source invariants deliberately; run the whole dependency and browser audit, then review an explicit new draft ledger with `--draft /path/to/new-draft.json` before adopting it. Normal staging refuses a different root, prior asset or omission list. There is no broad "remove anything not requested by one drive" rule. If uncertain, keep the path.

## Rollback and evidence

The service worker and PWA entry identity deliberately stay unchanged. An existing offline V99 shell may continue to show its V99 title until it refreshes; this does not invalidate its ready drive cache. No data migrations. To roll back, re-stage the complete exact V99 projection from its versioned source; all old artifacts still exist in git. The release cap applies to the archive, not a user's browser cache.

**Runtime:** `19538af1b1d5d1c04add3b25489d4938d1758f6ad17bffed128270cd52087c06`
**V100 shell SHA-256:** `7c641b4ee985871ec1e7351bf3d52427496cc754e32e535f5a9296ab754e9338`
**Manifest:** `c3a7df9dd96e4e3b1e5abe3d9bdc597026062ba0fbd1141e3ee2b704aa823c65`

The native independent acceptance evidence is recorded separately after the sealed candidate is tested. No site publication is performed by these scripts.

## Reproduce from this public GitHub source

This repository also preserves **112 historical** files (car/cockpit meshes, stage packs, map art, workers and previous entries) that were never part of the V99 Site upload. Keep them. Restore the losslessly chunked open-world atlas using the existing tool, then use this entry point instead of calling the Site-only `pack.py` directly:

```sh
node tools/release-v85/assemble-assets.cjs
python3 tools/audit-v100/github-build.py build --self-test
python3 tools/audit-v100/github-build.py build --verify
```

The adapter checks the full source path set, verifies the SHA-256 and length of each historical file against the [pinned source layout](github-source-layout.json), and constructs a temporary view of the original Site authoring inputs. The unchanged Site packer and its negative tests run on that view. Unknown, missing or modified legacy files stop the build; the authoring `dist/` remains complete. The PWA, replay, stage and garage use the same deployable files as the hosted release. This GitHub repository has no production Site identity.
