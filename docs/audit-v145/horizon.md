# V145 candidate — optional measured Alpine horizon, Monte Carlo SS09 only

Apply to V144 final source SHA bdb53f9201b36bf8e9cdd59e9a7ebaf1a956d2e80535114a3e536b5fa674c2d7:
```
python patch-horizon.py input-runtime.js output-runtime.js
python patch-horizon-html.py input-index.html output-index.html
```
Resulting runtime SHA 97903574c495b855cac956fcb0dbdfb6bb31d6ca61dbff0bf7376d4da424bea6.
Copy monte-ss09-horizon-mesh.bin.gz to dist/assets/full-wrc-horizon-v144/ and release-manifest.json as manifest.json plus ATTRIBUTION.txt in that directory. Regenerate the normal content-addressed entry, HTML, SW/PWA IDs per existing pipeline. No need to publish offline bake inputs or audit tools on the site.

Existing Advanced checkbox "Measured Alpine horizon" defaults off, persists across reloads, supports keyboard/controller navigation, and only applies to Monte Carlo SS09 after stage restart. Explicit ?horizon144=1 or 0 overrides persisted value. Other stages incur no sidecar request or draw. No crypto, missing, corrupt, seam mismatch or unsupported render path fails closed to prior terrain. Six-second loader deadline. Dense fog or heavy rain suppress this pass in appropriate weather; it uses existing lighting and haze. No added sampler, draw only when active, 14,372 triangles, 264,840 GPU bytes, 184,676 gzip bytes. Exact shared boundary certificate 596 seam vertices, zero height error. Original physical and near geometry unchanged. Only depth cleared after dedicated sky-background horizon pass; original VAO restored.

Measured geographical far elevation for one actual inland stage, not surveyed surface color, not a geographic redesign of Open World, not all-country coverage. Color/treeline/snow inferred. See source attribution and README.md for data extent and provenance.

Native GLES llvmpipe actual-runtime evidence from the V142 pilot (before opt-in gating), with identical actual stage geometry and same camera. Chase valley before/after changes 2,626 pixels only upper 90 rows (2,438 >15 RGB), ridge control is pixel-identical. Roof pair actual same camera audit-only horizon toggle changes 10,523 pixels only upper 101 rows (10,163 >15 RGB), lower 200 rows identical. 25→26 linked programs, no GL errors; no changed original GPU mesh buffer data. Roof native replay 26 programs, zero errors. Shader/geometry implementation preserved in V144 composed optional candidate; run final combined native gate before release. Physical integrated GPU FPS unmeasured.

Final exact V144-composed runtime actual instrumented direct stage startup and offline stage reboot both succeeded, authenticated mesh and actual shader instantiated; real SW cache adapter passed 91 checks and exact SHA match. Instrumented DOM/GL plus native replay is not Chromium or physical-PC FPS. Settings, authenticated stage loader, actual certificate, offline fail-closed cases in included proofs. No publication performed.
