# Pan de Azúcar · Línea 1

[Editable scene](azucar.blend) · [Generator](azucar.py) ·
[GLB](azucar.glb) · [Tests](azucar.test.js)

## Placement

Place the ground origin at **9.040977794052496, −79.50839651895568**,
city **X 1276, Z −7850.215**, in tile `0_-4`. The registered level pad
is **49.10 m ASL**, with inner and outer radii of 135 and 235 m. This
is a profile adjustment to keep the interpolated north approach level
through the 58 m pier exclusion. The raw terrain sample was 44.66 m.
The host supplies both tracks at **61.10 m ASL**, 12 m above the pad,
each 3.35 m wide and 1.60 m deep. Station crossheads reach +10.40 m.
The nearest generated host pier was 71.44 m from the origin.

Geometry is in metres with X east, Y north and Z up in Blender. The
self-contained GLB uses X east, Y up and Z south. The station axis is
88.017274° north of east. Apply translation only in the viewer.

## Survey and replacements

Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The local [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html)
dated 26 December 2026 contains [station way 581765112](https://www.openstreetmap.org/way/581765112)
version 11, dated 1 October 2025. It records two levels. The model keeps
all 36 vertices of the rounded, asymmetric roof, about 109 m long.

| Host action | Mapped features |
| --- | --- |
| Replace three buildings | [w581765112](https://www.openstreetmap.org/way/581765112), [w581765115 west roof](https://www.openstreetmap.org/way/581765115), [w581765117 east roof](https://www.openstreetmap.org/way/581765117) |
| Suppress elevated links | [1327078373](https://www.openstreetmap.org/way/1327078373), [1327078374](https://www.openstreetmap.org/way/1327078374), [1327078377 crossing](https://www.openstreetmap.org/way/1327078377) |
| Suppress covered steps | [1327078378 west](https://www.openstreetmap.org/way/1327078378), [1327078380 east](https://www.openstreetmap.org/way/1327078380) |
| Preserve access to lifts | [n12277176661 west](https://www.openstreetmap.org/node/12277176661), [n12277176663 east](https://www.openstreetmap.org/node/12277176663) |
| Retain both covered rail axes | [w1434636876](https://www.openstreetmap.org/way/1434636876), [w1434636878](https://www.openstreetmap.org/way/1434636878) |
| Keep street lanes clear | [1327078385 two lanes northbound](https://www.openstreetmap.org/way/1327078385), [1327078386 three lanes southbound](https://www.openstreetmap.org/way/1327078386), [1262591444 west service street](https://www.openstreetmap.org/way/1262591444) |

Keep the ground footways and the separate crossing south of the station
[613464583](https://www.openstreetmap.org/way/613464583). The west entrance
faces south and the east entrance faces north. The two lift portals face
the corresponding mapped ground paths.

## Architectural evidence and estimates

- Pty-lead’s observation of [jorge12 on Mapillary, 31 January 2019](https://www.mapillary.com/app/?pKey=897658180799227)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/))
  informed the round grey median columns, flat beams, closely spaced
  ribs, exposed red pipe, pale enclosure, dark side panels and narrow
  outside supports.
- The [Los Andes source notes](../skyline/andes.md) describe a nearby
  Line 1 analogue. José Chuito’s [façade](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025.jpg),
  [entrance](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025_%282%29.jpg)
  and [platforms](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025_%28Andenes%29.jpg)
  dated 24 June 2025 ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))
  are credited there for the buff canopy, long roof light, steel trusses,
  louvres and yellow platform edges. Their use here is an inference from
  those notes. All geometry and finishes are original. No photos or
  external textures are embedded.

**Height is an estimate of 23.50 m** above the adjusted pad. The
concourse floor is +6.65 m, cover +9.89 m, side platforms +13.04 m,
and eave underside +18.14 m. The vault section, exact colours, windows,
stair counts, internal circulation, pier spacing and structural dimensions
are visual estimates. The model excludes tracks, roads, terrain and
adjacent buildings.

## Reproduction and checks

Tested from the repository root with Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode. Regeneration overwrites the two assets.

```sh
.venv-blender/bin/python -B models/casco/azucar.py
.venv-blender/bin/python -B scripts/check_blender.py azucar
node --test models/casco/azucar.test.js
```

The native scene contains 85 mesh objects in five collections with
17 finishes. The generator disables backups, reopens the saved file,
checks closed edges, bounds and matching Principled and diffuse colours,
then batches a copy into four vertex-coloured GLB primitives for concrete,
metal, glass and paint. Reimport matched every triangle at 0.1 mm,
the colour palette, surface area and bounds. The independent Blender
validator reported zero vertex deviation and zero area difference.

| Level | Selection | Triangles | Crown |
| --- | --- | ---: | ---: |
| Far | Omit `Near ` and `Mid ` | 848 | 23.50 m |
| Mid | Omit `Near ` | 3,528 | 23.50 m |
| Near | All parts | 11,940 | 23.50 m |

The projected triangle union overlaps the three footprint polygons by
98.84% intersection over union. Far retains 99.35% of the full projection
above 17 m. At the final grade, 2,730 interpolated samples within 58 m
all reached +12 m within 0.01 mm. Tests check the roof corners, two lifts,
156 treads, both rail corridors through +18 m and a clear 5 m prism measured
from the pad across the tile road widths. The viewer lifts the road
surface above the pad. The minimum measured from that raised surface
in 2,328 overhead samples was 4.945 m. Offline inspection covered the exported
model and local views `#S3-azucar`, `#S3-steps` and `#S3-below`.
The final `#S3-steps` view moves past the shops to the west stair foot.
No inspection images were retained.
