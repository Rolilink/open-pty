# Río Chagres and northern approaches · checkpoint 10

Select **Chagres and the north** under **City tour & districts**.
Click a deck for its mapped way, estimated top and selected surface
elevation. These are visual estimates. Do not use them to navigate
or establish road, bridge or river clearances.

| Area | Views | What to inspect |
| --- | --- | --- |
| N3 Transístmica | `#N3-older`, `#N3-south`, `#N3-north`, `#N3-road` | Bidirectional asphalt, shoulder hatching and slotted rails |
| N3 Autopista Panamá–Colón | `#N3-pair`, `#N3-panama`, `#N3-colon`, `#N3-viaduct` | Two carriageways, concrete parapets and both abutments |
| N2 Gonzalillo | `#N2-river` | Cinta Norteña over a 670 m reach of Río Las Lajas |
| N4 Caimitillo | `#N4-calzada`, `#N4-shore` | Calzada Larga and a separate southern shore sample at Lake Alajuela |
| Rechecks | `#N3-trans`, `#N3-auto`, `#N2-1`, `#N2-2`, `#N4` | Earlier border, road and package views |

The N3 samples at 9.20455868, −79.62634976 and 9.19298878,
−79.65254474 are near the Colón boundary. They remain distinct from
the Chilibre work point. The lake camera is also separate from N4.
See [the package ledger](QUEUE.md) for the 24 stable sample anchors.

## Original Blender scenes

Use the [common ledger](models/native.json) for WGS84 coordinates,
placement and road ownership. The two native scenes use local metres,
X east, Y north and Z up. For Blender assembly translate by [X, −Z, Y]
from the viewer table. No export-only geometry is present in the native
files. The GLBs use X east, Y up and Z south. Translate once at unit scale.
The bridge datum is 25 m above sea level at the pier feet, about 1 m
below the modeled water surface. There is no terrain pad under the river.

| Editable source and credits | Viewer XYZ in m | Estimated top ASL | Objects | Far / mid / near triangles | Raw GLB bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| [Transístmica](models/casco/transistmica.blend) · [notes](models/casco/transistmica.md) | −11696.575, 25, −25921.805 | 35.10 m | 46 | 976 / 5748 / 8880 | 587164 |
| [Twin viaducts](models/skyline/chagres.blend) · [notes](models/skyline/chagres.md) | −14578.845, 25, −24658.400 | 37.05 m | 60 | 956 / 4404 / 6852 | 492500 |

Reopening in Blender 5.3.1 and reimporting both four-primitive GLBs
gave matching face counts and zero vertex and area difference at verifier
precision. Deck heights, grades, widths, span counts, piers, girders,
parapets and paint are estimates. The rails end at the abutments. The measured lengths below are projected
plan distances from OSM. No downstream transformation of either GLB
has been tested here.

## Direction and elevation checks

Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the
[Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
dated 2026-12-26. The [generator](scripts/north.py) checks public access,
barriers, direction and mapped turn restrictions. Traces start and end
at the first adjacent OSM graph nodes beyond each bridge. They do not
claim to cover the entire journey between cities.

| Direction | Approach, crossing, departure way IDs | Trace length |
| --- | --- | ---: |
| Autopista toward Colón | 630314572, [299929521](https://www.openstreetmap.org/way/299929521), 299929520 | 937.80 m |
| Autopista toward Panamá | 858691125, [299929522](https://www.openstreetmap.org/way/299929522), 630314573 | 1354.96 m |
| Transístmica south | 380601091, [177689218](https://www.openstreetmap.org/way/177689218), 177689246 | 526.16 m |
| Transístmica north | 177689246, 177689218, 380601091 | 526.16 m |

The two motorway spans are 323.45 and 323.10 m. Both taper inward
between the abutments to retain separate shoulders around the mapped axes.
The deck tops run from 35.5 m at the northwest ends through 36 m near
midriver to 33 m at the southeast ends. The 190.49 m two-way span runs
from 33.5 m in the north through 34 m to 33 m in the south. All six
approaches extend 850 m each. Their outer 25.43 km of remaining road
geometry stream in 55 pieces of at most 500 m each. Each piece keeps
the source way ID. These outer sections follow terrain without detailed
lane profiles. Other approaches, side roads and structures remain schematic.

The 50 m [Copernicus terrain](README.md#rebuild-the-geography) is locally
conditioned at the mapped water boundaries. Interior samples indicate about
26 m ASL on the Chagres and 72.5 m ASL at the lake. Near the channel
banks the terrain blends through the coarse grid. Neither level is tidal
or seasonal simulation. [Río Las Lajas w863581508](https://www.openstreetmap.org/way/863581508)
supplies the stream alignment only. The water elevation, 6 m width,
banks and descending profile are estimates under
[Cinta Norteña w858710466](https://www.openstreetmap.org/way/858710466).
The stream ends at the limits of the detail window. A watercourse was
not established at [Calzada Larga w1257919934](https://www.openstreetmap.org/way/1257919934).
There the viewer shows the mapped crossing and red rails with a schematic crown.

## Canopy and visual evidence

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
Zanaga, D. et al. (2022), [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See the [product manual, section 5](https://worldcover2021.esa.int/data/docs/WorldCover_PUM_V2.0.pdf#page=19).
The [reader](scripts/worldcover.py) verifies a single 9.8 MB classification
raster from the public ESA bucket and transforms class 10 pixel polygons
into local metres. This is a land-cover estimate for 2021. Individual
trees, heights and crown sizes are generated. Clearing or regrowth since
then may be missing.

Only the northern sample windows have this coverage. The tree groups
can end abruptly in the distance. The placement domain combines those polygons with OSM woods w70515961
and w842234039, clipped to the sampled areas. After subtracting mapped
development and buffering water, buildings, roads, rails and the stream,
27,481 trees remain in 13 files. Of these, 2,595 centers fall in mapped
OSM woodland and 27,391 in the WorldCover tree class, with overlap.
The independent check examines all 768 tiles for obstructions, including
long ways assigned to a different owner. Reuse the combined geographic
database with the OSM and WorldCover credits above.

Public Mapillary observations under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
were checked in the viewer. Only links and observations are retained.

- [kaart_4, 2024-01-08](https://www.mapillary.com/app/?pKey=1533081397557066)
  shows double yellow lines, pale slotted parapets and diagonal shoulder
  markings on Transístmica.
- [kaart_2, 2024-01-08](https://www.mapillary.com/app/?pKey=251862277954350)
  shows a solid concrete parapet, white edge stripe, the Chagres and
  wooded banks from the Autopista.
- [kaart_2, 2024-01-07](https://www.mapillary.com/app/?pKey=406474311744819)
  faces tall grass at Gonzalillo. It does not establish a bridge dimension.
- [kaart_1, 2024-01-07](https://www.mapillary.com/app/?pKey=823811239685090)
  shows the low red rails on Calzada Larga. The local storefront and utility
  wires remain unmodeled.

## Rebuild

After the [base setup](README.md#rebuild-the-geography) and
[Blender setup](EAST.md#rebuild-and-verify), run from the repository root.

```sh
.cache/venv/bin/python -B scripts/worldcover.py
.cache/venv/bin/python -B scripts/north.py
.cache/venv/bin/python -B scripts/test_north.py
.venv-blender/bin/python -B models/casco/transistmica.py
.venv-blender/bin/python -B models/skyline/chagres.py
.venv-blender/bin/python -B scripts/check_blender.py
.venv-blender/bin/python -B scripts/native_lod.py
PTY_DENSE_CHECK=1 npm test
npm run build
npm run preview -- --port 4178
```

In a second terminal with Chrome installed, run

```sh
node scripts/inspect.mjs N3-older N3-south N3-north N3-road N3-pair N3-panama \
  N3-colon N3-viaduct N2-river N4-calzada N4-shore N3-trans N3-auto N2-1 N2-2 N4
node scripts/detail.mjs
```

## Verification and limits

The production Chrome pass covered 16 northern stops at 1280 × 800 and
390 × 844 with four successful bridge picks. Peak settled draw counts
were 68 and 32, respectively, with up to 526,015 and 383,440 triangles.
The largest sampled CPU submission times were 10.8 and 14.3 ms. All
16 stops on each viewport showed the estimate notice.

The separate detail run exercised both bridges and both checkpoint 09
stations at three levels on both viewports. It also tested missing GLB
and missing mid-level data at 24 de Diciembre. The latter station's
zoom trial sampled 46 desktop and 48 phone frames. CPU submission p95
was 13.6 and 29.4 ms, with maxima of 22.2 and 53.3 ms. These figures
measure JavaScript on the development machine. GPU cost, real phone
performance and sustained frame rate remain unverified. The initial
script includes a 329 KB far-detail database and Vite still warns
about the large entry chunk. See the [loading pilot](QUEUE.md#adaptive-loading-pilot-after-07).
