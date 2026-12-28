# Autopista Panamá–Colón · Río Chagres

The two viaducts share one origin at the centre of their combined plan
bounds, **9.192949159591686, −79.65257472696354**. Translate the Y-up
[GLB](chagres.glb) to city XYZ **(−14578.845, 25, −24658.400) m** without
rescaling or rotation. The [native Blender scene](chagres.blend) uses
metres, X east, Y north and Z up. GLB axes are east, up and south.

The host suppresses roads **299929521 and 299929522**. No building
replacement, flattened pad, terrain, approaches, abutments, water or
vegetation are included. Local zero is 25 m ASL at all 28 column bases.
The estimated water surface is 26 m ASL. Maximum asset height is
**12.05 m** including the parapets.

## Survey and connections

The local [city tile](../../public/city/-8_-13.json) gives these control
points in city X and Z metres. Rows run NW to SE. Way 299929521 carries
traffic towards the NW and its OSM node order is reversed in this table.

| Way | NW end, 35.50 m ASL | Intermediate point | SE end, 33.00 m ASL | Length |
| --- | --- | --- | --- | --- |
| [299929521](https://www.openstreetmap.org/way/299929521) | −14712.50, −24748.25 | −14575.53, −24662.77 | −14437.60, −24577.81 | 323.451 m |
| [299929522](https://www.openstreetmap.org/way/299929522) | −14720.09, −24737.86 | −14582.32, −24654.14 | −14444.91, −24568.55 | 323.099 m |

Each deck spans **11.40 m** from outer face to outer face with two lanes
and white edge lines 3.67 m either side of the lane divider. Each end
extends 5.70 m either side of its control point. The surveyed axes narrow
to about 10.91 m apart. The median shoulders therefore taper inward by
up to 0.38 m each and the outer shoulders widen by the same amount.
Both lane dividers stay on the supplied axes. The resulting minimum
gap is about 0.26 m including applied surface details.

Let t be the distance fraction from the NW end of each way and q = t − 0.375.
The estimated pavement elevation in metres ASL is
`36 − q² × (5.102222222222222 + 4.124444444444444 × q)`.
Both crowns are inside the mapped water polygon. The model samples
the cubic at the two ends, seven bents and two additional points near
the steeper SE end. The middle bent coincides with the actual middle
OSM node on each way. Between samples the mesh is linear, with a maximum
vertical deviation of about 3.51 cm from the cubic. To join the actual
mesh, use grades of **+0.61% at NW and −3.22% to −3.23% at SE** in
NW-to-SE order. The cubic's endpoint tangents are +0.65% and −3.47%.

## Sources and interpretation

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
  extract of 26 December 2026 at 21:21:21 UTC. SHA-256
  `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
  Both ways are mapped as one-way concrete motorway bridges with two
  lanes. The six surveyed nodes are recorded in [the tests](chagres.test.js).
  Projection uses 109967 m per longitude degree and 110601 m per latitude
  degree relative to −79.52°, 8.97°.
- The project lead observed weathered solid concrete parapets, a white
  edge line and grey pavement in [kaart_2 on Mapillary, 8 January 2024](https://www.mapillary.com/app/?pKey=251862277954350),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  This observation informed the tapered concrete walls, coping, joint
  marks and colours. No external requests or image assets were used.

Widths and elevations are project estimates. Eight spans per carriageway,
seven paired-column bents, cap beams, bearings, a central downstand and
four flanged girders, joint spacing, the 1.05 m parapet height and paint
pattern are illustrative. No independent structural survey was available.

## Regenerate and check

Run from the standalone repository root with Blender Foundation bpy 5.3.1
in background mode. The first command regenerates both assets.

```sh
.venv-blender/bin/python -B models/skyline/chagres.py
.venv-blender/bin/python -B scripts/check_blender.py chagres
node --test models/skyline/chagres.test.js
```

The native scene has 60 editable meshes, seven collections and 16
materials with matching diffuse and Principled colours. The 492,500-byte
self-contained GLB has a single indexed mesh with four vertex-coloured
primitives for concrete, pavement, metal and paint.

| Distance | Detail | Triangles |
| --- | --- | ---: |
| Far | Both decks, solid parapets, spine girders, all caps and piers | 956 |
| Mid | Adds flanged girders, diaphragms, bearings, edge treatments and paint | 4,404 |
| Near | Adds joints, wear, delineators, pier collars and haunches | 6,852 |

Unprefixed objects survive all distances. `Mid ` adds detail at mid and
near range. `Near ` adds fine detail. Each level reaches 12.05 m and
retains every tile control and all pier bases. The generator reopens the
native file and compares winding, millimetre coordinates, sRGB colours
and finish groups against a fresh GLB import. The host verifier measured
zero vertex and area delta. All five Three.js tests passed, including
the six controls, four symmetric approaches, sampled traffic surfaces
and median separation, water coverage and structural checks.
Isolated visual checks covered the profile, road surfaces, underside,
paired columns and reduced silhouette.
