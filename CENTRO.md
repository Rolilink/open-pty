# Panamá Centro · buildings above five floors

The [site ledger](models/centro.json) distinguishes individual scenes from
generated buildings. Select **High-rise districts** in the map and try
`/#sky-centro-infante`, `/#street-centro-outlets`, `/#sky-centro-financial`,
`/#street-centro-skypoint` or `/#sky-centro-regent`. Selecting a wall shows
the source of the height and the outline or part that you hit.

| Corregimiento | Six or more levels | Height only | Individual scenes | Generated in Blender | Other outlines without a usable count |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calidonia | 125 | 0 | 45 | 80 | 62 |
| Bella Vista | 379 | 1 | 79 | 301 | 713 |
| San Francisco | 105 | 7 | 3 | 109 | 1,601 |
| Curundú | 10 | 0 | 0 | 10 | 60 |
| Bethania | 147 | 0 | 0 | 147 | 251 |
| Pueblo Nuevo | 82 | 0 | 0 | 82 | 53 |
| Río Abajo | 37 | 0 | 0 | 37 | 105 |
| Parque Lefevre | 79 | 0 | 0 | 79 | 894 |
| **Total** | **964** | **8** | **127** | **845** | **3,739** |

The first two columns describe eligibility. The next two describe the
same 972 sites by representation. A site may have multiple tower shafts.
No floor count was assigned to the eight height-only buildings. These
heights range from 169 m to 226 m. The remaining 3,739 outlines have
no usable count in this extract. Some may be tall. This is a coverage
audit of one map snapshot and cannot certify every real building.

## How to interpret the geometry

- The [inventory](scripts/centro_inventory.py) uses a point inside the
  building and eight OSM district boundaries as a reproducible approximation
  to [C1–C4](NEIGHBORHOODS.md). It uses the largest numeric above-ground
  level count on the parent or a contained part. A second filter includes
  an uncounted outline only when it has a mapped height of at least 20 m.
  The two overlapping Paseo del Mar relations share an existing podium owner.
- Within 30 m of the mapped Avenida Balboa road centre lines, all 30
  qualifying sites have geometry. All 30 use individual scenes.
  [Hospital del Niño](models/skyline/infante.md) retains its construction status and separate 6- and
  16-level sections. [Megapolis Outlets](models/skyline/outlets.md) keeps a raised section starting
  at 3 m. The 27 other waterfront outlines without usable counts are
  listed in `waterfrontReview`, including Bayfront Tower and Grandbay Tower.
- The [Blender builder](scripts/centro_blender.py) uses 117 previously
  checked stepped profiles, splits another 259 outlines into mapped
  sections and models 505 from their outlines. Eleven more use the
  Coco del Mar and Paseo del Mar builders. Storey bands use actual
  level counts where available. A floor pitch of 3.2 m supplies heights
  when no height is tagged. Untagged remainder areas can use the existing
  building-type estimate. Sunshades, fins, roof enclosures, materials and
  opening rhythms are illustrative. The scenes are suitable for city context.
  Individual façade verification needs separate open photographic evidence.
- The [terrain pass](scripts/centro_grade.mjs) uses the viewer's adjusted
  Copernicus grid. It samples perimeter and courtyard edges at intervals of
  at most one metre. A common datum sits halfway between the extreme
  elevations. Foundations extend at least 40 cm below the lowest sample.
- Editable meshes use metres in Blender. The map stores the same Blender
  vertices in centimetres relative to each building and retains its face
  order and materials. The 18 JSON files follow the existing 2 km tile
  grid. The web viewer only requests them with their owner tile.
  Godot uses the same mesh batches in the original four blocks and any
  block that owns a registered neighborhood view.
  Keep the [credits](SOURCES.md) with exports. The other blocks can be
  opened directly in Blender after running the local build.

## Known differences and follow-up

Part assignments normally require 98% containment. A nine-level wing of
Hotel Vía España and a nine-level section of the CSS polyclinic have 85.6%
and 94.4% overlap with their likely parents. Their geometry is clipped
to those parents, and the assignment is marked as an estimate. The
polyclinic outline reports 11 levels while the mapped sections reach 9.
P.H. Época reports 18 while its sections reach 15. The modeled sections
take precedence, and the building cards identify both counts.
P.H. Las Olas has a ten-level parent, two-level podium and an unnumbered
shaft. The shaft uses the parent's count as an estimate.

The Megapolis Hotel context mesh uses only fresh OSM geometry and
original details. The earlier native asset stays on evidence hold.
A later individual building can replace a generated entry. Register its
ownership first, regenerate this inventory and confirm the new totals.
Then review the street and overhead views in both viewport sizes.

## Rebuild and check

Use the pinned 26 December 2026 [Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in `.cache/panama-latest.osm.pbf`. Use Python 3.12 with osmium and
Shapely 2.1 for the inventory, and a Python environment with bpy 5.3.1
and Shapely 2.1 for the Blender step. Install the locked Node dependencies.

```sh
python3 scripts/centro_inventory.py
node scripts/centro_grade.mjs
.venv-blender/bin/python scripts/centro_blender.py --write --save
node --test scripts/centro.test.js
npm run build
```

The optional `--save` writes one editable file per tile under
`.cache/centro-scenes` and reopens each to compare the faces and vertices.
Without `--write`, the builder stages JSON under `.cache/centro-output`.
The Blender projects contain generated buildings only. The 60 existing
individual scenes have their own source files.

Map data © OpenStreetMap contributors under [ODbL 1.0](https://www.openstreetmap.org/copyright).
Keep attribution and share public adaptations of the database or qualifying
changes under those terms. See [TERRAIN.md](TERRAIN.md) for the modified
Copernicus data and disclaimer. Original details and code contributed
by Rolilink are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
