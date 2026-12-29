# Rebuild V104 terrain erosion from exact V103 source
On the complete Rally World V103 source checkout:
```sh
Q=/tmp/rally-v104-qa
mkdir -p "$Q"
node tools/audit-v104/export-dem.cjs dist/rally-40c2d6e1f2497cba.js "$Q/dem"
g++ -O3 -std=c++17 tools/audit-v104/erosion.cpp -o "$Q/erosion"
"$Q/erosion" "$Q/dem.f32" "$Q/dem.facies" "$Q/erosion.facies" "$Q/erosion.json"
python tools/audit-v104/build.py "$Q/erosion.facies"
node --check dist/rally-9a6a9a5baa7b529e.js
node --check dist/world-geometry-worker-3d896b3e83123d79.js
python tools/audit-v104/pack.py build --receipt docs/audit-v104/static-manifest.json
```
Both runtime and terrain worker carry the identical deterministic packed facies. Preexisting immutable assets and height/contact geometry remain byte-identical. The new entry hash is 9a6a9a5baa7b529e31f4e06c7e9a50b593f55370e45c1e27f4bb2d42f730d270.

For native matched comparisons, use `trace-visual.cjs` with QA_WORLD=1, QA_POSE as an actual recorded game pose, RALLY_HDR_PROFILE=1, RALLY_GPU_PROFILE=hardware, RALLY_WIDTH=800, RALLY_HEIGHT=450, RALLY_SEAT=chase and original world X/Z; use the original or final runtime as the fourth command-line argument. Redstone pose: {"x":4022.68,"z":5078.76,"heading":-1.11986,"kmh":22.8,"weatherElapsed":17.508}. Glacier: {"x":-8148.22,"z":-5571.32,"heading":0.23542,"kmh":11.2,"weatherElapsed":31.508}. Replay native trace with tools/full-damage/qa/replay_damage.py copied to scratch and adapter-only compatibility fixes: ignore isContextLost query after asserting no GL error, save optional attachments only if their texture exists in fbref and sizes. No actual production scene or shader manipulation. See docs/audit-v104.
