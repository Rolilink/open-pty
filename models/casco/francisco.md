# Iglesia San Francisco de Asís · H2

Replace only [w157401241 v11](https://www.openstreetmap.org/way/157401241/history/11)
in tile `-1_0`. The area centroid is 8.953173217157286, −79.5327651452701
at X −1403.744730, Z 1861.059009 m. Use the host's planned grade of
4 m ASL. The **35 m** estimated height is relative to that grade, giving
a modeled summit of 39 m ASL. Terrain, shore face, Teatro and Palacio
remain under separate ownership.

## Evidence and design

The [source register](francisco.sources.json) identifies the pinned way
versions and both door nodes. Projected at 109967 m per longitude degree
and 110601 m per latitude degree around 8.97, −79.52, the mapped parent
covers 2,747.45 m². The generator aligns the plan on its long south edge
and bakes a −5.735469° rotation into the scene. Blender axes are east,
north, up in metres. The GLB uses east, up, south.

| OSM part | Mapped evidence | Modeled estimate above grade |
| --- | --- | --- |
| w1310980477 | Three levels, gabled nave and transept, #bc5535 | 13.45 m eaves, 17.64 m nave ridge before cap |
| w1310981459 | Six levels, brick bell tower, pyramidal roof | 25.66 m cornice, 33.12 m roof, 35 m cross |
| w301268912 | Three levels, eastern wing with #bc5535 hipped roof | 11.18 m eaves, 14.49 m ridge before cap |
| w1583039707, w1583039708 | Two levels, flat roofs, #768a85 and #bfc1b2 | 8.93 and 8.96 m terraces |
| w1583039709 | Two levels, flat roof | 8.65 m terrace |

The two-level parent alone yields a generic 6.4 m block in the tile.
No site heights in metres were tagged. Level spacing, roof pitches,
recesses, pilasters, crosses, bell details, fenestration and untagged
colours are illustrative. Main west and side south doors align to
n14404851636 and n14404851637. The simplified wall lines step inward
for trim and shoreline clearance. The model uses only the open database
geometry and tags. No source imagery or textures were used.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit the
database on public produced works. Preserve ODbL for publicly used
derivative databases and offer the database or qualifying changes.

## Reproduction and checks

Run from the standalone root using Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode.

```sh
.venv-blender/bin/python -B models/casco/francisco.py
node scripts/check_sources.mjs
```

Native reopen verified 64 mesh parts, five collections, 16 synchronized
materials, closed edges and triangle areas. The GLB batches Concrete,
Metal, Glass and Paint with vertex colours. Reimport matched 10,824
triangles with zero measured vertex and area deviation. Unprefixed
parts use 804 triangles, adding Mid gives 5,084 and adding Near gives
10,824. All retain the cross at 35 m.

The full projection covers 96.87% of the parent and stays inside it.
Far retains 99.15% of the near projection. Minimum clearance to the
neighboring tile building r17595349 is 0.21 m. The actual Teatro and
Palacio meshes clear by 14.59 and 45.63 m. Four in-memory Three.js tests
checked portability, finishes, geometry, roofs, portals and wing placement.
Ray samples from the portal, tower, wing and plaza views found no coincident
first hits. No inspection files were retained.
