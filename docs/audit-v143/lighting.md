# Rally World V143 lighting workstream (isolated candidate)

Baseline V142 SHA256 `8ec0996d515b96944b1fbfa1b69bcb7d1a5898fe07f3218bb96c7c9ddea0b85f`.
This is not deployed, does not modify live source, routes, materials' physical
properties, weather state or control input. Only present as reproducible patch.

## Audit corrections

V142 already has linear HDR with half-float render targets, AgX-shaped 32^3
3D film LUT, authored exposure adaptation and a subtle immediate top-mip meter
(high optical policy), world dynamic photographic HDR sky (five plates, moving
sun and drift), analytic Beer-Lambert height fog and bounded sunward shafts,
authored actual WRC weather clock, real headlamp projection, physically lit
weather/vehicle surface optics, optional V124 cloud shadows/4-slice volumetric
clouds, optional lens/grain/grade, other renderer optional passes. This patch
does not claim these are absent and does not duplicate them.

## Optical changes

1. True HDR scene-linear soft-knee selective bloom: quarter-size target, 4
   existing scene radiance samples/output, threshold BEFORE averaging, generated
   mip pyramid of only bright energy. Lens takes one trilinearly filtered halo
   sample before AgX rather than non-selective scene mip approximation. Existing
   SDR and unsupported/low path retained; no HDR hardware ray-tracing.
2. Persistent GPU log-average exposure: alpha of the same quarter-res target
   stores encoded log luminance, mip average supplies a 1x1 adaptation shader;
   stores signed EV directly in RGBA16F to avoid biased-half-float quantization
   stalls. Two 1x1 ping-pong targets. Dark adaptation slower than bright
   adaptation, bounds day -0.32..+0.34 EV, night -0.07..+0.055 EV, added about
   original authored exposure. Reset on real time discontinuity/replay, not
   normal camera switches. No synchronous CPU readback in production.
3. Restrained per-rally color-grade variants baked into the same already-present
   32^3 film LUT, one allocation. All 9 actual rallyId profiles. Preserve grays,
   whites; no extra sampler/texture.
4. Existing actual photographic WRC sky-only assets now select/blend by live
   stage weather and daylight, with moving sun orientation and a bounded Mie
   forward lobe, and same sky for normal and probe/capture. Previous fixed
   authored stage plate retained for Low. World already had a dynamic
   photographic sky, so it is NOT replaced.
5. Cheap cloud-plane and shadow field: replaces existing optional 4-volume-slice
   shader with a single 2D coherent absolute position field; shared cloud
   geometry/shadow projection, smooth density and wind drift; only partly cloudy
   daytime and fades out during night, overcast/heavy precipitation. No volume
   march or new sampler. Existing cloud toggle respected; new install defaults
   on except Low. Distinct authored night/rain/weather remains.

No full Hillaire four-LUT physical atmosphere port claim. The photographed/
analytic hybrid builds on existing world V111/V63 scattering and airlight.
Full physically integrated sky LUTs and multiple scattering remain a separate
renderer roadmap task. No SSGI/general SSR/volumetric clouds or texture asset
imports added by this workstream.

## Runtime defaults and budgets

- HDR optical chain active by default when EXT_color_buffer_float is present and
  non-Low graphics level. `?photo143=0` explicit baseline optical/LUT fallback.
  Allocation/compile failure disables the optional chain and restores textures.
- New optical target is 1/16 scene pixels; at 1920×1080 output and 75% scale,
  360×202 ×8 B RGBA16F ×4/3 mip factor ≈0.74 MiB, plus two 1×1 targets. At
  100% 1920×1080: ≈1.32 MiB. +2 fullscreen draws (1/16 + one pixel) per rendered
  frame, one mip generation only at reduced resolution. No new sampler
  unit; existing wiperTex/drops are borrowed AFTER those passes and restored.
  Low retains original no-optical-mips policy. No new network assets.
- Dynamic WRC sky active non-Low; same already existing atlas. Cloud shadows
  use existing cloud toggle (saved user false remains false), non-Low, and
  skip clear/heavy/night. Runtime plane is arithmetic-only. No added scene draws.
- Physical Intel/LG Gram FPS unavailable. Native software GLES output confirms
  actual draw stream and compatibility, not hardware timing. Do not claim
  milliseconds/60fps. Combined Open World + other agent changes must receive
  root's separate exact-entry native/offline regression before deployment.

## Reproduce

Run from project root, preserve exact V142 base (or root composed candidate
with stable anchors). Both scripts expose patch(s) for direct imports.
```
python patch-v143.py BASE/dist/rally.js /tmp/post-v143.js
python patch-cloud-v143.py /tmp/post-v143.js /tmp/lighting-v143.js
node --check /tmp/lighting-v143.js
```
Final signed-EV combined candidate SHA
`c4063c16e0cfbc720f7780565e053b4b36090771717c48563a4fe7f2cf10801f`.
Use root checkout original tools. The isolated `trace-light.cjs` is based on
production trace-stage.cjs and adds explicit actual stage clock/camera cases;
`replay-light.py` is native replay-render.py with test-only EV readback and
synthetic radiance checks of the exact already linked production shader
programs (not a substitute for actual matched stage screenshots).
```
cd BASE
RALLY_WIDTH=640 RALLY_HEIGHT=360 RALLY_HDR_PROFILE=1 RALLY_SEAT=chase \
QA_LIGHT_CLOCK='0,0.017,487.5,487.517,825,825.017' QA_LIGHT_CAMERA=1 QA_LIGHT_VIEW=roof \
node PATH/trace-light.cjs 200 /tmp/final-clock /tmp/lighting-v143.js monte-carlo-ss14
python PATH/replay-light.py /tmp/final-clock normal
```
Earlier biased-EV variant candidate matched baseline actual night Turini and
rainy Germany. See `matched-optics-comparison.jpg` and `image-metrics.json`;
signed EV fix is mathematically equivalent with improved long-term numerical
precision; final-clock is the final exact source, not the preliminary variant.

## Source/asset provenance

Only existing release assets (including its credited Poly Haven sky source
plates and existing AgX-derived LUT) used, no new photos or external assets.
Cloud shape deterministic analytic code; no generated/copyrighted imagery.

## Final native gate

Actual final source full Monte Carlo SS14 route station 200: same roof
camera at real weather elapsed 0, 0.017, 487.5, 487.517, 825 seconds and cockpit
at 825.017 seconds. First weather actual dry daytime (cover .67), then real
night (daylight 0), then return to daylight with rainfall .288. Scene and
weather not injected. Final exact candidate linked 27 native programs with
9,978 commands, no GL errors or active framebuffer/sample feedback. Final
camera change had exposure reset=0, EV unchanged. Time cuts reset exposure
once; steady frames retain it. Screens show actual sky changes, proper dark
night, coherent headlamp road illumination and rainfall without screen blur.

The native test-only shader fixture executes production programs from that exact
trace, not an approximation: subthreshold dark/moderate have no bloom; 4.0
linear neutral radiance yields 3.0 bright energy; red source's RGB ratio
preserved; dark-to-bright exposure maximum 0.02539 EV/frame, slow reverse
maximum 0.00903 EV/frame; after 180/300 frames reaches -0.31372/+0.32202 EV.
Night -0.06995..+0.05499, all finite and zero GL errors. Final trace proof
`final-clock-photo-fixture.json`.

The exact V142 baseline clock run passed 25 programs, 9,273 commands.
Critically, at the actual 03:00 night weather clock the old full-WRC code
retained bright daytime blue sky/clouds even while terrain and headlights were
night; it also reflected that false bright day into the actual bonnet.
The final candidate fixes this visible coherence bug at precisely matched
route, position, view, time and weather: sky and reflected bonnet become dark,
road remains correctly lit by headlights. See the unretouched gameplay pair
`night-sky-fix-comparison.jpg`, full sequence `matched-stage-sky-comparison.jpg`,
and `clock-image-metrics.json`. The full WRC shader branch appeared in 9
actual linked fragment shaders, cloud shadow helper in 9, sky plane in 1,
old four-slice volume in zero, both final lens shaders compiled new optics.
Actual uniforms confirmed the three distinct weather clock states and cloud
mask quality=1. Spatial cloud mask modulates scenery incident direct light;
the existing vehicle reflection capture sees updated sky, but direct vehicle
BRDF cloud-attenuation parity is not claimed by this patch.

Defaults remain non-Low plus HDR capability for optical chain, regional
LUT on all WRC levels without extra runtime pass; existing cloud checkbox
default true but explicit saved false retained, and Low disables cloud/sky
enhancements. `?photo143=0` opts out of new exposure/bloom/LUT, independent
of temporal/SSR/AO/shadow options.
