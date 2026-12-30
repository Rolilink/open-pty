# Cinta Costera park in Calidonia

Start at `/#C1-cinta-calidonia`. Five Blender scenes share the Calidonia waterfront.
The through cycleway follows 1,712.59 m of w499546982 and the adjacent
footway follows 1,716.02 m of w147097595. Their north ends are clipped to
the same administrative boundary, r11381614. The tile surfaces continue
into Bella Vista. The separately mapped Mirador loop and spur remain
intact. Calidonia has 77 additional paths totaling 5,279.69 m of mapped
centreline. Branch overlaps are dissolved within each scene.

To visit Gazebo 1, the training centre and the southern crossing, use
the [six western stops](cintasur.md). See the [additional credits](../../SOURCES.md#checkpoint-31)
for the palm details and the scope of the open visual references.

## What comes from the map

[The plan](cinta.plan.json) is a projected subset of the pinned
26 December 2026 Panama extract. Each entry includes the OSM object
type, ID, version, modification date and relevant tags. Projected
coordinates use metres east and south. The Calidonia relation identifies
the clipping boundary. Its full ring is in the original extract.
[Grade controls](cinta.grades.json) are convex hulls of the listed ways.
Both datasets are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

We used OSM to locate four footbridges and their approaches, six sports
courts, four distinct play areas, three service pavilions, a gazebo, the
two-level sports centre, the landmark bases and the lookout point.
The OSM name for n14443533404 is “Mirador de Pacífico”. The viewer
uses “Mirador del Pacífico” for that same point. The training centre
name follows w300746718. The Mirador play polygons w583575372 and w696151098 have identical
coordinates and produce one playground. The three northern and one
southern basketball courts have estimated markings and fixtures.

The park includes 82 mapped tree locations and 66 mapped benches.
The centre of bench n4968781424 lies just inside the estimated shoulder
on w1422723374. Its seat tuple includes a third value, a 1.12 m setback
away from traffic. The original source node is unchanged.
Another 213 trees have null IDs. Those trees and 180 low planting groups
are estimates within mapped green areas. The 59 lamps, directions of
seats, planting species, roof forms, colours, path widths and most vertical
dimensions are estimates. Road markings follow nine explicit OSM lane
counts. Bridge clearance, lighting, playground equipment, water jets,
operating state and the abstract monument details are illustrative.
The [source register](../../SOURCES.md#checkpoint-25) distinguishes
the open photographic evidence from these interpretations.

## Geometry and placement

Use metres and place each unscaled, unrotated GLB at the corresponding
`x, groundM, z` in [native.json](../native.json). East is +X, up is +Y,
south is +Z. The .blend files are Z-up with +Y north. The lat/lon origin
is 8.97°, −79.52°. The viewer uses 109967 metres per degree of longitude
and 110601 metres per degree of latitude. For relative coordinates in
another engine, subtract the same world origin from every sector.
The ground value is the lowest point of the exported geometry. It may
be below sea level where the breakwater enters the water. The vertical
range shown below is the mesh extent, including foundations and trees.

| Scene | World X, Y, Z (m) | Vertical range (m) | Far / mid / full triangles |
| --- | --- | ---: | ---: |
| [North](cintanorte.md) | −994, −1.58, −145 | 15.486 | 7,794 / 23,820 / 43,793 |
| [Balboa](cintabalboa.md) | −1250, −1.58, 237 | 14.560 | 15,443 / 42,338 / 72,893 |
| [Paseo](cintapaseo.md) | −1498, −1.58, 589 | 14.291 | 7,211 / 19,937 / 37,092 |
| [South](cintasur.md) | −1673, −0.03564, 923 | 14.171 | 12,402 / 30,912 / 59,286 |
| [Mirador](cintamirador.md) | −1580, −1.58, 951 | 12.655 | 12,822 / 27,476 / 44,013 |

Use the park together with the processed height field, land boundary
and the ocean layer at −1.4 m. Standalone GLBs include the park assets,
selected lawn surfaces and paving. The surrounding continuous ground,
buildings, avenues and sea are separate layers. Exclude the five listed
building replacements and 91 road IDs from generic meshes. Two of those
paths loop through their own junction and have two tile records each.
Do not suppress the entire through paths. Their two clip points are in the
plan. Use the returned ground value at the park, including foundation
transitions. A single flat pad would bury parts of the paths.

## Ground and bridge checks

The original Copernicus WorldDEM-30 surface is resampled and adjusted.
The ten estimated grade controls sit on the locally refined 5 m mesh.
Heights use EGM2008. The source surface includes roofs and vegetation.
Cells outside the affected waterfront keep the original profile.
The exposed face along the sea side of w834011716 reaches −1.58 m.
The other foundations keep the established 0.65 m embedment limit.

| Crossing | Midspan surface (m) | Minimum over modeled road and stripes (m) | Steepest ramp segment |
| --- | ---: | ---: | ---: |
| w300746742 | 10.52 | 5.23 | 8.49% |
| w300746741 | 9.90 | 5.21 | 7.42% |
| w264349670 | 9.29 | 5.24 | 9.20% |
| w300746756 | 10.44 | 5.13 | 8.61% |

The clearance audit used the overlapping faces of the road and bridge
triangles. [The regression test](../../scripts/cinta.test.js) clips the
undersides against road faces, including lane paint and shoulders, at all
three resolutions. It also samples the through and side paths, verifies
the full-precision seam points and checks each landing against the local
ground. Compact meshes round each coordinate to centimetres. The 56 piers clear the modeled roads and walks. The ramp
ends meet ground +0.35 m. The highest absolute grade sampled along the
paired promenade was 5.8%, and along the Mirador routes it was 6.0%.
All values describe an artistic reconstruction. They cannot be used
as engineering, accessibility or navigation measurements.

## Rebuild the park

Run from the repository root with Node dependencies installed. The Python
environment must contain Blender's background module (bpy 5.3.1) and
Shapely 2.1.2. No image downloads or API credentials are required.

```sh
# Run this block with a POSIX shell such as sh or bash.
ids="cintanorte cintabalboa cintapaseo cintasur cintamirador"
for id in $ids
do
  .venv-blender/bin/python -B "models/skyline/$id.py" || exit 1
done
.venv-blender/bin/python -B scripts/native_lod.py --only $ids
.venv-blender/bin/python -B scripts/check_blender.py $ids
node scripts/check_sources.mjs
node --test scripts/cinta.test.js scripts/east.test.js
```

The wrappers call [cinta.py](cinta.py), which reads the plan and samples
the viewer's terrain through [cinta_ground.mjs](../../scripts/cinta_ground.mjs).
Each bake saves, reopens, exports and reimports a four-material GLB with
vertex colours. Every part remains editable in one of seven collections.
The lightweight versions omit objects prefixed `Near ` or `Mid ` and
round to centimetres. Compare each printed PLACEMENT against the registry
after any shape or elevation edit. Verify the full exports in both
Three.js and Godot. This checkpoint produced the same triangle counts,
complete vertex colours and world-space bounding boxes within 0.1 mm.
Game collision, routing and scene streaming outside the viewer require
separate integration.

## By water

Continue to the [yacht club](clubdeyates.md) or the [fishing pier and market](puertofiscal.md).
Their separate Blender files share the same waterfront datum.

## East of Calidonia

Continue along both mapped paths through [Bella Vista and Marbella to Plaza de la Democracia](cinta_east.md). The original survey cut is the shared edge between Blender sections.
