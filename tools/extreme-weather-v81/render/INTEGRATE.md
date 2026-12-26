# Controlled V81 real-time extreme-weather prototype
Base source must be V80 SHA256 33ea156c3991f474d5c39f8f4445c26ef128f9050e1cbcf8e567ac6ef2bf3d1c.
From tools/extreme-weather-v81 root (copy the original renderer module before installing the first iteration):

```sh
cp render/extreme-volume-8fa2.js render/extreme-volume.js
```
1. Copy exact V80 JS to render/fields.js.
2. python tornado/install.py render/fields.js
3. python haboob/install_haboob.py render/fields.js
4. python render/install_extreme_renderer.py render/fields.js render/candidate.js
5. python haboob/patch_haboob_preview_gate.py render/candidate.js ../../dist/rally-33ea156c3991f474.js
6. node --check render/candidate.js
Expected candidate: 8fa2bc019e391460934bf2d475f3fc1f80760bbe2b0934b6f24b9a56898c2290. The opt-in URL mode=world&extremeV81=1 enables both fields and renderer. Exact original default physics/air rendering and original material storm shaders retained otherwise. No production source mutation/publication.
Single shared reduced-res volume pass (max 480x270 integrated or 640x360 desktop), AABB scissor/culling, at most 20/24 tornado or 14/20 haboob samples; lower narrow funnel/upper cloud attachment intervals share same total fixed cap. One color-only depth-aware premultiplied RGB composite; original semantic alpha and depth unchanged. Optional bounded 96 tornado physical near particles actual depth. Haboob enhances existing air-weather draw. Uses actual resolved Nn chase or It cockpit outside scene depth, exact world inverse, texture restoration. No per-material storm marches in prototype, no texture uploads every frame, original scene resolution unchanged. Both source fields and composite shader compile linked in native EGL (compile_smoke.py). Physical hardware FPS unverified, actual independent world QA and motion gates separately pending.

Final tornado source SHA256 ff910c8b52e74ca6cb8823cccaaeb88b8530dcdaa0ce911aea398fc6c4c83514, broader layered storm deck. Exact shader native compile PASS. CPU optical scissor/conservative cull check PASS 114688 points in 28 boxes using real captured camera matrices (controlled terrain base): 40629 visible sample points inside projected rect, no false negatives. See test-optical-bounds.cjs and optical-bounds.json. Independent real rendering/motion evidence separate.
