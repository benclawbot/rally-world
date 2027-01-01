# 80 full-length historical WRC rally route reconstructions

Research and data-generation inputs: nine official public WRC map archive endpoints, at
`https://webappsdata.wrc.com/web/obc/kml/{slug}.xml`, with
`montecarlo_2019 finland_2019 sweden_2019 portugal_2019 spain_2019 france_2019 germany_2019 wales_2019 estonia_2020`.
Original KML archive files are research inputs only and are not part of the distributable
game data. Stage identity and route coordinates describe historical geographic facts;
this local metre reconstruction does not claim exact surveyed racing lines or exact
timing controls. Archive routes have differing source vertex densities; gaps are
linearly reconstructed to approximately 20m maximum spacing, so in sparse sections
corners may be approximated. Where official stage and archived map distances differ,
the full archived trace is retained (no arbitrary time-compression or truncation).
Check applicable archival data rights before public redistribution. The raw
archive, its icons, metadata and proprietary styling are not shipped.

Data source for elevations is [Mapzen Terrain Tiles on AWS Open Data](https://registry.opendata.aws/terrain-tiles/).
All 454 needed zoom 12 Terrarium PNGs were fetched, decoded to metres from RGB,
and sampled for the route and surrounding terrain apron. 100% of all sample
locations were covered; this is a regional DEM mosaic and **not** independently
verified high-resolution LiDAR. Route vertical profile is lightly smoothed over
~20m; road height can deviate from ground DEM due to slopes, bank pixels, bridges,
and historical road changes. Game runtime should constrain road grade where coarse
DEM appears to sample a steep adjacent hill; terrain grid should remain original.
Raw source imagery is not redistributed here; each stage has compressed quantized
derived height samples covering its route bounding box plus a 1.5 km apron.

Attribution: Mapzen Terrain Tiles. European terrain incorporates EU-DEM / Copernicus
data funded by the European Union. Norway: Kartverket. UK: Environment Agency,
2015. SRTM / GMTED2010 terrain: United States Geological Survey. The full source
attribution conditions are at [Terrain Tile Attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
Format documentation: [Terrarium / Web Mercator](https://github.com/tilezen/joerd/blob/master/docs/formats.md).

Route names independently researched where archives list only stage numbers:
[Monte Carlo 2019 Toyota itinerary](https://toyotagazooracing.com/wrc/report/2019/01/index_test/);
[Corsica 2019 Toyota itinerary](https://toyotagazooracing.com/wrc/report/2019/04/index_test/).
The itinerary fact for Monte Carlo SS3 is that the first competition run was
cancelled; the corresponding physical route was used by SS6. The 80 routes
represent unique studied physical traces at least 5 km long, not all repeated
runs and superspecials in these historical editions.

## Reproduction

Python 3 with NumPy, Pillow and SciPy. Run the following in a temporary work
folder, keeping original map archives and cached terrain tiles out of the
public distribution:

1. python download-routes.py
2. python build.py

`dist/full-wrc-rallies.json` is the compact manifest. `dist/routes/<id>.json`
stores each stage on demand; `dist/full-wrc-stages.json` is the optional
combined research/debug export and need not be shipped. Route points are
[x east, z north, absolute height] in metres, local origin lon/lat. Terrain
grid is raster row-major south-to-north with x east, signed little-endian
16-bit elevations in metres encoded base64. Inclusive min/max bounds define
grid point spacing. The manifest contains approximate displayed stage length,
source trace maximum gap, native source vertex count, 121-point map/profile.

## Validation

80 unique stage IDs; 9 rallies; 1,463.066 km total route distance; 144,248
finite, non-duplicate path points; 468,739 DEM grid samples; all points within
terrain bounds; max interpolated segment length 20.752m. Every stage has full
DEM coverage and complete terrain data. Shortest Great Orme 5.103km; longest
Castagniccia 47.096km. Native hardware performance and race finish behaviour
must be checked by the game integration team.
