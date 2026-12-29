# Open PTY

Read [contributor rules](AGENTS.md) and [source clearance](SOURCES.md) before using any references. The [adaptive trial](PILOT.md) remains isolated.

See [the six-bucket plan](NEIGHBORHOODS.md), [coverage and work queue](QUEUE.md) and [Mapillary reference guide](MAPILLARY.md).

Explore Panama City in a standalone Three.js map. Start over the bay, then
visit Plaza Mayor, Avenida Balboa, downtown or Punta Pacífica. Drag to pan,
right-drag to orbit and scroll to zoom. On touchscreens drag with one finger
or use two to orbit and pinch. Select a building for its height basis and
source. The compass faces north on click. The scale approximates horizontal
distance at the camera target.

Open **City tour & districts → Panama City tour** to visit five sights
in order. The links use stable OSM way IDs. Click the tower, façade or
deck to inspect its height basis and source.

| Stop | Direct link |
| --- | --- |
| F&F Tower | `/#w383703904` |
| JW Marriott Panama | `/#w886544488` |
| Catedral Basílica | `/#w140348509` |
| Puente de las Américas | `/#w147612377` |
| Puente Centenario | `/#w147612785` |

**Calidonia Sur** opens at `/#C1-calidonia-sur`. See the palm median
from `/#street-ecuador` and the Balboa frontage from `/#street-balboasur`.
Compare [Destiny, the café, Element and Atalaya](models/skyline/sur.md)
to the existing Rivage tower. The [source register](SOURCES.md#checkpoint-27)
separates mapped dimensions from inferred details and records the two
verified Mapillary photographs.

**Avenida Balboa** opens at `/#C1-avenida`. Inspect [five buildings and
the pedestrian crossing](models/skyline/balboa.md) from the air or start
along the sidewalk at `/#street-balboapoint`. The 196 m height of Yacht
Club comes from OSM. The other four heights use mapped levels.
See [the source register](SOURCES.md#checkpoint-26) for the scope of
this replacement and outstanding historical holds.

**Cinta Costera park** opens at `/#C1-cinta-calidonia`. Walk the promenade
with `/#street-cinta-paseo`, see the monument at `/#street-cinta-balboa`,
or visit `/#C1-cinta-fuente` and `/#street-cinta-mirador`.
[The five park sections](models/skyline/cinta.md) have separate Blender
scenes and GLBs, shared terrain and estimated planting and finishes.

**Calidonia** opens with `/#C1-calidonia`. Inspect the [Archivo Nacional](models/skyline/archivo.md)
from above with `/#C1-archivo` and at the gate with `/#street-archivo`.
Visit the [Lotería Nacional](models/skyline/loteria.md) from above at
`/#C1-loteria` or along Calle 31 Este at `/#street-loteria`. The roof is
tagged at 90 m. The antenna tips and the archive height are estimates.

**Bella Vista** is under **City tour & districts → Avenues and transfers**.
Open [Parque Urracá](models/skyline/urraca.md) with `/#C1-urraca`,
`/#C1-balboa` or `/#C1-ramp`. See [Torres Miramar](models/skyline/miramar.md)
from the bay with `/#C1-miramar` or its entrance with `/#C1-miramar-entry`.
The two mapped 55-level towers share a nine-level podium. Height, street
details and bridge grade are estimates. See [sources](SOURCES.md#checkpoint-23).

**Avenues and transfers** also opens the [checkpoint 12 views](AVENIDAS.md)
of P.H. Yacht Club, the Balboa and Sur viaducts, two Corredor Norte
interchanges and Pan de Azúcar station.

**Pacora and Cerro Azul** opens the [checkpoint 11 views](PACORA.md)
of the eastern Panamericana, Las Garzas, Calle San Martín and the highlands.

**Chagres and the north** opens the [checkpoint 10 views](NORTH.md)
at the Transístmica and Autopista Panamá–Colón bridges, Cinta Norteña,
Calzada Larga and a sample of the southern Lake Alajuela shore.

**High-rise districts** opens [six paired street and skyline views plus eight wider views](SKYLINE.md).
Inspect [Ocean Two beside Vitri](SKYLINE.md#22--ocean-two),
[The Point beside Punta Roca](SKYLINE.md#21--the-point),
YOO and Global Bank or select a mapped tower
and its podium separately in Coco del Mar and eastern Santa María.

**San Miguelito and hillsides** opens the [checkpoint 09 views](TRANSIT.md)
at Los Andes and Villa Lucre stations and the mapped Samaria stairways.

**Paitilla and El Dorado** opens the [checkpoint 08 views](WEST.md),
including the western Corredor Sur tunnel, La Amistad interchange,
Megapolis Hotel Panama and Supercentro El Dorado.

**Eastern Metro and airport** opens the [checkpoint 07 views](EAST.md)
including Don Bosco, 24 de Diciembre, Tocumen Terminal 1, its T2 connection
and Corredor Sur access. The [native asset ledger](models/native.json)
gives Blender and GLB paths, anchors, heights and footprint ownership.

Select **Vía Centenario** to follow the road from Arraiján Centro into
Panamá. Choose La Paz for the through overpass or Tumba Muerto for the
actual interchange ramps. Both directions have a road view, an overview
and a distance slider. See [corridor bookmarks and evidence](CENTENARIO.md).

Open **City tour & districts → Stadiums and crossings** to see the two
stadiums, the lower Río Abajo, the Corredor Sur viaduct and an interchange
on Corredor Norte. [Coverage, sources and view IDs](CORREDORES.md)
distinguish the detailed sections from the full motorway traces.

## Run locally

Use Node 24 with npm and a WebGL 2 browser. The generated map is included.
No API keys, remote basemap or imagery services are needed.

```sh
npm ci
npm test
npm run dev -- --port 5178 --strictPort
```

Visit http://127.0.0.1:5178/. In a second terminal run `npm run capture`
with Chrome installed. Playwright Core visits each camera on desktop and
emulated mobile, logs render counters and writes local PNGs in
`.cache/preview/`. Set `PTY_URL` to test another local port. Run
`npm run build` for the static site in `dist/`, served at the domain root.

## Rebuild the geography

Use Python 3.12 and uv. Run from the repo root.

```sh
uv venv --python 3.12 .cache/venv
uv pip install --python .cache/venv/bin/python -r requirements.txt
.cache/venv/bin/python scripts/download.py
.cache/venv/bin/python scripts/city.py regional
.cache/venv/bin/python scripts/terrain.py
.cache/venv/bin/python scripts/corridors.py
.cache/venv/bin/python scripts/inspection.py
.cache/venv/bin/python scripts/routes.py
.cache/venv/bin/python scripts/centenario.py
.cache/venv/bin/python scripts/corredores.py
.cache/venv/bin/python scripts/east.py
.cache/venv/bin/python scripts/west.py
.cache/venv/bin/python scripts/hills.py
.cache/venv/bin/python scripts/worldcover.py
.cache/venv/bin/python scripts/north.py
.cache/venv/bin/python scripts/test_north.py
.cache/venv/bin/python scripts/pacora.py
.cache/venv/bin/python scripts/test_pacora.py
.cache/venv/bin/python scripts/avenidas.py
.cache/venv/bin/python scripts/test_avenidas.py
.cache/venv/bin/python scripts/test_centenario.py
.cache/venv/bin/python scripts/test_corredores.py
.cache/venv/bin/python scripts/check.py
.cache/venv/bin/python -B scripts/skyline.py
.cache/venv/bin/python -B scripts/lake.py
node scripts/check_sources.mjs
npm test
```

The downloader reuses one ignored Panama PBF, checks the provider's MD5
before replacing it on `--refresh`, limits downloads to 100 MiB and
reserves that space against a 512 MiB cache cap. The live extract changes
daily. The [dated Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
is recorded in the [source register](SOURCES.md). Match the SHA-256 and replication timestamp in
[the ledger](public/city/manifest.json) for the same input. A newer PBF
will produce different data. Recheck replacements and coast before publishing.

Each tile covers 2 km × 2 km. The origin is WGS84 longitude −79.52,
latitude 8.97. X = (lon + 79.52) × 109967, Z = (8.97 − lat) × 110601.
Y is up, in metres. Buildings use relative heights and the bridges use
estimated elevations above sea level. This local approximation is
intended for visualization. Longitude scale varies away from the origin.
Tile coordinates floor X and Z divided by 2000. Polygon rings are open
arrays of [X, Z] in global metres, exterior first followed by holes.

- Land is polygonized from directed OSM coastline ways and the frame.
  Land lies to the left of travel. Vegetation and inland water come from
  tagged areas. These three layers are clipped to the grid.
- Roads store [way ID, approximate class width, bridge flag, points].
  The base tiles skip highway areas and tunnels tagged yes. The Canal
  crossings, detailed Vía Centenario and selected Corredor sections have
  individual bridge profiles. Other street widths, deck lifts, junctions
  and grade separation are schematic.
- Buildings store [OSM reference, height in metres, basis, rings]. A w
  prefix denotes a way and r a relation. The centroid assigns the tile.
  Explicit height tags in metres or feet take precedence, then
  building:levels × 3.2 m, then type defaults in scripts/city.py (6 m
  for unknown types). OSM tags may themselves be estimates. The [part compiler](SKYLINE.md)
  refines 172 outlines through checkpoint 17. Rivage now uses a Blender model. Other generic extrusions omit setbacks and roof shapes. The terrain grid sets the base.
- The viewer suppresses the union of landmark replacement IDs. Independent
  [skyline](models/skyline/README.md) and [Casco](models/casco/README.md)
  modules export build(THREE) with ground-centred Groups, WGS84 coordinates,
  height and references. These are interpretive models. Reuse this interface
  or invert the coordinate formulas for a future exporter. No external
  city engine or checkout is required.

## Terrain and Canal crossings

Explore the [San Francisco waterfront and Pedro Miguel lock approaches](TERRAIN.md#18--local-foundations)
at `/#H2-francisco`, `/#H2-wing`, `/#Z3-pedro`, `/#Z3-gates` and `/#Z3-upper`.

[Export the complete 50 m elevation map](TERRAIN.md) and see the EGM2008
datum, shoreline checks, modelled grades and bridge clearance limits.

Use **City tour & districts** for the package overviews, two road-axis views
per sample, and special inspections. Open a direct link with
`/#Z2-deck`, `/#Z4-channel`, `/#S4-1` or `/#view-8`. For the full inspection
run `npm run build`, then `npm run preview -- --port 4178 --strictPort`.
In another terminal run `node scripts/inspect.mjs` or specify individual
views, for example `node scripts/inspect.mjs Z2-deck Z4-deck`.
Captures are local and use an emulated mobile viewport.

Two [Copernicus GLO-30 cells](https://copernicus-dem-30m.s3.amazonaws.com/readme.html)
cover the region. [Source URLs, SHA-256 and grid dimensions](public/relief/grid.json)
are recorded with the resampled grid. The source is a surface model.
A low percentile over 5 × 5 source pixels and weighted smoothing reduce
rooftops and vegetation. Flat water is preserved where detectable. The 50 m
grid stores unsigned decimetres and is interpolated on shared triangle edges.
Trees, roofs and cuts still affect the relief. Estimated airport and landmark
pads and a 240 m transition at deck endpoints adjust it in the viewer.
A separate OSM layer in public/corridors.json contains airport surfaces,
above-ground rail alignments, wetland and mangrove polygons.

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
[Copernicus DEM terms and product description](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM).
The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

The [Las Américas](models/skyline/bridge.js) and
[Centenario](models/casco/bridge.js) sources document reconstructed spans,
deck grades and estimated tide or canal levels. Render each bridge once on
the sea datum. The [registry](src/models.js) suppresses the corresponding
road and footway ways. The rendered ground and water approximate a fixed
state. They cannot establish clearances, tidal conditions or safe routes.
[Connectivity checks](routes.json) use OSM nodes, directions and access
tags. They check static turn restrictions and exclude gated or restricted
segments. They cannot account for live conditions or all conditional rules. The
Centenario east samples are separate nodes on opposite carriageways.

See the source and assumption notes for [Biomuseo](models/amador/README.md),
[Panamá Pacífico](models/pacifico/README.md), [Arraiján](models/arraijan/README.md),
[Miraflores chambers](models/locks/README.md), [visitor centre](models/casco/mirador.md), [Tocumen](models/tocumen/README.md)
and [Panamá Viejo](models/viejo/README.md).

## Metro

Visit `/#S1-transfer`, `/#S1-viaduct` and `/#N1-station` for the first two
custom sites. The [San Miguelito](models/skyline/station.md) and
[Villa Zaita](models/casco/station.md) notes credit the reference material.
Run `node scripts/inspect.mjs S1-transfer S1-viaduct N1-station S1-1 N1-1
S3-line E2-line E2-close E2-pedregal C3-line E3-rail N2-1 N2-2` against the preview for a
targeted desktop and phone check.

The corridor generator preserves mapped track vertices at switches and
omits tunnels and negative layers. It marks subway ways tagged as bridges
for elevation. [The renderer](src/metro.js) shares heights at coincident
vertices, smooths terrain samples and limits modeled grades to 4.5% by
raising low points. Line 1 crosses the lower yard at San Miguelito.
The six station pads use estimated rail tops 12 m above local grade,
increasing to 19 m for Line 1 at San Miguelito. Decks are 3.35 m wide
per track. Nearby parallel tracks can share a pier. The nominal spacing
is 32 m, with cuts and junctions affecting the intervals. If a generated
shaft overlaps a same-tile road at least 4 m wide, the viewer shifts it,
spans the street or omits that support. The check uses estimated road
widths. It omits footpaths, crossing traffic and neighboring tile geometry.

The remaining 18 generic platform and roof outlines use station building
polygons intersecting the guideways, including the single-track airport terminus. The Pedregal roof retains its OSM
15 m height tag. Its estimated track is 8.2 m above local grade with a
245 m transition. Elsewhere the renderer adds the level or type estimate
and 2.1 m for the roof assembly above the estimated guideway.
The tiles retain the original building estimates. Grades, supports,
steps and clearances are illustrative. Their positions can overlap
streets or buildings. The viewer cannot establish accessibility or
travel routes.

## Coverage and attribution

See [the batch log](QUEUE.md) for checks and remaining gaps. Unmapped areas
and data beyond the coverage boundary can appear empty. This is a visual
model and cannot establish building dimensions or navigable water.

Map database and derived tiles © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The editable derived database includes `public/city/`, `public/corridors.json`,
`public/centenario.json`, `public/woodland/`, `public/crossings.json`, `corredores.json`,
`public/pacora.json`, `public/pacora/`, `public/avenidas.json`, `public/avenidas/`,
`public/north.json`, `public/north/`, `public/west.json`, `public/east.json`, `east.json`,
`models/native.json`, `models/parts.json`, `models/skyline/urraca.plan.json`,
`models/skyline/cinta.plan.json`, `models/skyline/cinta.grades.json`, `models/lake.json`,
`src/samaria.json`, `routes.json`, `inspections.json` and the OSM-derived landmark survey coordinates.
Keep the attribution
visible and the database available under the same licence when sharing.

Northern, eastern, Rivera and Pan de Azúcar canopy estimates combine OSM woodland with the tree class in
Zanaga et al., [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
The [rebuild](NORTH.md#rebuild) caches a single 9.8 MB classification raster.
Tree positions, heights and crowns are generated.

The model directories credit individual Wikipedia and Commons references.
No reference photos are distributed. Three.js is MIT licensed.

The default download targets the reviewed dated snapshot while Geofabrik
retains it. If it expires, use a local copy with the same hash or explicitly
refresh to a new extract. The December 26 snapshot contains overlapping
commercial outlines on OSM layers 1 and 2. Both are preserved in the tiles.
The viewer shows the larger w1371662105 and hides the coincident w388733604
roof for this snapshot.

Optional backend tools can import `mapillary_token` from
`scripts/mapillary_auth.py`. It reads MAPILLARY_ACCESS_TOKEN first, then the
local file `~/.config/open-pty/mapillary.token`. Keep any file owner-readable
only. The viewer and map build do not use this credential.

The ODbL notice applies to the database. No separate licence for original
code or models has been selected by the owner.
