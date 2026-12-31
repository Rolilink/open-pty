# A covered crossing at Plaza Concordia

[Scene in Blender](concordia.blend) · [Portable model](concordia.glb) · [Street plan](concordia.plan.json) · [Sources and observations](concordia.sources.json)

A covered pedestrian bridge connects the opposite sidewalk on Vía España to
a gallery at Plaza Concordia. Walk the model from the straight flight, under
the light metal arches, to the split at the gallery. The side branch leads
back to the street by two stairs and a round turn. A fourth, short staircase
goes to the ground-level doors.

## Reading the scene

[Way 158536972](https://www.openstreetmap.org/way/158536972/history/2)
fixes the 36 m crossing on the plan. Both ends, the branch, the mapped steps,
the bus stop and the four-lane road use the coordinates of the
26 December 2026 Panama extract. The original mall
[has a separate two-storey study](../../BLOCKS.md#bella-vista). The crossing
owns the stairs and both sills. It leaves the mall outline and the through road
in place. Five flat pedestrian lines give way to the model. The three
staircase ways do not generate flat roads in this tile.

Six Mapillary frames from 6 January 2024 guide the design. Follow the
[road approach](https://www.mapillary.com/app/?pKey=1096017294832725)
to see the narrow rhythm of the supports. Two closer views show the
[rounded turn](https://www.mapillary.com/app/?pKey=753623260265276) and the
[grille under the arch](https://www.mapillary.com/app/?pKey=1175731460094158).
Compare the [tree pocket and hydrant](https://www.mapillary.com/app/?pKey=994606262037415),
[gallery drive](https://www.mapillary.com/app/?pKey=351605544511383)
and [raised curb](https://www.mapillary.com/app/?pKey=407465298956469).
The register names the creators and CC BY-SA 4.0 terms for each photograph.
The model uses original geometry and flat materials. No photos are embedded.

## Estimates and open questions

The terrain lattice follows the viewer's processed Copernicus surface.
The modeled deck elevation is 22.57 m above the project datum. The
smallest sampled opening under its longitudinal beams is about 4.9 m in
the model. Neither figure establishes a real clearance. The landing
heights, stair divisions, width, canopy curve, doors, exact pier and lamp
positions, foliage and the 145 m stretch of curb treatment are interpretations.
The short north-side link on the map is a footway. Its change in height
is inferred from the visible stairs. The unseen approach, street
furniture and shop interiors would benefit from newer open views. The
scene is a visual model and provides no directions or safety guidance.

## Rebuild

Use the repository's Blender 5.3.1 environment from the root. The terrain
bounds are in the plan. The generator samples the same triangles as the
viewer. Each distance bake uses the saved Blender collections.

```sh
"$BPY" -B models/skyline/concordia.py
"$BPY" -B scripts/native_lod.py --only concordia
"$BPY" -B scripts/check_blender.py concordia
node --test scripts/concordia.test.js
npm run credits
```

The tests probe the exported mesh from above and below. They check the
slabs, turns, vertical openings and the traffic lanes at all three detail
levels. A lane probe does not validate a real-world bridge specification.
