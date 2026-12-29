# V104 terrain erosion experiment (unvalidated candidate; not production)
This branch preserves the deterministic authoring scripts after the cloud machine reset. It does not contain a deployable candidate yet.

On the complete V103 Site checkout, overlay tools/audit-v104/{export-dem.cjs,erosion.cpp,build.py}. Then from checkout root:
```sh
Q=/tmp/rally-v104-qa
mkdir -p "$Q"
node tools/audit-v104/export-dem.cjs dist/rally-40c2d6e1f2497cba.js "$Q/dem"
g++ -O3 -std=c++17 tools/audit-v104/erosion.cpp -o "$Q/erosion"
"$Q/erosion" "$Q/dem.f32" "$Q/dem.facies" "$Q/erosion.facies" "$Q/erosion.json"
python tools/audit-v104/build.py "$Q/erosion.facies" --candidate "$Q/candidate.js"
node --check "$Q/candidate.js"
```
Original compute ran 1,000,000 droplets / 21,080,707 integration steps, changed 144,901 existing material cells, held scratch displacement <=4.81m, sediment residual -0.0001375. The scratch heights were never exported. Actual baseline native GLES trace used original production geometry, linked 25 programs and 12,654 GL commands without error. No candidate shader rendering, visual QA, or target FPS result has yet been completed. Preserve the V103 baseline and do not release until validated.

Reproduce actual canyon before/after native traces: QA_WORLD=1 RALLY_HDR_PROFILE=1 RALLY_GPU_PROFILE=hardware RALLY_WIDTH=800 RALLY_HEIGHT=450 RALLY_SEAT=roof RALLY_CLOCK=0 RALLY_CAR=works WORLD_X=11100 WORLD_Z=4750 node tools/lamps-v79/trace_world_lamps.cjs 0 "$Q/canyon-before" dist/rally-40c2d6e1f2497cba.js
and repeat the same with "$Q/candidate.js" and canyon-after. Replay with tools/full-damage/qa/replay_damage.py copied to temporary QA path and add the two adapter-only fixes: ignore WebGL's isContextLost query after assert geterr()==0 (no native rendering state changes); when saving optional diagnostic attachments, only save when txref[unit] is in both fbref and sizes. Real scenario screenshot is -normal-scene.png.

If comparisons and regression tests pass, run build.py again without --candidate, stage exact V103 ledger + new entry using versioned pack.py adapted from V103 (no other paths changed). Retain old immutable runtime.
