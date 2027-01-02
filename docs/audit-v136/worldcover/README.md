# Rally World WRC regional land-cover grids

Derived visual-only 50m categorical grids from the **ESA WorldCover 10 m 2021 v200 map**, sampled using the existing V132 route packs and the local equirectangular projection used by the V135 terrain tool (Earth mean radius 6,371,008.8 m).

- One compressed JSON sidecar per complete WRC stage.
- Bounding box matches the route's x/y extent with a **4,700m apron**. Near/far visual geometry can look up land-cover classes using the same local XY coordinates as the terrain; no new physical roads, elevation, collision, water, spawn, or grip rules.
- `width`, `height`, `minX`, `minZ`, `maxX`, `maxZ` describe inclusive sample centers, with x eastwards and z northwards. `values` is row-major uint8 encoded in Base64; the first row is southmost and first column westmost. A cell was sampled from the exact nearest native-resolution WorldCover source pixel, not from a synthetic map. Data is compressed as deterministic gzip. `coverage` is the valid-class fraction.
- `manifest.json`: stage id -> sidecar path, SHA-256, compressed bytes, grid size, bounds, coverage, and actual per-class histogram.
- Category code meanings: 0 no data/unknown; 10 tree; 20 shrub; 30 grass; 40 cropland; 50 built-up; 60 bare/sparse vegetation; 70 snow/ice; 80 permanent water; 90 herbaceous wetland; 95 mangroves; 100 moss/lichen.
- 2021 satellite class mapping is an **approximation for 2019 and 2020 rally visuals**; not a stage-period ground survey. Individual buildings and trees are not traced; use class weights to modulate procedural composition. Preserve the weather/season palette for the rally (e.g. winter Sweden). These visual classes must not modify gameplay.

## Attribution and license

Source: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.

Zanaga et al. (2022), ESA WorldCover 10 m 2021 v200. DOI: https://doi.org/10.5281/zenodo.7254221

License: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
Official data page: https://esa-worldcover.org/en/data-access
AWS COG public source: https://registry.opendata.aws/esa-worldcover-vito/index.html

The derived grids are clipped, resampled categorical classifications and retain the above attribution. Public redistribution/adaptation under CC BY 4.0 is permitted with credit and indication of changes.

## Regenerate

In an isolated Python environment install `numpy rasterio`. Execute `python bake-worldcover.py --root <workspace>`; native raster reads default to cached official compressed 3° x 3° tiles, bounded by `--cache-limit-mib`. Point `--root` at a disposable directory; no game repository or installed files are changed. `--remote` chooses direct COG range reads where GDAL's TLS trust is configured. The cloud environment's GDAL HTTPS range reader had a self-signed-certificate-chain error, so the run cached official files using normal verified Python TLS downloads and read the local COGs instead. No TLS verification bypass. Route packs are SHA-256 validated against Rally World's published manifest.
