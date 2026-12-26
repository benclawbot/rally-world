# Rally World V82: ProcThreeTree vegetation

The release contains the updated runtime and seven additional files in `dist/assets/`. Existing V81 fallback art is retained. Internal asset build identifiers are independent of the public game release number.

Frozen runtime SHA256: `fc515839b28047827ac2a91ee07283e948800b71bd2dec60e65f6097beb6f021`. Runtime incremental bytes: 7,163,481 (6.83 MiB). Verify every file against release-vegetation-manifest.json. The generated meshes and textures originate in pinned ProcThreeTree v2.27.0, MIT: both bundled MIT notices must be retained. Original base V81 SHA `fcde89108b3a56aba890fcc28830438fbeb245b7188953f5a9e802eb11de16f7`.

New geometry and same-source distant cards are enabled by default across WRC and Open World. `?procTrees=0` selects prior art; one startup catch reloads with that query only after an initial load failure. Existing URL params and anchors retained. No gameplay-time reload. Runtime stores quantized meshes in a gzip sidecar checked against SHA-256 on secure contexts and length universally. New atlas files are hash-addressed. Generated asset license notices included under assets/.

## Authored-source recovery / regeneration

The source integration and packing scripts are in [tools/vegetation-v82](../../tools/vegetation-v82). The deployed assets and packed source manifest are included in the repository. The upstream generator and Three.js dependency are pinned in that manifest. The regeneration pipeline expects the unpacked, deterministic source meshes, manifests and native impostor views generated offline with the upstream tool under `tools/assets-work/`; it does not perform procedural generation at runtime. Generated intermediate mesh sets are not duplicated in the deployment. Python 3 with numpy, scipy, Pillow and Node.js are required.

```sh
python pack-regional-v8c.py ../../dist/rally-fcde89108b3a56ab.js candidate-v8base.js
python bake-regional-v8.py
python optimize-far-v8c.py candidate-v8regional.js candidate-v8c-optimized.js
python add-material-v8-final.py candidate-v8c-optimized.js candidate-v8c-material.js
python stable-fade-v8.py candidate-v8c-material.js candidate-v8c.js
python compact-release-v8c.py candidate-v8c.js release-v8c.js
node --check release-v8c.js
node test-pack-v8c.cjs # against the installed dist runtime and assets
```

Every patch uses uniquely matched expected anchors. For reproducible bit identity use same authoring archive/installed Pillow WebP version. `geometry-tests-v8c.json` validates native foliage packed finite values, model index/range bounds and normalized normals for all 8 WRC definitions and OW. Actual render proof from separate QA, never extrapolate software timings to physical PC frame rate.

## Source inventory
- norway-spruce: 2016 near / 800 medium triangles; sprig-volume-final / sprig-volume-spruce-fine
- scots-pine: 2400 near / 800 medium triangles; sprig-volume-final / sprig-volume-pine-fine
- silver-birch: 3260 near / 800 medium triangles; fine-finished-silver-birch-fine / silver-birch-fine
- english-oak: 1886 near / 590 medium triangles; regional-final / english-oak
- european-rowan: 1458 near / 520 medium triangles; regional-final / european-rowan
- italian-stone-pine: 1862 near / 550 medium triangles; regional-final / italian-stone-pine
- mediterranean-olive: 1530 near / 540 medium triangles; regional-final / mediterranean-olive
- winter-birch: 998 near / 600 medium triangles; regional-final / winter-birch
- mountain-pine: 1650 near / 520 medium triangles; regional-final / mountain-pine
- deer-fern: 400 near / 120 medium triangles; refined / deer-fern
- lady-fern: 372 near / 108 medium triangles; refined / lady-fern
- meadow-grass: 165 near / 75 medium triangles; dense-grass / meadow-grass
- woodland-grass: 165 near / 75 medium triangles; dense-grass / woodland-grass
- bilberry: 136 near / 68 medium triangles; regional-extra-shrubs / bilberry
- common-heather: 128 near / 68 medium triangles; regional-extra-shrubs / common-heather
- rosemary: 136 near / 72 medium triangles; regional-final / rosemary
- arctic-heather: 156 near / 76 medium triangles; regional-final / arctic-heather
- spiny-saltbush: 176 near / 76 medium triangles; regional-final / spiny-saltbush
- century-plant: 372 near / 82 medium triangles; regional-final / century-plant
- dry-tussock: 159 near / 69 medium triangles; dense-grass / dry-tussock

## Matched native gameplay evidence

![Warm regional comparison](warm-before-after.jpg)

![Seasonal regional comparison](seasonal-before-after.jpg)

Native GLES software tests linked 23–25 shader programs without GL errors across four matched regional views; geometry checks passed across all eight WRC stages and Open World. The photos are actual in-game native renderer frames. Performance samples are not measured physical PC frame rates. Thin plants and distant foliage still show some stipple; do not claim photographic parity.
