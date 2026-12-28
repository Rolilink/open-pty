# Estadio Nacional Rod Carew

[beisbol.js](beisbol.js) exports `build(THREE)` and returns one landmark with a
ground-centred group in metres. X points east, Y up and Z south. The origin
**9.041555057, −79.545403803** is the centre of the minimum enclosing circle
of the [stadium perimeter](https://www.openstreetmap.org/way/1313061742).
The mapped radius is 114.40 m. The model reaches 114.52 m, including the
concrete frame. Allow **116 m** of level ground. The viewer supplies the grade.

## Placement

The source is the local 26 December 2026 [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Plan coordinates use
109,967 m per longitude degree and 110,601 m per latitude degree, as in
`scripts/city.py`. The projected centre is **(−2793.58, −7914.06)**.

The [main building](https://www.openstreetmap.org/way/179147526) has five
mapped levels and a Vía Centenario address. Only `w179147526` in tile
`-2_-4` is replaced. The [adjacent grandstand](https://www.openstreetmap.org/way/179147533)
serves the [smaller ballpark](https://www.openstreetmap.org/way/1554825605)
in tile `-2_-5`. Retain that building and the surrounding service roads.

Relative to the anchors in `inspections.json`, the stadium lies 3.78 km
northwest of C3 Betania and 4.15 km west-southwest of S3 Los Andes, outside
both 850 m inspection circles. C3 is the nearer anchor.

## Field and structure

The [pitch](https://www.openstreetmap.org/way/805806990),
[clay](https://www.openstreetmap.org/way/805806991),
[infield grass](https://www.openstreetmap.org/way/805806992) and
[mound](https://www.openstreetmap.org/way/805806993) establish the plan.
The model joins the warning track to the simplified seating edge at the
backstop. Home plate at local (−18.05, 40.35) and the 25.5° bearing east
of north are fitted to the clay, grass and mound. The 27.432 m diamond
and 18.44 m pitching distance follow [Baseball field](https://en.wikipedia.org/wiki/Baseball_field).

| Home plate to fence | Mapped fit | Published nominal distance |
| --- | ---: | ---: |
| Left field | 96.76 m | 321 ft (97.84 m) |
| Centre field | 123.49 m | 400 ft (121.92 m) |
| Right field | 99.14 m | 321 ft (97.84 m) |

Nominal distances come from [Rod Carew National Stadium](https://en.wikipedia.org/wiki/Rod_Carew_National_Stadium).
Both articles are by Wikipedia contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The model follows the projected fence. These small discrepancies reflect
the fit of the plate, field axis and OSM polygons.

The upper deck reaches 22 m, the press box 25.42 m, the roof lip 27.1 m
and the outfield lights **36.88 m** above the pad. All vertical dimensions
are estimates. The seat bands group rows and the aisles, column spacing,
press box, gallery openings, dugouts, roof coverage, light banks, two
outfield towers, blank scoreboard and batter's eye are schematic. The
mowing lanes are illustrative. Chalk, bases and turf layers are slightly
enlarged or raised for visibility. There are no branding assets or signs.

## Open visual references

These Wikimedia Commons views informed the design. Geometry and colours
are procedural. No photographs or traced imagery are included.

- 123Hollic, [exterior](https://commons.wikimedia.org/wiki/File:Estadio_Rod_Carew%2C_Panam%C3%A1.jpg)
  and [interior](https://commons.wikimedia.org/wiki/File:Estadio_Rod_Carew_Inside.jpg),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The exterior shows the concrete frame and ochre core. The interior
  shows the outfield wall, screen, foul pole and open lighting structure.
- Jose Gonzalez, [Rodcarew](https://commons.wikimedia.org/wiki/File:Rodcarew.jpg),
  [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), for the two
  seating tiers, glazed band, dark backstop and grass diamond.
- José Chuito, [2023 final](https://commons.wikimedia.org/wiki/File:Celebraci%C3%B3n_de_la_Victoria_-_Juego_5_de_la_Serie_Final_del_B%C3%A9isbol_Juvenil_2023_en_el_Estadio_Rod_Carew.jpg),
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), for the
  press box interrupting the upper tier and light banks at the eaves.

## Verification and views

Run `node --test models/casco/beisbol.test.js`. The tests check the record,
projection, PBF points, pad envelope, triangles, field, seating, roof and
lighting. One indexed mesh contains 5,572 triangles. A separate projection
of the triangles onto the ground gave 99.26% intersection over union with
the stadium perimeter and no internal holes. With the local terrain,
stadium pads and road cuts, ground samples at all vertices were level at
68.38 m. This sampled value stays in the viewer.

Use the following integrated views in City tour & districts. Each targets
X −2794, Z −7914 on the level pad. The final column gives the camera
distance at 390 × 844. Distances are in metres.

| Bookmark | View | Bearing | Pitch | Desktop | Portrait |
| --- | --- | ---: | ---: | ---: | ---: |
| `#Carew-park` | Overview | −27° | 42° | 410 | 803.6 |
| `#Carew-diamond` | Infield | −22° | 24° | 153 | 278.46 |
| `#Carew-stands` | Reverse view | 154.5° | 36° | 320 | 755.2 |
