# Rally World V101: independent garage acceptance

**Passed on the exact staged version.** The regression was reproduced in V100: the Audi, Toyota and Subaru rejected their own Low-resolution paint. V101 restores all three previews without changing car models, paint assets, the showroom renderer or driving.

## Native rendering
Native Chromium 158.0.8127.0 (headless, ANGLE/SwiftShader, WebGL 2), 960 × 680 window, 881 × 245 showroom canvas, reduced motion for frame comparisons. Used the actual pause menu, car cards and graphics settings. Checked that the canvas displayed non-empty rendered geometry rather than just a success message.

|Car|V100 Low|V101 Low|V101 Medium vs V100|
|---|---|---|---|
|Audi|Unavailable|Restored|Pixel-identical|
|Toyota GR Yaris|Unavailable|Restored|Pixel-identical|
|Subaru Impreza WRX STI|Unavailable|Restored|Pixel-identical|
|Hyundai i20|Rendered|Pixel-identical|Pixel-identical|
|BMW|Rendered|Pixel-identical|Pixel-identical|
|LaFerrari|Rendered|Pixel-identical|Pixel-identical|

- All 12 car/quality combinations rendered and reported no WebGL errors. On both levels, turning the Subaru with the right arrow changed the actual pixels; returning with the left arrow reproduced the initial pixels exactly.
- For the restored three, every alpha pixel matches the full-detail Medium rendering at the same camera. Over visible pixels (alpha > 32), the mean absolute RGB difference between Low and Medium is 0.055–0.113 on a 0–255 scale; the 99th-percentile per-channel difference is 2 for each car. These measurements apply to this controlled view only.
- All 12 Open World selections (six cars at each level) kept the same document, course object and resident world object. After every swap, a keyboard throttle input moved the car; no geometry or world reload was needed. Changing **graphics quality** was tested separately using Graphics → Apply, which intentionally reloads the document.
- Reject/restore: one byte was changed **without changing file length** in a local response for the selected Audi Low atlas. No car was displayed and the integrity warning fired. Clicking the same car after restoring correct bytes rendered it normally. A delayed Audi response could not overwrite an already-displayed Toyota, nor the Subaru shown after closing and reopening the garage.
- Ordinary entry with diagnostic mode off: drove Fafe through WRC Stages and Open World through its map using keyboard throttle; observed HUD speeds of 33 and 16 km/h respectively (short smoke checks, not top speeds).
- Offline Fafe resumed from an active service worker with browser networking disabled: 38 distinct cache-served paths, HUD 11 km/h on throttle. The ordinary standalone run used the real menu and game; the offline check used the already-visited car and stage, not an unvisited offline area. The browser logged disconnected-network diagnostics during this control; the pass is for driving the visited Fafe bundle, not a guarantee that every optional sound is available offline.
- Replay: after recording a real Fafe driving segment, the harness placed the car 0.24 m before the finish and allowed the **game** to finish and seal its replay. Cinematic, chase and cockpit modes opened on the recorded tape (97 recorded states). Not a full-length manual stage replay.
- No uncaught page errors in candidate checks. This software-rendered desktop pass verifies functionality and image parity, **not physical-device FPS, GPU performance or controller feel**.

## Release integrity and layout
- Published V100 source: `ae663561ac4c065830ba82a5dee1d760be479d68`; V100 runtime: `19538af1b1d5d1c04add3b25489d4938d1758f6ad17bffed128270cd52087c06`.
- V101 runtime: `e8f096ff53d451954535d3d9537e0cabc61b635b0040e5dac6485baced33d7ec`; HTML: `cd03d61cb27d784faceea214165113e2af9b7faf9fb376fb8012ce9429e8e234`; served-file manifest: `03bcad4b7d8049f9f1971c618143cf2f27e488446d9cbe117ea5a7af6c543120`.
- 295 served files; 226,149,928 raw bytes; 226,396,160-byte GNU tar; 42,039,296 bytes below the 256 MiB ceiling.
- 293 common files byte-identical; only the shell changed in place, replacing its version label and active entry. The immediate prior runtime remains in the release. The rotated older entry and all 131 documented packaging omissions remain byte-identical in the full source.
- Both active and immediately previous loaders resolved their whole combined graph of 236 dynamic files in the served build (108 combinations and 3,918 loader observations per runtime). Shell asset paths resolve. No changes outside the garage-loading block in the executable, and the actual garage draw path is byte-identical. No car geometry, textures, lighting, physics, audio, PWA worker, or race/replay logic changed.
