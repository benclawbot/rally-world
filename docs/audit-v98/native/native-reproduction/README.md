# V98 supplemental native renderer checks
Run these against two unpacked and verified public Rally World distributions, in an isolated git worktree. This patch is strictly test instrumentation; **never apply it to the published runtime**. It teaches the existing V97 browser harness to count both road wire formats, observe per-cell WebGL draw submissions, capture native game-canvas pixels, exercise a 300 m out-and-back camera path, and inject corrupt packed-road and alternate-index messages. It requires the public game project’s prior `tools/audit-v97/native/` harness.
    
1. Use a disposable working tree. Apply `git apply -p1 /path/to/v98-browser-checks.patch` from its root.
2. Install the existing CI browser pair privately in the expected `.ci-browser` folder, or use the supplied locked pair. The measured runs used Chromium 158.0.8127.0 / SwiftShader in headless mode, and Playwright 1.62.1 (one earlier V97 A1 pilot used 1.66.1, with the same Chromium binary). `npm ci --prefix tools/audit-v97/native/.ci-browser` works with the supplied public lock and package files there.
3. Choose `BASE`, `CANDIDATE`, and `QA_EVIDENCE` absolute paths. The baseline runtime must begin `579509b4ba501fdb`; V98 C2 must begin `cfb335d48d91ed8f`. Confirm the exact full hashes in the adjacent report. Implementer parity checks are in `tools/audit-v98/` too.
4. Save representative native captures and submission evidence (repeat with B and the candidate directory):

```sh
export QA_EVIDENCE=/absolute/path/to/empty-evidence
QA_GRAPHICS=high QA_FULL=1 QA_FENCE=1 QA97_VISUAL=1 QA97_SHAPES=1 \
  QA97_DRIVE=1 QA97_FAULT=reorder QA_RUN_PREFIX=A-look- \
  node tools/audit-v97/native/run.cjs "$BASE" world normal
```

Set `QA98_SETTLE=1` for the extra matched route proof; the camera deliberately pauses until the streaming queue drains at each captured pose. This is **not normal driving or an FPS test**. For compact omit `QA_FULL`, set `QA_GRAPHICS=low` and omit the scripted drive/delay. For WRC use `wrc normal` instead of `world normal`. For ordinary uninstrumented launch use `ordinary.cjs "$CANDIDATE" world|wrc /absolute/result.json`.
5. Performance: **unset** `QA97_VISUAL`, `QA97_SHAPES`, `QA97_DRIVE`, `QA98_SETTLE` and `QA97_FAULT` before serial clean-context AB cold runs. For matched controlled return visits set `QA_CACHE=1` and pass `world normal 2` (the first visit primes native Cache Storage; the second uses it). This is a local response fixture, not WAN, a real user’s HTTP/PWA cache, GPU render time, or physical-PC FPS.
6. Faults: separate fresh sessions with `QA_GRAPHICS=low QA_FENCE=1` and `QA97_FAULT=corruptwire|corruptindex|disabled` in `world normal`; verify the injected event and the original-geometry synchronous fallback in the captured report. Actual graphics context recovery, input-silent Retry and near-build cancel use `world recovery`, `wrc fencecancel`, `world cancelnear` with `QA_EXPECT_QUIET=1`.
7. Evidence JSON includes camera and terrain samples, actual tile/LOD/mesh bounds, collider samples, vertex/index whole-byte fingerprints, actual world pass draw calls identified by VAO, and genuine PNGs recorded immediately after game render. Fingerprints are checksums, not a graphics-speed metric. All of these probes are absent from game builds.


### Summarize locally, outside the shipped distribution
The two Python reporters expect sibling directories `evidence/` (browser JSON and native canvas PNGs) and `deliver/` (summaries). Put them in a scratch QA directory and run `python3 summarize98.py` and `python3 report-native.py` (Pillow needed). The paired prefixes in this release are `A-look-` / `B-look-`, `A-compact-` / `B-compact-`, `A-fafe-` / `B-fafe-`, and `A-settled-` / `B-settled-`. Faults were `B-malformed-`, `B-index-`, `B-nowork-`, `B-loss-`, `B-cancel-`, `B-fence-`; ordinary launches use `ordinary-world.json` and `ordinary-wrc.json`. The two camera snapshots in the documentation were captured with the same renderer, not generated concept art.
