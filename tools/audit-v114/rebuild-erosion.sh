#!/bin/sh
# Reproduce offline erosion field and isolated runtime from exact retained V113.
set -eu
ROOT="$(pwd)"
OUT="${1:-/tmp/rally-v114-erosion-rebuild}"
mkdir -p "$OUT/scene/dist" "$OUT/bake-input"
for name in rasterize.cpp erosion.cpp export-grid.cjs erosion.py integrate.py; do
 cp "$ROOT/tools/audit-v114/$name" "$OUT/$name"
done
cp "$ROOT/dist/rally-8be07272451bed04.js" "$OUT/scene/dist/base.js"
if [ ! -e "$OUT/scene/dist/assets" ]; then ln -s "$ROOT/dist/assets" "$OUT/scene/dist/assets"; fi
cd "$OUT"
g++ -O3 rasterize.cpp -o rasterize
node export-grid.cjs
g++ -O3 erosion.cpp -o erosion
python erosion.py
python integrate.py
echo "Rebuilt candidate: $OUT/scene/dist/candidate.js"
