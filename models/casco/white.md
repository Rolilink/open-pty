# P.H. White Tower · Avenida Balboa

## Placement

Use `white.glb` at latitude **8.973355023443514**, longitude **−79.52949173846517**.
The origin is the area centroid of [w146655142 v3](https://www.openstreetmap.org/way/146655142/history/3)
at X −1043.778004, Z −371.068948 m in tile `-1_-1`. Replace only
`w146655142`. Its two parts supply geometry within the parent. Neither
appears as a separate building in this tile.

Coordinates use the city origin (8.97, −79.52) with 109967 m per degree
of longitude and 110601 m per degree of latitude. The generator expresses
the plan in an orthogonal frame aligned to the first shaft edge. It bakes
the −14.343368° rotation into native object transforms and exported vertices.
Blender uses X east, Y north, Z up in metres. The GLB uses X east, Y up,
Z south. Apply the host translation once.

The parent tags give **218 m above grade** and **62 levels**. Use host
groundM 6.75 m and the lead's 82/110 m pad. Before the pad, the local
DSM-derived terrain sampler returned 6.75 m at the centroid and 6.10–7.28 m
at the vertices. These are model surface estimates. The 218 m roof is
local to the model, giving an estimated 224.75 m ASL after placement.
The generator changes no terrain.

## What the evidence supports

- The pinned PBF has nine distinct outer nodes enclosing 1,865.89 m².
  [w1568657958 v1](https://www.openstreetmap.org/way/1568657958/history/1)
  shares those nodes and gives nine levels. The smaller
  [w1568657957 v1](https://www.openstreetmap.org/way/1568657957/history/1)
  has 14 corners enclosing 649.16 m², including a projecting bay and two
  returns. It has no height or floor count. I interpreted it as the upper
  tower and used its nodes for the repeated slabs and roof perimeter.
- [White Tower (Panama City), English Wikipedia contributors, revision 1371303602](https://en.wikipedia.org/w/index.php?title=White_Tower_(Panama_City)&oldid=1371303602)
  corroborates 218 m and 62 levels. The description identifies a concrete
  building oriented toward the bay and lower amenities including an outdoor
  pool. Only these textual facts informed the design. The PBF fixes placement.
- **Metadata only.** [White Tower Panamá 2017.jpg](https://commons.wikimedia.org/wiki/File:White_Tower_Panam%C3%A1_2017.jpg)
  by 123Hollic, taken 25 July 2017, uploaded 28 July 2017. The Commons
  [description revision](https://commons.wikimedia.org/w/index.php?title=File:White_Tower_Panam%C3%A1_2017.jpg&oldid=1188242836)
  records the author's own work and licence grant. The camera timestamp
  agrees with the declaration. The original streamed solely for hashing
  matched the file history SHA-1 and 2,525,349-byte length. No photo was
  decoded, displayed, traced, stored or used to infer the appearance.

**Illustrative design.** The 30.6 m base, 53 residential tiers at 3.42 m,
upper terrace at 211.86 m and screened roof to 218 m are a distribution of
the tagged height. The balcony recesses, white slab edges, glass colours,
railings, façade rhythm, stepped crown, sun blades, ventilation screens,
garage use, pool position, pergola and entrance facing Balboa are design
estimates. No survey of these details was available.

## Credits and permissions

[Machine-readable credits](white.sources.json) separate the geometry,
text and metadata records and pin file versions, digests and terms.
Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Preserve public map credit and offer publicly used derivative databases
or qualifying changes under ODbL. The article and photograph are separately
credited under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Retain credits, notices and licence links, identify changes, and release
distributed adaptations under the same or a compatible licence. No article
text, media or external textures are embedded.

## Reproduction and verification

From the standalone repository root, with Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode, run

```sh
.venv-blender/bin/python -B models/casco/white.py
node scripts/check_sources.mjs
```

The generator checks closed edges, nondegenerate triangles, metric bounds
and Principled colour agreement after reopening. It batches only the export
copy. The native file retains 54 editable parts, five collections and 18
materials. The GLB has four vertex-colour meshes for concrete, paint,
metal and glass. Independent Blender verification measured zero vertex
and area deviation at the verifier's precision.

| Detail | Triangles | Highest point above grade |
| --- | ---: | ---: |
| Unprefixed | 496 | 218 m |
| Including Mid | 4,460 | 218 m |
| Including Near | 13,052 | 218 m |

The projected model stays inside the parent and covers 97.93% of its area.
At 40 m and above the projection matches the shaft polygon at 98.67%
intersection over union. Far retains 98.69% of that near projection.
The closest tile building is Marina Terraces at 0.18 m clearance. The
closest road strip is 3.57 m away. Projected triangle unions clear the
existing Yacht Club, YOO and BICSA meshes by 161.28, 675.53 and 763.33 m
respectively. These assets were used only for collision checks.

In-memory Three.js tests checked file portability, draw count, geometry,
14 roof corners, doors, canopy, pool, roof and all 53 terrace tiers.
Numerical visibility checks sampled the full tower, entrance, balcony,
rear terrace and roof from five directions. No images or test files saved.
