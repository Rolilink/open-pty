# Tocumen International Airport · Terminal 2

`build(THREE)` in `index.js` returns two independent landmark records. The
first includes the T1 link, the departures curb under the canopy and 20 jet
bridges. The second is the adjoining two-level outline. Each Group contains
one indexed, opaque vertex-colour mesh and needs no textures, network or
additional rotation. Suppress the two `replaces` IDs. Leave Terminal 1 in place.

| Record | OSM building | Bounds centre (lat, lon) | Top above base | Triangles |
| --- | --- | --- | ---: | ---: |
| T2 and connector | [553554329](https://www.openstreetmap.org/way/553554329) | 9.06266567, −79.39058610 | 25.90 m | 27,396 |
| Adjacent building | [1311648675](https://www.openstreetmap.org/way/1311648675) | 9.06482944, −79.38951768 | 9.34 m | 923 |

## Plan and placement

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The editable derived coordinates and identifiers are in `survey.js` under
that licence. The [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
has replication timestamp `2026-12-26T21:21:21Z` and SHA-256
`1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.

- Use the map's 109967 and 110601 metres per degree, X east, Y up, Z south.
  The working origin is 9.063° N, 79.391° W. The long axis runs 29.6°
  clockwise from north towards T1. The 60.4° baked Y rotation restores map
  axes. Horizontal recentering is compensated in each returned anchor.
- The main way already includes the connection. Its 122 unique vertices
  give a roughly 651 m span and 38,067 m² plan. The last three points
  coincide with [T1](https://www.openstreetmap.org/way/255540287). The
  separate 2,507 m² way shares a long side with T2. Its function is unknown.
  The model follows those edges. The published 112 m link length in the
  [opening report](https://www.prensa.com/economia/desde-hoy-empieza-a-operar-la-terminal-2-del-aeropuerto-de-tocumen/)
  is part of the complex. Adding another 112 m at the end would run into T1.
- The [covered curb](https://www.openstreetmap.org/way/883757255) is
  modelled only under the overhang. The deck rises from about 4 m at the
  renderer's road joins to 6.32 m at the doors. It overlays the generic
  service bridge. Ordinary approach roads remain the map's responsibility.
- OSM jet bridge ways [1341578322](https://www.openstreetmap.org/way/1341578322)
  through [1341578341](https://www.openstreetmap.org/way/1341578341) are
  matched to distinct nearby gate nodes within 6 m. Each row records both
  IDs. Four adjacent pairs share gallery stems. Short turns inside gate
  217's pivot and a return at 223 are simplified. Bridge sections, cab
  heights, supports, wheels and sign dimensions are estimates.
- The model has a flat local ground plane. For terrain viewers the airport
  needs a common level apron. Sampling the raw 50 m relief separately at the
  group centres leaves up to about 2 m under some distal supports. The
  viewer's platform at X 14230, Z −10250 with a 385 m level radius and
  taper to 500 m reduced the measured discrepancy to less than 4 mm on
  this terrain grid. The model itself contains only relative heights.

## Vertical estimates and appearance

The [Post-Tensioning Institute project brief](https://www.post-tensioning.org/Portals/13/Files/PDFs/Project_Database/Tocumen.pdf)
reports up to 85 ft, rounded here to 25.9 m, and describes the double curvature.
The opening report above gives up to 30 m. The model uses the structural
brief for the roof crest. OSM supplies four levels and bronze roof colour,
with no measured height. The adjoining building's two levels inform an
estimated 8.65 m roof plus illustrative equipment to 9.34 m.

[Facade contractor Aluman](https://www.grupoaluman.com/es/proyectos/aeropuerto-internacional-tocumen/)
describes the Foster + Partners design, swept piers, bronze roof and modular
glass and aluminium envelope. The
[construction account](https://zeta.com.pa/noticias-del-dia/2658-terminal-2-del-aeropuerto-internacional-de-tocumen-avances-y-complementos-de-la-obra-constructiva)
reports 116 lights and typical 18 m column spacing. The roof loft, offset
eaves, staggered placement and sizes of the 116 opaque glazed units, fascia,
standing seams, change to the flat link roof, curtain wall modules and lower
service bays are interpretations. This is an exterior model. It omits interiors,
apron pavement, aircraft and temporary equipment.

Open photographic references used for visual observation only, with no
tracing, embedded pixels or photo textures. No Google imagery was used.

- TomasVial, [airside and connector, 2025](https://commons.wikimedia.org/wiki/File:Aeropuerto_de_Tocumen_en_Panam%C3%A1_en_2025_01.jpg),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- TomasVial, [apron view](https://commons.wikimedia.org/wiki/File:View_of_Tocumen_International_Airport_Terminal_2.jpg),
  [gate hall](https://commons.wikimedia.org/wiki/File:Terminal_2_of_International_Airport_of_Tocumen.jpg)
  and [glazing and ceiling](https://commons.wikimedia.org/wiki/File:Terminal_2_of_International_Airport_of_Tocumen_2.jpg),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- EEJCC, [parked aircraft and bridge elevation](https://commons.wikimedia.org/wiki/File:Copa_Airlines_aircraft_parked_at_Tocumen_Terminal_2.jpg)
  and [pier interior](https://commons.wikimedia.org/wiki/File:Tocumen_Airport_Terminal_2_interior.jpg),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Local checks

From `models/tocumen/`, run `node --test tocumen.test.js`. Tests check
placement against independent PBF points, finite attributes, winding, triangle
area, index size and front-face ray hits along the connector, curb, piers,
rooflights and jet bridges. With the matching map installed, the tile check
compares all 103 simplified outline vertices in `7_-6.json` within 2 cm and
checks the three T1 ties. These tolerances measure numerical agreement with
OSM. Real-world positional accuracy depends on the source mapping.

To regenerate only the plan, run `../../.cache/venv/bin/python -B extract.py`
from this directory. The script uses the existing osmium environment and
reads selected ways and nodes in two filtered passes. It writes only
`survey.js`. A changed snapshot requires reviewing node order, gate matches
and shared edges.
