# Rally World V89 — World Atlas UI

A PC-first game atlas redesign, not a new navigation engine or a replacement image. This patch reorganizes the original map menu using the actual 1280×720 atlas and its geographic links. Styling uses the game's own dark blue, warm amber and vivid route colors, bold motorsport lettering and flag-shaped race pins.

## Install on a candidate only

```sh
python3 install-map.py /candidate/dist/rally.js /candidate/dist/index.html
# If using the V89 improved satellite cartography, then apply its separate package:
python3 /cartography/install.py /candidate/dist/rally.js
node --check /candidate/dist/rally.js
node test-atlas.cjs /candidate /baseline/tools/test_stage_entry.cjs
```

The two patches apply in that order. The first modifies only candidate JS and HTML, preserving all existing controls/IDs, car choices, map geometry and race catalog. The cartography package changes the raster and road/label styling, not world physics. Recalculate content hash, matching HTML/script/SW metadata and offline assets in the usual release process. Do not copy the temporary test-pack filenames as a production release. The root agent integrates the final candidate and runs release QA.

## UI behavior

- One large geographic atlas, with region and elevation at the map header, world statistics, compact zoom, road/event legend, and an obvious Back/Main Menu pair.
- Two explicit modes. **Free drive** controls A/B points, snap and route; **Regional races** controls the selected challenge's name, region, distance, surface, relief, Solo/Duel and all five rival levels. Six available cars and the existing Greenvale Sprint remain accessible in either mode.
- Vivid, surface-coded drop pins are real select targets; 21–26 px diameter body, 18 CSS px nearest-hit radius, selected amber outline and highlighted route. Selecting a pin changes the pane and centers the correct route; it never starts a race. Clicking non-event terrain returns to free-drive selection; selected route is not double-painted with A/B navigation.
- Keyboard, mouse and controller use the existing paths with visible-action-only focus routing. Y toggles commands, X chooses a pin or point, A invokes the chosen mode's primary action. Tabs preserve chosen race, difficulty, vehicle and original A/B plan. The left gamepad and keys navigate normally; Esc/Back retain the original behavior. Explicit pad focus remains visible and scrolls into view on narrow controls.
- No launch/world/race mechanics modified; resident map starts continue to use V87 start/stop, existing countdown, and in-place car fit. Actual map pin dispatch hits the existing route ID, not an approximated road.

## Verified evidence

Base V88 code (original map) captured in actual Chromium at 1920×1080 and 800×450. First iteration caught a global `main` full-viewport CSS regression; corrected sizing by constraining the nested deck to its actual grid track before final capture.

Revised combined native browser screenshots (`final-browser/`), 1920×1080, 1440×900, 800×450 and 390×844: desktop CTAs wholly visible without sidebar scrolling, map remains interactive, real painted pin selection updates the right pane, mode/difficulty persist across tab switching, direct race launch URL correctly identifies White Ridge Elite duel. Narrow fallback scrolls to the action. Desktop CTA y/height measurements: 1920×1080 `873.91/64.80`, 1440×900 `718.42/54`, 800×450 `343.66/32`; sidebar scrollHeight equals clientHeight. Narrow 390×844 `740.92/50.63`. Actual screenshots precede final dirt-line contrast and road-legend/pad-focus polish; not from a generated design mockup.

Final combined UI + road contrast candidate runtime SHA256 `b94024a1ceb5c8287f9cdcc97679e6abca8fd498ddbfe67f21419d9f42637d53`; `test-atlas-final.log` passed on its exact hashed entry. All eight real pins; actual drop-pin click, selected region/title/stats, event mode and difficulty, controller focus excludes hidden controls, Free-drive A/B selection and actual Elite launch URL. Deterministic Canvas adapter provides `measureText` only for source-level instrumentation; real Chromium naturally provides the API. No physical PC FPS/feel measured. Existing V87/V88 whole-game QA remains independent.

## Final frozen implementation and actual native test

`0948066a262c81a4a38bfe26d23d40071def36914715df351d34abffb0676e74` is the final frozen shell + cartography runtime. Matching new 4608×2592 terrain WebP is 481,908 bytes, SHA256 `4fa464638c2fbc5cbdae9fb9d9036c8a63e7915156b268b566d4abe07498046e`. The larger atlas is decoded only on opening the map and cached for subsequent opens (no atlas resource fetched during WRC stage startup). Final exact native report `exact-browser/report.json` and snapshots in that directory prove this, 1920×1080/800×450 viewports, fit without sidebar scrolling, actual click 17 CSS px from race-pin center, map zoom in/out retained selected route, White Ridge Elite duel launch URL, no page errors. Native narrow and 1440×900 layout tests from the immediately preceding shell measured the same controls fit. Final deterministic test `test-atlas-freeze.log` passed exact hash; V87 guarded installer compatible with clean V87 markup/runtime.
