# Rally World V125 — Drive Select

The home screen now uses a racing-inspired editorial hierarchy: two one-action
driving modes, a simple Garage shortcut, and a collapsed Setup section for
graphics, damage, advanced simulation and wheel calibration. Sound, fullscreen
and pause remain visible; camera and gearbox setup are available when the setup
section is open and during driving. This keeps the existing 3D preview behind
the menu without introducing any new 3D rendering work.

The two mode plates use actual in-engine images, not generated promotional art.
Open World uses a 640×360 WebP from the V124 native render fixture (37,958 bytes);
WRC reuses the existing Ouninpohja roadbook image. Existing music attribution
and offline status remain accessible. No new libraries, render passes or
textures are loaded by the racing engine. The small menu thumbnail and scoped
CSS are the only added display assets.

The original engine remains V124. The JS changes are confined to main-menu
navigation, the setup disclosure, and one-action Open World entry when
browser audio activation is still pending. All original controls, physics,
weather, saved settings, route packs and other screens retain their behaviour.
Keyboard Enter/Space activate focused home buttons without accidentally
starting a different mode. Controller A opens the selected item and B closes
the setup disclosure; no hidden settings are focusable.

![Actual desktop menu at 1440×900, software WebGL low graphics](desktop.webp)

## Verification

- Actual local production HTML and hashed runtime in Chromium/SwiftShader,
  using genuine game assets: 1440×900 and 1280×720 desktop, 390×844 portrait
  and 844×390 landscape. Menu, Setup, graphics panel, WRC chooser, garage,
  Open World map all opened and returned correctly; no page errors.
- Checked visually at all four sizes. Short landscape layout keeps both modes
  and Garage/Setup above the fold; expanded settings remain scrollable.
- Focused production-entry regression: Fir Pass and Fafe, controller menu
  navigation and A/B setup, graphics, gearbox, all eight WRC entries, garage.
  Run `node tools/audit-v125/home-menu.cjs`.
- All eight authored direct-stage startups, one-action stage chooser and
  controller selections verified with the existing production entry fixture.
- The package retains the prior V124 and V123 immutable runtime entries. The
  older V122 runtime is omitted from the hosting projection only. All other
  required assets are SHA-256 verified by the release manifest.
- Browser/fixture validation is not a physical-controller or integrated-GPU
  FPS measurement.
