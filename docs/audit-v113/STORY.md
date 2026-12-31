# V113 WRC stage storytelling layer
Reference-led original in-game event furniture: modest numbered marshal checkpoints, thin tape/wooden or steel supports, orange netting in Fafe/Panzerplatte, snow/high-visibility boards, small folding timing shelters (weather-appropriate colours, aluminum roof frame and cross-bracing, operator table, radio and marshals). Uses the original 16-pose rally spectator atlas already shipped; no new images, logos or sponsor marks. Each stage has four hand-chosen landmark targets and adapts to local terrain and existing crowd/forest/road geometry. Alpine cuts and forest banks use compact checkpoint pockets, not excavated artificial flat ground. Existing crowd placements and course packs are unchanged.

## Integration
Run, with the *actual repository checkout* as argument:
```
python tools/audit-v113/apply-story.py /path/to/rally-world
```
Copy this directory into `tools/audit-v113/` if retaining the reproducible source. The apply helper reads its sibling JS file, finds two unique anchors inside the stage renderer and patches only `dist/rally.js`. It runs after terrain height indexing and roadside collision preparation; existing byte offsets remain fixed. The helper is intentionally not idempotent because a second patch is an error. No publishing or entry rehashing is done by it.

## Contract
From repo root, with candidate `dist/rally.js` mounted or available:
```
node tools/audit-v113/test-story.cjs dist/rally.js
# optionally compare to the same post-terrain baseline without this story module:
node tools/audit-v113/test-story.cjs dist/rally.js /path/to/pre-story.js
```
The default reference is the candidate with the story module cleanly removed; the explicit baseline should have the identical terrain/weather/etc patches. All eight course packs are read through actual `RallyStage.parse` and `prepareBackdrop`. Checks: original conditioned terrain/prop byte prefix, grove roots, road, solids, collision shapes/props and IDs, culling ranges, finite new vertices, minimum distance from every road branch, and no duplicate append on renderer rebuild.

Native renderer trace QA (requires the existing V111 GLES harness dependencies):
```
RALLY_CAR=works RALLY_SEAT=chase RALLY_GPU_PROFILE=hardware RALLY_WIDTH=1200 RALLY_HEIGHT=675 node tools/audit-v113/trace-story.cjs 530 /tmp/rally-finland dist/rally.js ouninpohja
python tools/audit-v109/replay-supra.py /tmp/rally-finland
```
Comparison sources are the immutable repo baseline and the candidate with only this module attached. Do not conflate software native rendering with physical integrated-GPU FPS.
