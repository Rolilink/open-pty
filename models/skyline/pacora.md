# Carretera Panamericana · Río Pacora

Place [pacora.glb](pacora.glb) at **9.101723356931673, −79.27739844680677**,
city XYZ **(26678.165, 6.00, −14568.735) m**. The origin is the centre of
the combined bounds of the three mapped axes at the pier datum. Native
[Blender geometry](pacora.blend) uses X east, Y north and Z up in metres.
The GLB uses X east, Y up and Z south. Apply translation only. All twelve
column bases lie at 6 m ASL. Host water is at 7 m ASL. Maximum model
height above the datum is **8.40 m**, including the metal rail.

## Exact ties

The host suppresses the three ways below and retains their approaches.
Coordinates follow [tile 13_-8](../../public/city/13_-8.json). Triples are
city X, elevation ASL, city Z in metres. All rows are ordered west to east
even though w473924313 carries westbound traffic.

| Crossing | West end | East end | Axis length |
| --- | --- | --- | ---: |
| [Eastbound w173470530](https://www.openstreetmap.org/way/173470530) | 26622.09, 12.00, −14541.57 | 26734.54, 13.00, −14589.67 | 122.305 m |
| [Westbound w473924313](https://www.openstreetmap.org/way/473924313) | 26619.50, 12.00, −14554.39 | 26725.54, 13.00, −14600.96 | 115.816 m |
| [Footway w1454375273](https://www.openstreetmap.org/way/1454375273) | 26623.42, 12.14, −14536.51 | 26736.83, 13.14, −14583.67 | 122.825 m |

Both two-lane road decks measure **9.20 m** including concrete barriers.
The westbound deck extends 4.60 m either side. The eastbound deck starts
5.025 m north and 4.175 m south of its mapped divider and tapers to
symmetric offsets of 4.60 m at the east end. The shoulder adjustment
preserves the full lane widths and the footway alignment.

The footway shares the eastbound southern barrier. The outer wall follows
the independent pedestrian axis at 1.03 m to its south. The approximate
total width grows from 2.03 to 2.85 m, with 1.81 to 2.63 m clear between
the walls measured across the road. Small triangular landings tie into
the two 2 m path ends on w1454375274 and w1454375272. The east approach
turns north, covering its inside corner. Each normalised section joins the
road and footway at the same fraction along their individual axes, so the
cross sections are slightly skewed.

For west-to-east distance fraction t, set q = t − 0.75. The pavement
profile in metres ASL is `13.10 − q² × (76 − 16q) / 45`. The model
samples this curve at eighths of each axis, keeping the linear surface
within 1 cm of the curve. The 13.10 m road crest occurs three quarters of
the way across. The path is 0.14 m higher. The actual first and last
surface grades in west-to-east order are +2.31% and −0.49% eastbound,
+2.44% and −0.51% westbound, and +2.30% and −0.48% on the footway.

## Evidence and limits

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0. The [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
  extract dated 26 December 2026 at 21:21:21 UTC has SHA-256
  `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
  Its two one-way trunk bridges each carry two lanes. The eastbound
  surface is tagged concrete plates and the right sidewalk is mapped
  separately. The six end nodes are recorded in [the tests](pacora.test.js)
  using 109967 m per longitude degree and 110601 m per latitude degree.
- The project lead observed concrete barriers, faint paint and one dark
  metal top rail on the right in [kaart_1 on Mapillary, 8 January 2024](https://www.mapillary.com/app/?pKey=998453264954477),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This
  informed the concrete sections, muted paint and outer footway railing.
  No external fetch or image asset was used.

Widths, elevations and river level are project estimates. The four spans
per road, paired piers, bearing seats, I girders, sidewalk brackets, slab
joints, drainage and railing spacing are original modelling estimates.
The host supplies approaches, terrain and water. The asset omits vegetation,
wires and other surroundings.

## Reproduction and validation

Run from the standalone repository root using Python 3.13 and Blender
Foundation bpy 5.3.1 in background mode. Regeneration replaces both assets.

```sh
.venv-blender/bin/python -B models/skyline/pacora.py
.venv-blender/bin/python -B scripts/check_blender.py pacora
node --test models/skyline/pacora.test.js
```

The scene has 39 named editable mesh objects, seven collections and 19
materials with matching diffuse and Principled colours. The self-contained
471,928-byte GLB has four indexed vertex-coloured primitives for concrete,
pavement, paint and metal.

| Distance | Detail | Triangles |
| --- | --- | ---: |
| Far | Two carriageways, walkway, top rail, central webs and all pier bents | 845 |
| Mid | Adds flanged girders, brackets, rail posts, fascia and lane markings | 3,915 |
| Near | Adds drainage grates, collars, bearings, concrete joints and wear | 6,683 |

All three levels retain the six ties, full height and all column bases.
The generator reopens the native scene and compares oriented triangles,
finish groups and colours with a fresh GLB import. The host verifier
measured zero vertex and area delta. Six Three.js tests check metadata,
the three PBF axes, deck widths and surfaces, walkway and rail clearance,
piers, girders and the skewed landing ties. Isolated visual inspection
covered the road surface, pedestrian edge, underside and far silhouette.
