# Actual source-localized sprig and grass profiles

The pinned actual ProcThreeTree release and archive hashes are unchanged from `REGIONAL-REPRODUCE.md`. This refinement does not use concept images, a generic leaf atlas, or a full-crown photo billboard as the near model. Native generator needle geometry with `branchCards:'off'` is generated offline using deterministic original spruce/pine species recipes. `generate-native-sprig-source.mjs` writes exact source needle edge quads and their parent growth branch IDs; original woody source rings provide a near tree's real branch skeleton. `bake-native-sprigs-volume.py` groups real needles by parent branch, splits larger pine groups along actual principal direction, and projects full source needle sets into five sampled representative local branch silhouettes at three actual azimuths. Each runtime twig cluster uses its original source positions, orientation, size and nearest source silhouette type. This yields genuine source-derived albedo/alpha, projected actual geometry normals (not claiming sample of the source normal map's fine relief), and original UV-sampled ORM. The wood material and geometry derive from source. Near leaves are depth-tested localized cutouts with source-derived transparent pixels, not opaque full-crown plates. Three planes improve volume over the two-plane test. Exact selected near leaf patches form medium geometry, and distant profiles are rendered from matched actual meshes.

A purely selected native individual needle mesh was tested and rejected at ~3,500 triangles because the canopy was too sparse. The generic source crossed card variations retained an artificial curtain appearance. These findings were based on viewed actual EGL output, not imagined appearance. Freeze the localized three-plane winner.

## Regenerate offline

With the same reviewed package extraction and dependencies as the regional kit:

```sh
node generate-native-sprig-source.mjs
python bake-native-sprigs-volume.py
python select-sprig-volume-medium.py sprig-volume-spruce-fine 800
python select-sprig-volume-medium.py sprig-volume-pine-fine 800
python assemble-sprig-volume.py
python render-sprig-volume.py
python render-sprig-volume-impostors.py
node generate-fine-needles.mjs silver-birch-fine
python select-fine-needles.py silver-birch-fine 800
python render-fine-birch-impostors.py
python optimize-grass-clumps.py
python render-dense-grass-impostors.py
```

Spruce near 2,016 tri, pine near 2,400 tri, each medium 800 tri. Native alpha IoU in two orthogonal views spruce .856/.872, pine .882/.882. Birch near 3,260, medium 800; matched native alpha IoU .764/.753. All grass clumps preserve every actual source near blade/root/tip and simplify only folded high-resolution blades to 3 triangles from exact existing vertices. Grass medium 69–75 tri, actual native same-view alpha IoU .705–.732 (old meadow/woodland .292/.323). Test actual gameplay and physical hardware before claiming FPS or photorealism parity; native diagnostics use software GLES. Preserve MIT source notices and original seeds. This is local branch impostoring with real source geometry, not a claim that foliage tessellation or the final game equals ray-traced photography.
