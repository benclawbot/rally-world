# Rally World: offline three-process Open World terrain erosion

V104's million-droplet hydraulic bake is preserved exactly: it encoded surface flow/exposure/deposition facies, not displacement. This update additionally displaces the actual 576 km² Open World terrain in the existing shared height lattice with a deterministic, climate-dependent offline bake.

- Source: actual V114 final world terrainHeight samples on the existing 505 × 287, 64 m lattice (144,935 samples), not a synthetic replacement landscape.
- 36 multiple-flow-direction hydraulic transport iterations, 40 prevailing WNW aeolian transport steps, 32 thermal/talus relaxation steps. Hydraulic runoff varies with forest/alpine/desert climate; wind preferentially transports exposed arid and snowy material; thermal relaxes over-steep pairs.
- Road-edge guard starts at 134 m before bilinear expansion (at most 90.51 m corner distance); shoreline/modeled bank, village and map boundaries guarded as well. The actual authored road graph, lane heights, nodes, roads, routes, lakes and lake levels remain unchanged. Tree and prop contacts continue to derive from the amended authoritative terrainHeight / coarse lattice rather than vertical changes to isolated mesh vertices.
- Final signed int8 residual is quantized at 1/16 m, clamped to ±7.5 m, packed with zero-run RLE. Actual geometry interpolation at tile generation is four scalar reads and bilinear interpolation on CPU, with zero branch for protected cells. Same immutable data in main-thread and streamed-worker geography. No additional runtime file requests, draw passes, texture samplers or terrain topology changes. Existing facies shading incorporates modest exposed/deposited relief from existing packed channels.
- Native Mesa GLES evidence is a functional visual regression, not physical device FPS measurement. This is still broad 64 m geomorphology, not scanned terrain or meter-scale gravel erosion; local microdetail remains authored/scanned texture and shader work.

## Reproduce
From tools/audit-v116, with the actual V114 runtime as the source reference:
```sh
node export-dem.cjs PATH_TO/V114_runtime.js world
g++ -O3 -std=c++17 bake.cpp -o /tmp/rw-erosion-v115
/tmp/rw-erosion-v115 world
python integrate.py PATH_TO/current_rally.js PATH_TO/active_worker.js output
node --check output/candidate.js
node --check "output/$(ls output | grep '^world-geometry-worker-')"
node test-world-erosion.cjs PATH_TO/V114_runtime.js output/candidate.js "output/$(ls output | grep '^world-geometry-worker-')"
```
The saved world.q8 payload is the exact deterministic signed grid; source metadata in world.json records the baseline hash. Integrate latest runtime by replacing only the three isolated geometry hooks and worker path; preserve any new rain, snow and finish code.
