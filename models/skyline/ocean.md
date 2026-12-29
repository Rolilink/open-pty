# Ocean Two · Costa del Este

This original Blender scene replaces the archived procedural tower. The
origin is the projected parent centroid at 9.01069298925, −79.46424981809.
Translate the Y-up GLB by [6130.680254, 6.59, −4500.685304] m without
rotation. Blender uses east, north, up. The shared Vitri block grade of
6.59 m is approximate. A local 95 m pad blends out by 110 m.

## What was measured

© OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The 26 December 2026 Geofabrik Panama extract tags
[w386075633 v7](https://www.openstreetmap.org/way/386075633/history/7)
at 246 m and 73 levels. The 28-corner [shaft v2](https://www.openstreetmap.org/way/1317933093/history/2)
and [six-level podium v1](https://www.openstreetmap.org/way/1317933096/history/1)
partition the lot. The lower storeys use their combined footprint.
The upper plan follows the rotated shaft with rounded coordinates,
recessed glazing and projections. Storey heights, the 20.4 m deck,
64 typical floors above it, three stepped levels, service cap, screens
and entrance are illustrative. OSM heights are tags, not a survey.

[Ocean two.jpg](https://commons.wikimedia.org/w/index.php?title=File:Ocean_two.jpg&oldid=1088705238),
© 123Hollic, 5 November 2009, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
The owner observed blue bands, angular white balconies and a narrowing
silhouette during construction. These guided the design without tracing
or using image pixels. The photograph cannot establish finished details.
See the [register](ocean.sources.json) for exact versions, digests,
changes and share-alike obligations.

## Rebuild from the repository root

With Blender Foundation bpy 5.3.1 and the existing project dependencies:

```sh
.venv-blender/bin/python -B models/skyline/ocean.py
.venv-blender/bin/python -B scripts/check_blender.py ocean
.venv-blender/bin/python -B scripts/native_lod.py
node scripts/check_sources.mjs
npm test
npm run build
```

The generator reuses the local Blender utilities in point.py. It creates
25 editable meshes in seven collections with 14 finishes, reopens the
source and checks the reimported GLB for identical oriented triangles,
colours and finish groups. No export-only objects are in the source.
Far, medium and near contain 540, 4,652 and 10,812 triangles. All retain
the 246 m cap and the full sampled crown projection above 230 m.
