# Rally World V139: Copernicus mountain visual elevation pilot

This is real elevation data, not a generated terrain texture or a claim of LiDAR.
The public Copernicus GLO-30 dataset is a **digital surface model (DSM)** (surface of the land including buildings and vegetation), from TanDEM-X observations predominantly 2011–2015. The AWS 2021 public release is used. Horizontal geometry uses WGS84 and source vertical datum is EGM2008. The prior 80m visual terrain and measured/archived physical road height remain unchanged and are retained as fallback.

**Attribution required for every public adaptation:**
produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Official license/attribution: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
Registry and access: https://registry.opendata.aws/copernicus-dem/
COG format/tile edges: https://copernicus-dem-30m.s3.amazonaws.com/readme.html
Citation DOI: https://doi.org/10.5270/ESA-c5d3d65
Accessed 2027-01-02.

## Pilot geometry and packaging

- Selected WRC route archive points and exact geographic origin from V132 manifest; SHA verified. Existing V135 4.7km visual bounds and road data retained; no source route geometry altered.
- 35m maximum lattice spacing, actual native COG heights independently verified using rasterio sample; 1m quantized absolute elevations, signed little-endian two-axis predictor and gzip.
- 100% source coverage. Native source pixel spacing approximately 22–23m east-west at pilot latitude, 30.89m north-south. 35m output is a sampled coarse representation of this DSM, not 35m independent survey accuracy.
- 17-stage baker samples across bordering tiles on original geographic post lattice; handles AWS removal of duplicate south/east posts; exact source provenance/hashes included. No assumed values for missing or denied tiles; if missing, keep V138 80m visual data.
- Sidecar under assets/full-wrc-v139 plus manifest id/path/sha/bytes. Loader fetches selected stage only, in parallel, digest-verified. Worker validates metadata and falls back on malformed/absent data. No extra GPU sampler or scene pass.
- V139 high-res geometry disables legacy synthetic ridge/fractal displacement on actual finer DSM. Added adaptive 32m outer triangles only where measured sub-64m breaklines warrant, capped by stage length, no adjacent inner-grid seam change.
- Preserve all physics/course/road/shoulder geometry. Regional visual building constraints may reduce certain previously valid illustrative placements where new data reveals steep slopes; safe clearance remains authoritative.
- Data visualization PNGs are identical scale, route and lighting but are not game screenshots. Native gameplay evidence (if provided) is separately named.

## Reproduce (from V138 root)
Install isolated requirements: `python -m pip install numpy rasterio pillow`.

`python bake-glo30.py --assets PATH_TO_DIST_ASSETS --root .` creates the two one-tile pilot maps.
`python bake-glo30-mountain.py --assets PATH_TO_DIST_ASSETS --root full-mountain --cache tiles --rallies monte-carlo corsica` creates all 17 mountain maps, deduplicating identical geographic grids.
`python patch-glo30.py INPUT_RUNTIME OUTPUT_RUNTIME INPUT_WORKER OUTPUT_WORKER` applies exact anchors to V138 runtime/worker.
`node --expose-gc --max-old-space-size=900 verify.cjs` tests both pilot builds against original V138 (update relative paths to match your checkout).
`evidence.py` renders source-data hillshade comparisons from the .npz arrays.

This data is an edited DSM, not surveyed route geometry, not historical rally-date terrain, and not a DTM; visual refinements are approximate. No physical laptop FPS claims.
