# Rally World: actual procedural regional vegetation (ProcThreeTree v2.27.0)

This kit is generated from MIT-licensed ProcThreeTree / TreeGen Studio release v2.27.0, commit `1f01a078431417b9f16c0e23292354a81f133fa9` (https://github.com/SamG-Coder/ProcThreeTree/tree/v2.27.0). The official package digest is `13b600438135fff019bdd8504414f79c356e66e4aff1141031bb6476030f534e`; the separately pinned Three 0.187.0 tar digest is `ff540832ded0cfe919764d24a3d88f3e2a05f23303f876423e4f893841e90728`. No imported external assets, generated image substitutes, unreviewed install hooks or browser dependencies are needed. Preserve upstream license notices (copied in `regional-final`).

The kit uses actual upstream seed-based species recipes, native bark and leaf PBR textures, Z-up game coordinates and indexed source-mesh data. The near mesh stays intact when selecting lower detail foliage. The optimization chooses exact original leaf patches by greedy alpha-cutout union coverage over 8 view directions. Woody low meshes sample existing growth rings, not unrelated surrogate geometry. Century Plant uses actual source curved rosette surface samples and rounded near leaves. `manifest.json` stores full recipes, per-part bounds, triangle count, hashes and LOD validation. Near/medium far-impostor images are straight native EGL renders of those exact meshes; tree row0 is ground, groundcover row0 plant top. Texture origin metadata in each manifest must be obeyed.

## Offline rebuild

1. Obtain the reviewed package versions `threejs-tree-gen-2.27.0.tgz` and `three-0.187.0.tgz`. Hash both against the above values. Extract `package/` files into `node_modules/threejs-tree-gen/` and `node_modules/three/` using safe path-validated extraction; no `npm install`, no hook scripts. Obtain the pinned package archives from their official package distribution and verify the digests.
2. Use Node.js and Python with `numpy`, `scipy`, Pillow; native proof requires EGL/GLES3 (Mesa software rendering acceptable for shader/asset diagnostics, not physical hardware FPS claims).
3. Run from this directory:

```sh
node generate-regional.mjs
while read -r model budget; do
  python select-regional-leaves.py "$model" "$budget"
done <<'BUDGETS'
english-oak 590
european-rowan 520
italian-stone-pine 550
mediterranean-olive 540
mountain-pine 520
alpine-spruce 540
norway-spruce-compact 520
scots-pine-compact 520
silver-birch-compact 560
rosemary 72
big-sagebrush 78
arctic-heather 76
spiny-saltbush 76
dwarf-birch 78
BUDGETS
python assemble-regional.py
python render-regional.py
python render-regional-impostors.py
python render-regional-tuft-impostors.py
```

4. To test, verify per-model vertex/index SHA256, finite positions/normals/UV/colors, valid triangle indices; the assembly step validates hashes and budgets. Ensure the two-view impostors align in physical size with their medium mesh. Native renders should show no GL errors and nonempty subjects. Prove actual in-game visuals and capture CPU/GPU times across region and WRC modes before release; the native diagnostic is not a gameplay FPS measurement.

## Art and budget notes

Near trees ≤1,886 triangles, medium ≤600. Ground plants medium ≤82. Compact conifer profiles sacrifice some twig detail to meet budget. Prefer fuller alpine spruce or the prior richer near spruce as visual accents rather than making all forest crowns identical. The selected oak, rowan, umbrella pine and olive offer distinct natural branch and canopy shapes; use seeded rotations/scales and biome-aware site placement, not forced historical tree silhouettes. Snow deposition should be applied by actual world weather/terrain material data; the winter birch is genuinely leafless. Keep large shrubs rare, grass clumps short, preserve clearings and road sight lines. Do not increase density indiscriminately; instancing, alpha coverage, distance and draw budgets matter together. For extra older shrub/grass profiles built before this pack, `extra-tuft-impostors` contains their actual source-view textures; their near/medium alpha overlap is weaker than this new pack, so use matched stable cohort and consider actual refined replacements.
