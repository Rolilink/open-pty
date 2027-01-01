# Open PTY viewer and build guide

[Explore the map](https://rolilink.github.io/open-pty/map/) · [Neighborhoods](zones/) · [Contribute](CONTRIBUTING.md) · [Return home](README.md)

Explore Panama City in a standalone Three.js map. Start over the bay, then
visit Plaza Mayor, Avenida Balboa, downtown or Punta Pacífica. Drag to pan,
right-drag to orbit and scroll to zoom. On touchscreens drag with one finger
or use two to orbit and pinch. Select a building for its height basis and
source. The compass faces north on click. The scale approximates horizontal
distance at the camera target.

Open **City tour & districts → Panama City tour** to visit five sights.
Stable OSM IDs point to mapped massing or simplified road decks. The
[approved catalogue](scripts/scenes.mjs) controls the detailed Blender
models available in the viewer. The [source register](SOURCES.md#checkpoint-28)
explains which older models remain on hold.

| Stop | Direct link |
| --- | --- |
| F&F Tower | `/#w383703904` |
| JW Marriott Panama | `/#w886544488` |
| Catedral Basílica | `/#w140348509` |
| Puente de las Américas | `/#w147612377` |
| Puente Centenario | `/#w147612785` |

**[Three floors and up](STREETS.md)** tracks the Balboa and Calle 50 frontages,
the Paitilla study area and both Ocean Reef islands. Open `/#C1-baymall`
to inspect the lower shops beside the larger towers.

**[Panamá Centro · six floors and up](CENTRO.md)** covers 964 sites with
mapped counts and eight additional tall buildings with height tags.
The map streams 910 generated Blender meshes alongside 62 individual scenes.
Try `/#sky-centro-financial` and `/#street-centro-outlets`.

**Eastern Avenida Balboa** adds [twelve waterfront buildings](AVENIDAS.md#eastern-avenida-balboa--checkpoint-48).
Try `/#street-meridien` for arched windows, `/#C1-waters` for the 69
levels of Waters on the Bay and `/#C1-bicsa68` for the office skyline.

**Avenida Balboa and Calles 42–43** have six new [Blender buildings](AVENIDAS.md#avenida-balboa-and-calles-4243--checkpoint-47).
Open `/#C1-bac` to compare the two glass shafts, then `/#street-bac-detail`
for the bank canopy. `/#C1-colores` looks down on the Calle 43 setbacks.

**Basílica Don Bosco** spans two tiles. From `/#street-basilica`, look for
the rose window above the portal. [Eight parts](models/skyline/basilica.md)
form one model. A [small research task](models/skyline/basilica.md#check-the-side-streets)
can help place a neighbouring entrance.

**Avenida Ecuador** now has a [four-palm median](models/skyline/ecuadoroeste.md)
across from Residencial México. Visit `/#street-ecuadoroeste` and
look across Calle 33 from `/#street-cancun`. A [small research task](models/skyline/ecuadoroeste.md#check-a-frontage)
can help verify which bay faces the street.

**Calles 33 and 34** connect four new stops in Calidonia. Look under
the bridge from `/#street-nino`, then visit the school gallery and the
hotel balconies. The [block guide](models/skyline/nino.md) shows which
details come from open sources and [how to help identify the entrance](models/skyline/nino.md#help-with-one-detail).

**Hospital Nacional** now has a recessed canopy and paired windows
based on an openly licensed view. Start at `/#street-nacional-detail`
or follow the [medical buildings tour](models/skyline/nacional.md) from
Clínica Bella Vista to Avenida Cuba. The guide explains how to check
the entrance side with a second open photograph.

**Perejil** has two neighbours that share an edge for almost 22 m.
Start above [Carmana](models/skyline/carmana.md) at `/#C1-carmana`
and turn toward [Connie](models/skyline/connie.md) from the street
at `/#street-connie`. The [tour](models/skyline/bellavista.md) starts
at P.H. Bella Vista, a 20-level building with a one-level wing.

**Torre Mundial** steps down to a one-level frontage on Avenida
Balboa. Start with `/#C1-mundial`, then inspect the drive in
`/#street-mundial-detail`. [Tour the three new buildings](models/skyline/mundial.md)
in the web viewer or at stops 95–103 in Godot.

**Iglesia Cristo Rey** has an open bell tower, an arched entrance
and a tiled wing. Visit `/#street-cristorey` and `/#street-cristorey-detail`.
The [block guide](models/skyline/cristorey.md) covers all four
buildings and Godot stops 83–94.

**Edificio Hatillo** has an open courtyard and two upper wings
joined by a glazed room. See the [municipal block](models/skyline/hatillo.md)
at `/#C1-hatillo` and `/#street-hatillo`. Godot stops 77–82 also
visit the Gorgas faculty building and Hotel Latino.

**Calle 41 and Avenida Cuba** have four new [Blender scenes](models/skyline/bonanza.md)
in Calidonia. Try `/#C1-bonanza` for the tower setbacks or
`/#street-americana` for the school entrance. In Godot, visit
stops 69–76. Door locations and finishes are estimates.

**Calles 39 and 40** in Calidonia now have four [apartment towers](models/skyline/vista.md).
Open `/#C1-vista` to see the stepped roofline of Vista Balboa, then
visit `/#street-southbeach` for its neighbour’s slatted screen.
The same eight views appear at Godot stops 61–68.

**Calle 42 in Calidonia** has three new [tower views](models/skyline/calle42.md).
Start with the diagonal edge of Marina Terraces at `/#C1-marina`,
compare Nuovo at `/#C1-nuovo` and see the Aquazul corner at
`/#street-aquazul`. The same buildings appear at Godot stops 55–60.

**La Exposición** opens at `/#C1-porras`. Cross the plaza at
`/#street-porras`, then inspect the clock above the former Palacio
de Arte at `/#street-artes`. The [block guide](models/skyline/exposicion.md)
links the five Blender scenes, the two engines and the remaining
evidence gaps for [C1](zones/panama-centro/C1/).

**Cinta Costera and Avenida Balboa** have two distinct approaches.
See the [parking boundary and the marked crossing](models/skyline/balboa-access.md)
at `/#C1-parqueobalboa` and `/#street-crucebalboa`. The road crossing
branches off before the parking lot. A [repeatable check](scripts/check_balboa_access.py)
traces the junctions in the dated OSM extract.

**Atalaya and Calle 32 Este** start at `/#C1-atalaya`. Compare the
terracotta panels with Element’s colourful gallery edges, then follow
the [street behind the two towers](models/skyline/calle32.md) at
`/#street-paseo32`. The matching Godot views are stops 31–40.

**Calle 30 to Calle 31 Este** on Avenida Balboa opens at `/#C1-h2o`.
See how the narrower tower rises behind the open terrace. Follow the
[street around the block](models/skyline/treinta.md) at `/#street-paseotreinta`
and look into the notch behind Edificio Daniela at `/#C1-daniela`.
The two heights are estimates from mapped levels. Godot stops 25–30
show each site from above and at street level.

**Western Cinta Costera** in Calidonia starts at `/#C1-cintasur`.
Visit the [gazebo, training centre and pedestrian crossing](models/skyline/cintasur.md).
Compare the view from the deck at `/#street-cinta-puente-sur` with the
sidewalk below it at `/#street-cinta-bajo-sur`. The architecture and
elevations include estimates. These views are also in the Godot sample.

**Marañón** opens at `/#C1-calidonia-maranon`. Walk through the
[Bay View, Plaza del Pacífico and bus shelter scenes](models/skyline/maranon.md)
with `/#street-bayview`, `/#street-plazapacifico` and `/#street-zonapaga`.
Switch `street-` to `C1-` for an aerial view of the same site.

**Calidonia Oeste** opens at `/#C1-calidonia-oeste`. Walk beside
[Balboa Office Center and The Sands](models/skyline/oeste.md) with
`/#street-officecenter` and `/#street-sands`. Use `/#street-balboaoeste`
for the sidewalk near Calle 25 Este. Both towers use estimated heights
from mapped levels. See the [photo credits and limits](SOURCES.md#checkpoint-29).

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

**Cinta Costera harbors** open at [the yacht club](models/skyline/clubdeyates.md)
and [the fishing pier and market](models/skyline/puertofiscal.md). Try
`/#street-cinta-yates-detail` beside the boats or `/#street-cinta-puerto-detail`
at the blue market entrance. All 78 watercraft are illustrative. Compare
[the contributor records](https://rolilink.github.io/open-pty/contributors/#scene/clubdeyates)
with the original photographs.

**Cinta Costera park** opens at `/#C1-cinta-calidonia`. Walk the promenade
with `/#street-cinta-paseo`, see the monument at `/#street-cinta-balboa`,
or visit `/#C1-cinta-fuente` and `/#street-cinta-mirador`.
[Five sections in Calidonia](models/skyline/cinta.md) continue into
[four sections in Bella Vista, Miramar, Marbella and Plaza de la Democracia](models/skyline/cinta_east.md).
All nine share the walking and cycling axes. Inspect the courts at
`/#street-cinta-canchas`, cross the road at `/#street-cinta-marbella-detail`
and visit the amphitheater at `/#street-cinta-plaza-detail`.
The terrain follows the modified Copernicus grade. Most planting and all
unmeasured bridge, furniture and fountain dimensions are estimates.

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
and Corredor Sur access. The [authoring ledger](models/native.json)
includes work on hold. Use the published `scenes/catalog.json` to find
the models that actually ship.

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
`npm run build` for the static site in `dist/`, served at the domain root. The [Pages build](site/README.md) also supports a project subdirectory.

## Three.js and Godot

`npm run build` checks the release inputs, exports one overview mesh
per occupied 2 km block, and writes `dist/scenes/catalog.json` and
`dist/scenes/credits.json`. Keep the relative paths and credits together.
The browser requests nearby, visible overview blocks, then replaces each
named overview node with its detailed GLB as the camera approaches. When
serving the optional gzip sidecars, preserve their bytes. Serve the site
from the root of a local HTTP server.

For a standalone Godot 4 sample, install Chrome and run the following
after `npm ci`.

```sh
npm run godot
```

Open the printed project file in Godot 4.7 and press F5. Use the arrows
to visit the viewpoints and Space to compare detail levels. The sample
opens in Marañón. Four adjoining 2 km blocks and the tiles owning the
additional street stops include terrain, roads and buildings. The viewer
unpacks each context GLB from gzip and checks its original bytes before
loading the mesh. The cut edges and simplified lighting are intentional. See the [sample controls, coordinate system and
headless verification steps](examples/godot/README.md).

To check a fresh export against the web build, run `npm run build`, then
`node scripts/check_exports.mjs <project-directory>` with the folder
containing the printed Godot project. This compares every listed asset,
source notice and gzip sidecar. Each new export uses a fresh folder.
Move previous projects out of `.cache` before reaching its 512 MiB cap.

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
.cache/venv/bin/python -B scripts/verified_decks.py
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
- Only sites in the release catalogue can replace mapped footprints.
  An overview uses world coordinates. To switch to a detailed GLB,
  hide that site's overview node and translate the local model once
  by `[x,groundM,z]`. The catalogue includes IDs, bounds and checksums.
  Older authoring modules remain in version control for provenance.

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
pads and local road transitions adjust it in the viewer. See the [terrain
notes](TERRAIN.md) for the crossing profiles.
A separate OSM layer in public/corridors.json contains airport surfaces,
above-ground rail alignments, wetland and mangrove polygons.

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
[Copernicus DEM terms and product description](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM).
The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

The [deck compiler](scripts/verified_decks.py) derives road continuations
from OSM and the terrain grid for Las Américas and Centenario. The viewer
includes two mapped Las Américas walkways. The steel, piers and parapets
of [Puente de las Américas](models/skyline/americas.md) are a Blender scene
by Gilberto Ramos (cpu-16), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [Centenario towers and stay cables](models/skyline/centenariotorres.md)
share their own mapped road deck. The water is fixed. Deck heights are
display estimates and cannot establish clearance, tides or safe routes.
[Connectivity checks](routes.json) use OSM nodes, directions and access
tags. They check static turn restrictions and exclude gated or restricted
segments. They cannot account for live conditions or all conditional rules. The
Centenario east samples are separate nodes on opposite carriageways.

Historical references, including work on hold, cover [Biomuseo](models/amador/README.md),
[Panamá Pacífico](models/pacifico/README.md), [Arraiján](models/arraijan/README.md),
[Miraflores chambers](models/locks/README.md), [visitor centre](models/casco/mirador.md), [Tocumen](models/tocumen/README.md)
and [Panamá Viejo](models/viejo/README.md).

## Metro

Visit `/#S1-transfer`, `/#S1-viaduct` and `/#N1-station` for schematic
San Miguelito and Villa Zaita platforms and guideways.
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

The 25 generic platform and roof outlines use station building polygons
along the guideways, including a San Miguelito wing and the single-track
airport terminus. The Pedregal roof retains its OSM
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
The [street inventory](STREETS.md) and `public/streets/` tiles are also part of the ODbL database.
The editable derived database includes `public/city/`, `public/corridors.json`,
`public/centenario.json`, `public/woodland/`, `public/crossings.json`, `public/decks.json`, `corredores.json`,
`public/pacora.json`, `public/pacora/`, `public/avenidas.json`, `public/avenidas/`,
`public/north.json`, `public/north/`, `public/west.json`, `public/east.json`, `east.json`,
`models/native.json`, `models/parts.json`, `models/skyline/urraca.plan.json`,
`models/skyline/cinta.plan.json`, `models/skyline/cinta.grades.json`,
`models/skyline/oeste.plan.json`, `models/skyline/balboaoeste.plan.json`,
`models/skyline/maranon.plan.json`, `models/skyline/zonapaga.plan.json`, `models/lake.json`,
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

The ODbL notice applies to the map database. Read the [reuse guide](LICENSING.md)
for the separate software, model and documentation licenses. It also explains
which credits, prior grants and evidence holds apply to an exported scene.
