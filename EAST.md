# Eastern Panama City · checkpoint 07

Use **City tour & districts → Eastern Metro and airport**. Open
`/#E2-close`, `/#E3-t1` or `/#E3-dec` directly. The Don Bosco camera
faces the station. The 24 de Diciembre district camera uses the separate
[suburb node](https://www.openstreetmap.org/node/4941268891), about a
kilometre from the station. Building footprints are sparse there.

## Native scene assembly

[models/native.json](models/native.json) is the placement and ownership
ledger for all three new Blender-authored sites. None is a conversion.
Each file has one scene with metric units, global ground centre at
(0,0,0) and no export-only objects. Keep the parts' own translations.
Link the complete scene once. In Blender translate the parent by
**(x, −z, groundM)**. A Three.js group instead uses **(x, groundM, z)**.
The GLBs already contain the axis change. No scaling, second rotation
or individual recentering is required.

| Editable source and generator | WGS84 lat, lon | City X, Z m | Ground m | Estimated top above ground | Parts |
| --- | --- | --- | ---: | ---: | ---: |
| [Don Bosco](models/casco/donbosco.blend) · [generator](models/casco/donbosco.py) | 9.0631074, −79.4203761 | 10955.34, −10297.77 | 31.98 | 22.65 | 38 |
| [Tocumen T1](models/skyline/t1.blend) · [generator](models/skyline/t1.py) | 9.06808629, −79.38713736 | 14610.506, −10848.442 | 10.65 | 48.2 including aerial | 61 |
| [24 de Diciembre](models/diciembre/station.blend) · [generator](models/diciembre/station.py) | 9.1033809821, −79.3709649258 | 16388.94, −14752.07 | 24.72 | 22.83 | 457 |

Ground levels are estimated city sea-datum elevations from the local DSM.
Both terminals use a common leveled apron. The source and export pairs
preserve vertex positions within 1 mm in the Blender reopen test. Meshes
use original Blender geometry and named native materials. Each raw GLB has
one uncompressed, indexed, vertex-coloured draw with no remote resources.
A single surface finish loses distinctions such as metal versus glass
when importing by material name. Preserve those distinctions in small
material groups in future work. The 40 earlier landmarks including T2
remain legacy procedural work.

Reopening each scene checks the Principled BSDF Base Color against each
authored viewport colour. Local Cycles test renders showed the station
glazing, roof bands and terminal glazing in colour. Synchronizing those
shader inputs left all three exported GLBs byte-for-byte unchanged.
Sources are saved uncompressed so the checker can also inspect file
browser metadata for residual home paths and account names.

## Roads, rail and entrances

The [trace ledger](east.json) uses OSM one-way edges, the existing access,
barrier and turn rules, and the December 26 Panama PBF. The six checks
have 774 directed edge visits, including shared edges. The [runtime
layer](public/east.json) covers 131 full road ways and four separate
airport service ramps. Lengths use horizontal local metres.

| Public approach endpoints | Out | Back |
| --- | ---: | ---: |
| Domingo Díaz through Don Bosco ↔ airport roundabout | 4,977.75 | 5,022.00 |
| Corredor Sur ↔ Calle Aeropuerto at the T2 turn | 4,698.27 | 5,280.50 |
| Domingo Díaz through Don Bosco ↔ Panamericana beyond 24 de Diciembre | 10,359.39 | 9,893.51 |

The eastbound Panamericana trace requires n324223148 to stay on the
station side. No trace includes a terminal service road. The service
ramps are visual context only. Loading, destination-only, private and
conditional permissions stay excluded. These checks do not establish
current access or provide navigation advice.

- At T1 the GLB owns the covered departures deck w885494031, 6.32 m
  above the apron. The approaches w391300887 and w885494030 tie to it.
  The model keeps the arrival lanes below and the three mapped T2 ties.
  The legacy T2 mesh owns w883757255. Its ends are 4.06 m above grade.
  The last 2.4 m of each adjoining ramp follow the terminal normal with
  3 cm overlap for coordinate rounding. See the [T1 survey](models/skyline/t1.md).
- The [Don Bosco station](models/casco/donbosco.md) and
  [24 de Diciembre station](models/diciembre/README.md) replace their
  own footprints and covered crossings. Generic viaduct supports stop
  within 58 m of the centres. Track tops use a 12 m estimate there.
  ITSE and Aeropuerto have simplified overhead station shells. The
  airport spur follows the mapped switch and single track into the airport.
- Six upper road decks use fixed levels over lower roads at Don Bosco,
  the Domingo Díaz interchange and the Sur exit. Pavement samples have a
  6.5% grade bound. Deck depths, ramps, slopes and lane widths are inferred.
  Intermediate supports on these spans and the service ramps are omitted.
  Street junctions, retaining walls, roof finishes, sidewalks and surrounding
  building coverage still need work.

## Evidence

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0 via [Geofabrik](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
See [viewer guide](GUIDE.md) for Copernicus attribution. Detailed OSM and
Commons credits accompany each native source above. These are direct
public viewer observations using [backend discovery](MAPILLARY.md).
Counts are unique nearby IDs and sequences within 175 m. They do not
verify the direction of any other capture. All Mapillary references
are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
No photos or tile responses are shipped.

| Site | IDs / sequences | Observation |
| --- | ---: | --- |
| Don Bosco | 3623 / 127 | [kaart_2, 2024-01-05](https://www.mapillary.com/app/?pKey=959028028976078) · concrete pier and roadside, roof obscured |
| 24 de Diciembre | 2266 / 50 | [kaart_1, 2024-01-08](https://www.mapillary.com/app/?pKey=970511538146032) · crossing, glazed lift and road below |
| 24 de Diciembre west | 2435 / 54 | [kaart_1, 2024-01-08](https://www.mapillary.com/app/?pKey=1726844454519704) · distant canopy and elevated approach |
| T1 curb | 1402 / 33 | [kaart_3, 2024-01-05](https://www.mapillary.com/app/?pKey=412159525025637) · flat canopy, glazing, deck edge |
| ITSE | 1329 / 62 | [edward, 2026-09-23](https://www.mapillary.com/app/?pKey=3595543387264577) · pedestrian overpass, stairs, column |
| Sur exit | 971 / 45 | [kaart_2, 2024-01-05](https://www.mapillary.com/app/?pKey=404140278757614) · yellow line, palms and barriers, landscaping pending |
| Domingo Díaz | 5605 / 139 | [kaart_2, 2024-01-06](https://www.mapillary.com/app/?pKey=1112277716570500) · concrete barrier and divided carriageway |

## Detail, delivery and references

[bogotown at 3af367e](https://github.com/juliannunezbarrero/bogotown/tree/3af367e)
informed the single-owner replacement rule, fallback silhouettes, bounded
swaps, entrance ties and silhouette tests. Open PTY uses independent
geometry, code and its own projection. The [OpenCities guidance at 89bb77ef](https://github.com/william-wei-zhu/opencities/blob/89bb77ef/BUILDING.md)
informed the ground-centred axes and packaging checks. That project's
600 KB light, 1,200 KB near and 600 KB phone limits apply to transformed
deliverables. The table records standalone assets only. This repo runs
no OpenCities converter or compatibility check.

| Model | Far / mid / near triangles | Mid bytes | Raw GLB bytes |
| --- | ---: | ---: | ---: |
| Don Bosco | 1252 / 2364 / 6108 | 58411 | 425080 |
| T1 | 5722 / 7138 / 21654 | 191232 | 1531512 |
| 24 de Diciembre | 1160 / 3080 / 11852 | 78922 | 750268 |

[The bake](scripts/native_lod.py) selects whole parts from each native
scene and quantizes local positions to centimetres for the two lighter
levels. The bundled far geometry costs 204,740 bytes of source JSON total.
The viewer requests one detail asset at a time and swaps at most one
site per rendered frame. It keeps a maximum of three levels per site.
An obsolete response can populate the cache but cannot change the visible
level. On load failure the next lighter shape stays pickable and the
status shows Simplified. Retry by reloading the viewer. Detailed station
thresholds are 700 m desktop or 510 m phone. Medium thresholds are
2,050 m or 1,450 m. T1 uses 1,650 and 3,450 m for both.

## Rebuild and verify

The included files run without Blender. To regenerate them, first follow
the [geography rebuild](GUIDE.md#rebuild-the-geography). Use Python 3.13
and Blender Foundation bpy 5.3.1 in an isolated environment. Run the
following from the root. Rebuilding overwrites the generated scenes and
exports. Preserve manual edits separately.

```sh
uv venv --python 3.13 .venv-blender
uv pip install --python .venv-blender/bin/python bpy==5.3.1
.venv-blender/bin/python -B models/casco/donbosco.py
.venv-blender/bin/python -B models/skyline/t1.py
.venv-blender/bin/python -B models/diciembre/station.py
.venv-blender/bin/python -B scripts/check_blender.py
.venv-blender/bin/python -B scripts/native_lod.py
npm test
npm run build
npm run preview -- --port 4178
```

In another terminal with local Chrome, run

```sh
node scripts/inspect.mjs w383703904 w886544488 w140348509 w147612377 w147612785 \
  E2-close E3-dec E3-doors E2-below E2-steps E3-stairs E3-t1 E3-link E3-campus \
  E3-rail E3-ramal E3-sur E3-circle E3-pan E3-town E2-line E2-turn
node scripts/detail.mjs
```

## Local verification

Production Chrome checked 22 stops on each viewport, including all five
tour picks and all three native cards. On desktop the click test holds
the pointer down for two animation frames. A tap no longer drops the
camera from the tower target to street level. The bridge card reports
the selected surface elevation separately from the modeled top.

In the distance test the camera zoomed out through the three levels at
24 de Diciembre and then switched sites. Each run made 11 visible
detail swaps. Blocking the GLB left the medium model selectable. Blocking
both downloads kept the far silhouette selectable. Node tests also check
late responses, duplicate ownership, bounds and roof coverage on a
24 × 24 sample grid. The mid and far shapes must cover over 65% of
occupied roof samples in the full model. Jet bridges, railings and other
small parts can disappear at distance.

| Chrome viewport | Recorded draws | p95 tile and model update | p95 through render submission | Peak calls / triangles |
| --- | ---: | ---: | ---: | ---: |
| Desktop 1280 × 800 | 43 | 0.7 ms | 21.3 ms | 53 / 567,876 |
| Emulated phone 390 × 844 | 42 | 0.7 ms | 14.0 ms | 37 / 541,226 |

These are samples of synchronous CPU work from the update step through
Three.js render submission. They exclude network, asynchronous parsing,
earlier camera setup and GPU completion. The small samples include
first-use costs. They do not establish sustained frame rates or physical
phone performance. The main bundle still exceeds Vite's 500 kB advisory.

## Follow-up checks

The Don Bosco roundabout and eastern Sur exit show dark patches below
the decks. Check the isolated road strip in the airport car park against
the PBF before changing it. The Simplified label can wrap in portrait.
Detail thresholds use the same distance in both directions. Test a small
margin for zoom reversals during the [loading pilot](QUEUE.md#adaptive-loading-pilot-after-07).
