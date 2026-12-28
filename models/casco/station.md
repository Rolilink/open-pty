# N1 · Villa Zaita, Línea 1

[station.js](station.js) exports `build(THREE)`. It returns one record with a
ground-level origin at **9.079829625, −79.527197525**, centered on the station
roof. The attached crossing extends east of that origin. X is east, Y up and
Z south. The local longitudinal axis points southeast, 25.826° east of south.

## Placement and access

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Coordinates and
plan dimensions come from the local [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
dated 26 December 2026. Projected using the city's 109,967 m per longitude
degree and 110,601 m per latitude degree.

- The [station way](https://www.openstreetmap.org/way/1286623293) measures
  approximately **106.6 × 35.5 m** along the tracks. The origin averages the
  four intersections of its boundary with the two rail axes. The
  [station label](https://www.openstreetmap.org/node/13185756254) lies about
  4.8 m north of this center.
- The viewer supplies the [west](https://www.openstreetmap.org/way/684889029)
  and [east](https://www.openstreetmap.org/way/1434636885) tracks, each
  3.35 m wide and 1.6 m deep. The rail tops are **12 m above the local pad**.
  The station supplies its own supports within the viewer's 55 m pier exclusion.
- Suppress the generic station polygon and two elevated west connections
  [1504672443](https://www.openstreetmap.org/way/1504672443) and
  [1504672444](https://www.openstreetmap.org/way/1504672444) via `replaces`.
  These connections use simple deck volumes over the mapped service lane.
  The adjacent terminal stays in the city layer.
- `replacesFootways` covers the [44 m covered crossing](https://www.openstreetmap.org/way/1256145008)
  over the Transístmica and the covered [station-side stairs](https://www.openstreetmap.org/way/1264593405)
  and [opposite stairs](https://www.openstreetmap.org/way/1264593407).
  The feet are at 9.0798537, −79.5270858 and 9.0800077, −79.5267159.
  Ground paths remain in the viewer. The current road tiles include the
  crossing and omit the two ways tagged `highway=steps`.

## Open visual references

The geometry is original. No imagery, signs, murals or textures are embedded.

- José Chuito, [2026 exterior](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Villa_Zaita_L1_-_2026.jpg)
  and [2026 platforms](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Villa_Zaita_L1_-_2026_%28Andenes%29.jpg),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The exterior
  shows a curved metal shell with a blue band, an exposed stair, vented walls,
  a covered pedestrian span and concrete columns.
- José Chuito, [2024 platform](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Villa_Zaita_L1_-_2024_%28Andenes%29.jpg),
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- AnyGang, [interior](https://commons.wikimedia.org/wiki/File:Parte_Interior_de_la_Estaci%C3%B3n_del_Metro_de_Panam%C3%A1_de_Villa_Zaita.jpg),
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

The platform and interior views show the skylight, trusses, side glazing and yellow platform edges.
- Spanish Wikipedia contributors, [Villa Zaita (estación)](https://es.wikipedia.org/wiki/Villa_Zaita_%28estaci%C3%B3n%29),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), for the
  two tracks and two platforms.

## Estimates and checks

The model rises **22.71 m** above the pad including trim. Heights are visual
estimates relative to the supplied track level. The platforms are at 13 m
and the pedestrian deck is at 6.65 m with its underside at 6.05 m. These
are model coordinates only. Roof curvature, frame spacing, stair subdivisions
and support positions are schematic. Hidden circulation and interior rooms
are omitted.

Run `node --test models/casco/station.test.js`. The tests check the contract,
triangle geometry, both guideway envelopes, stairs and crossing. A separate
comparison of projected polygons with the cached PBF gave 99.3% intersection
over union for the roof and 99.7% for the two west links together. The model
has one indexed mesh with 6,208 triangles. Desktop and mobile views were
checked with the viewer's terrain and rail layers.
