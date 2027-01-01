# Rally World V128 — continuous driving cameras and physical terrain relief

## Camera
C/controller camera control still cycles the same four saved views: rear chase → first person → behind-driver wide interior → roof → rear chase. The same presentation system applies to Open World, all WRC stages and manual replay views. It does not change steering, suspension, transmission, car shape, settings or saved race times.
- Camera position, quaternion orientation, optical field of view and near plane interpolate in current chassis coordinates. Target remains attached to the car; no interpolation through an old world position on recovery.
- Interior→interior approximately 0.48s, exterior→exterior 0.76s, interior↔exterior 1.12s. The mixed transition moves through a common forward point beyond the windshield so separate interior/exterior meshes do not require two scene renders.
- Driver head visibility follows eye position; near-plane-safe glass effects disappear as the eye passes the physical windshield. Camera travel does not introduce extra speed motion blur. Mirrors use the moving camera matrix.
- Rapid changes start from the last displayed pose. Map/vehicle reset, recovery and replay seek intentionally do not interpolate across teleportation. Automatic cinematic replay shots retain their authored cuts.
- Verified 28,800 interpolated pose frames covering all 12 directed view pairs, three aspect ratios, seven selected vehicles in Finland and one Open World fixture; exact original frame object immediately after each transition, rapid reversal and recovery tests. Real input-entry fixture exercised C while driving for 320 frames; all four camera modes returned to expected endpoints and passed the 32 texture-slot limit. Actual native EGL rendering: 53 matched transition images in Fir Pass and 53 in Open World, 25 and 27 linked programs respectively, no GL errors. These are software/native QA fixtures, not measured performance or comfort on the owner's integrated graphics.
- The first trial revealed projected ceramic windshield artifacts when camera moved outside; corrected through physically gated optical blending before final test.

## Terrain
See [erosion audit and reproduction](../../tools/audit-v128/erosion/EROSION-V128.md). V114/V115 contained physical offline erosion, but previous remote skyline was 128m and smoothed; now Open World uses the same 64m DEM as terrain tiles and stronger physically transported relief, including hydraulic runoff, wind transport and thermal talus settling. No new per-frame terrain simulation, shader pass or texture unit. Road and shore samples remained exactly unchanged. Eight WRC authored stage geometry residuals are strengthened, but stage-specific photographic remote panoramas remain images without physical elevation; replacing those distant hills requires a distinct elevation reconstruction.

## Clean checkout
V127 live Open World atlas SHA256 verified. The GitHub source atlas is split into four chunks; release validation now assembles and hash-checks it before boot and acceptance checks when absent. Exact reconstruction independently validated, no texture substitution. 

Combined final build: actual Sweet Lamb camera-transition rendering linked 25 shaders and submitted 37,480 GL commands without errors; production entry test verified 320 frames.

Matched Open World fixed-route software GLES run at 960×540: V127 14.67 FPS (68.18ms), V128 erosion candidate 14.53 FPS (68.82ms); median draws 54→55, triangles 298,235→300,277, zero GL errors. Only six measured frames; no physical-device result. Matched screenshot shows the protected valley slopes still quite broad, so not a claim of photorealistic mountain reconstruction.
