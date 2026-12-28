# Los Andes · Línea 1

Place [andes.glb](andes.glb) at latitude **9.04919165**, longitude
**−79.50846525**, city XYZ **(1268.442, 57.50, −8758.676) m**.
The origin is the centre of the station roof bounds at grade. The host
provides the flat pad and the two continuous rail decks. Keep unit scale
and zero rotation. Model height **22.65 m** is an estimate above the pad.

[andes.blend](andes.blend) uses metres with X east, Y north and Z up.
The GLB uses X east, Y up and Z south. In the generator, local x points
northeast across the tracks and y northwest along them. For s = 0.519
and c = √(1 − s²), east = cx − sy and north = sx + cy.

## Placement and survey

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
snapshot dated 26 December 2026 at 21:21:21 UTC. The local PBF SHA-256 is
`1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
Projection uses 109967 m per longitude degree and 110601 m per latitude
degree. Survey coordinates in [andes.py](andes.py) and the tests derive
from this extract.

Replace these five building records. No footway, track or road suppression
is needed.

| OSM way | Included geometry |
| --- | --- |
| [533186421](https://www.openstreetmap.org/way/533186421) | Station over the Transístmica, rounded vault approximately 109 × 30 m, paired piers, platforms and mezzanine |
| [533186424](https://www.openstreetmap.org/way/533186424) | West transfer bridge with entrance extending northwest |
| [533186426](https://www.openstreetmap.org/way/533186426) | East transfer bridge with entrance extending southeast |
| [533873216](https://www.openstreetmap.org/way/533873216) | Zona Paga I, six bays on the southwest side |
| [533873217](https://www.openstreetmap.org/way/533873217) | Zona Paga R, six bays on the northeast side |

Both bus roofs run below the access bridges. Their sawtooth perimeters
follow the mapped polygons. Gate assemblies follow twelve bus stop nodes
n13120449168–179. Leave the adjacent commercial complex, w533186431 and
w533186433 in the host. The longest bus roof reaches about 140 m from the
station centre. Allow at least 145 m of level ground around the origin.

Retain [w1434636880](https://www.openstreetmap.org/way/1434636880) and
[w1434636883](https://www.openstreetmap.org/way/1434636883) including
their intermediate stop nodes n5173156385 and n13186232639. The model
uses each polyline separately. The host supplies 3.35 m wide decks,
1.60 m deep, with rail top at +12 m and automatic piers excluded within
58 m. Four pairs of round columns in the median support the mezzanine and
crossheads. The bearing surfaces meet the decks at +10.40 m.
Platform edges follow each track at a 1.80 m offset.

| Feature | Model elevation above pad |
| --- | ---: |
| Bus shelter roofs | 4.18–4.53 m |
| Bridge underside and floor | 5.92 and 6.50 m |
| Bridge roof | 10.19 m before seams |
| Side platforms | 13.00 m |
| Main roof ridge | 22.65 m |

## Dated visual evidence

- José Chuito, 24 June 2025, [station façade](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025.jpg)
  and [entrance view](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025_%282%29.jpg),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The enclosed descending
  gallery, projecting concrete seats, grey cladding, strip windows and buff
  arched stair cover informed the approaches.
- José Chuito, 24 June 2025, [platforms](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025_%28Andenes%29.jpg),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The sightline down
  the tracks shows a long central roof light, open steel trusses, side
  platforms, yellow edge paving and louvres.
- [kaart_2 on Mapillary](https://www.mapillary.com/app/?pKey=3738961409758684),
  5 January 2024, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The project lead observed paired grey round columns in the median,
  horizontal slats and stairs descending above the shelter.

The structure is an original visual interpretation. No reference images
are stored or used as textures. The roof curve, truss spacing, colour,
exact landing layouts, mirrored gallery treatment, station nameplates,
gate details and stair counts are estimates. The rail level is the host
datum. Other heights are model estimates. The scene omits tracks, paving,
fare equipment and adjoining shops.

## Reproduction and checks

From the standalone repository root, using Python 3.13 with Blender
Foundation bpy 5.3.1 in background mode, run the following commands.
Regeneration overwrites the native and exported assets.

```sh
.venv-blender/bin/python -B models/skyline/andes.py
.venv-blender/bin/python -B scripts/check_blender.py andes
node --test models/skyline/andes.test.js
```

The native scene contains 46 named mesh parts in seven collections with
17 materials. Diffuse and Principled colours agree. The generator reopens
the saved scene, checks metric bounds and private metadata, and exports
one self-contained mesh with four indexed vertex-colour groups for paint,
glass, concrete and metal. GLB size is 1,469,460 bytes. On reimport it
compares triangle winding, millimetre coordinates, finish groups and
colours. The independent host verifier measured zero vertex or area delta.

| Detail | Objects | Triangles | Height | Main roof retained |
| --- | --- | ---: | ---: | ---: |
| Far | Unprefixed | 996 | 22.65 m | 99.51% |
| Mid | Unprefixed and `Mid ` | 6,708 | 22.65 m | 99.53% |
| Near | All including `Near ` | 20,552 | 22.65 m | 100% |

Coverage compares the union of upward faces above 17.8 m on a half-metre
grid. At distance only the central strip of each buff stair cover remains.
The six Three.js tests cover privacy, mesh integrity, the two full track
prisms from just above 10.4 m through 17.5 m, and sampled road clearances
at 0.3, 2.3 and 4.5 m. The road tests assume 9.6 m for w1317721365,
8 m for w1317721362 and 3.6 m for the bus service lanes. They also check
all twelve stops, both through routes, the 156 modelled stair treads and
their headroom. Isolated visual checks covered the elevations, track end,
access bridges, station lettering and reduced-detail silhouettes.
