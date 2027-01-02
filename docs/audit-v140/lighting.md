# V140 WRC light/atmosphere audit
Independent candidate based on the exact V139 runtime `rally-v139-final.js`. No shared runtime changed. Two bounded dry-tarmac changes are delivered separately from terrain/vegetation/material improvements.

## Cause identified
The V139 full-WRC stage manifest maps all eight Corsica stages and seven Monte Carlo daylight stages (plus dry Spain/Germany tarmac) to the older German lighting profile. Its weather begins at 67% cloud, 14:00, sun altitude high, ambient sky (.591,.666,.718), direct solar (.471,.447,.401), and fog .08. The high indirect-to-direct ratio masks slope orientation and terrain/canopy shadows. The legacy clear-stage atmospheric ramp also saturates then attenuates again with distance (air amount multiplier decreases beyond 220 m). At the same weather, Portugal has a much stronger directional solar term; V139's own native contact sheets show that difference.

## Exact changes
- **Angular irradiance redistribution** in `RallyStageWeatherV124.sample()`: only `stage.fullWrc && typ==='ger'`. Uses the existing continuous daylight, cloud and precipitation state to shift a bounded fraction of hemispherical ambient irradiance toward the warmer direct solar beam. Existing sun vector, actual shadow map, weather clocks, sun altitude, cloud cover, fog value, wetness, snow cover, grip, weather arrival and all other simulation fields remain exact. Not a global exposure/saturation/contrast filter. No added samplers, textures, draw calls, geometry or asset changes.
- **Dry air** in `RallyStageWeatherV124.shade()`: only the same full-WRC tarmac path. The existing atmospheric single exponential takes a smooth weather-gated extinction interpolation and monotone dry-air distance ramp. Existing height-layer integration remains authoritative. Dry clear extinction asymptotes continuously; no distance LOD switch, noise or temporal flicker, no additional samples or exponential calls. If actual precipitation, dense fog or darkness closes the dry gate, the pre-existing optical formula returns exactly (night Monte Carlo and unrelated stages remain untouched).
- This is a calibrated real-time approximation using existing lights and atmosphere, not measured meteorology or path-traced photometry.

## Reproduction
From the workspace containing `rally-v136-cloud` and `rally-v140-light`:
```sh
python rally-v140-light/tools/patch-light.py rally-v136-cloud/dist/rally-v139-final.js rally-v140-light/rally-v140-light.js
node --check rally-v140-light/rally-v140-light.js
node rally-v140-light/tools/test-light.cjs > rally-v140-light/proof/weather-test.json
python rally-v140-light/tools/capture.py
python rally-v140-light/tools/verify-images.py
```
Installer has exact single-match source anchors; candidate SHA-256 `cd5edd3daaf0f0f4309d570c66b91df898340c53e1e87a7762794d7a098a5a30`. Optional `--light-only` omits dry-air adjustment for isolation; combined candidate is the tested/recommended one.

## Verification
- 316,888 real production weather sample comparisons over actual manifest stages/legacy weather profiles and 900 seconds at 4Hz. **All non-light fields bit-for-bit equal.** 288,932 nonactive samples have unchanged lighting, 27,956 altered with maximum 19.34% rise in combined irradiance (not brightness/exposure in RGB). Largest additional light change in a quarter-second sample step 0.012093.
- 17,507 analytic dry-air checks over 0–10km and seven ray inclinations (existing integrated terrain-height layer) verify monotonic opacity and bounded maximum distance step .000729 per 4 m.
- Native actual GLSL GLES3 software reproduction at 640×360 HDR uses real scene commands, actual full-resolution textures, original geometry and same camera/driver/route point. Corsica SS08 chase: 25 linked programs, 3416 commands in both versions, zero GL errors. Whole-frame luma standard deviation +6.5%; mean chroma +15.1%. Fixed distant valley crop luma p90−p10 rises .22058 → .25018 (+13.4%), mean chroma .08768 → .10562 (+20.5%). This shows clearer landscape differences from irradiance and reduced haze; pixels/terrain are not invented or color-graded offline.
- Monte Carlo SS01 genuine night chase: 25 programs, 3442 commands in each version, **230,400/230,400 RGB pixels identical**. Headlights, dark sky/road, and snow/night conditions retained.
- Monte Carlo SS14 daylight **behind-seat**: 25 programs, 1888 commands both versions; roof designation deliberately corrected because original one-frame trace helper maps the roof request to behind-seat. Actual chase comparison reproduced separately.
- Native software renderer is Mesa llvmpipe; not a hardware FPS, physical device or final release proof. No claim that this two-change patch alone achieves the requested overall photorealistic result.
