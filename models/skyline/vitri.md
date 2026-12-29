# P.H. Vitri · Costa del Este

The editable [Blender scene](vitri.blend) and [runtime GLB](vitri.glb)
share one ground origin at **9.01078435, −79.46373590**. The origin is
the centre of the mapped outer bounds. The shaft sits toward Paseo del
Mar, well off the centre of the podium.

| Host field | Value |
| --- | --- |
| Asset | `vitri` · P.H. Vitri |
| X, Z in metres | 6187.194, −4510.790 · tile `3_-3` |
| Host placement | Ground 6.59 m, level within 108 m, taper to 145 m. |
| heightM | 280.7 above grade, from [w482165280](https://www.openstreetmap.org/way/482165280) v5 |
| replaces | `w482165280` including its unrendered parts `w1317933094` and `w1317933095` |
| Keep | Ocean Two w386075633 with parts w1317933093 and w1317933096, service drive w1259176238 and rear grass w1275076028 |
| Coordinates | Native X east, Y north, Z up. GLB X east, Y up, Z south. Apply translation once at unit scale. |

## Evidence and estimates

The [tower part](https://www.openstreetmap.org/way/1317933094) has 74
levels. Its 32 corners include the narrow inland spine and projecting
side bays. The adjoining [podium part](https://www.openstreetmap.org/way/1317933095)
has nine levels. The two parts share their irregular internal edge.
The model uses a continuous base beneath the tower. Its western edge
steps back to clear the existing Ocean Two mesh. The arcade and canopy
stay on the building side of the service drive. No road or terrain is
included.

The [2010 construction view](https://commons.wikimedia.org/w/index.php?title=File:Torre_Vitri_centro.jpg&oldid=1207644032)
by 123Hollic shows Vitri on the left beside Ocean Two, with two
pronounced shoulder reductions and a central vertical strip of openings.
It predates completion. The model interprets the nine base levels
as included in 74 total, with a 30.7 m podium and 65 residential
intervals of 3.61 m. Estimated shoulder heights are 146.22 and
200.37 m, with the roof at 265.35 m. A screened mechanical enclosure
and four vertical blades reach the mapped 280.7 m. This crown design,
the central bay-facing loggias, finish colours, glazing pattern, lobby,
garage screens, plantings and terrace layout are architectural estimates.
A completed bay elevation could not be verified from the open evidence.

The Commons candidate *Rascacielo Vitri.jpg* was excluded. Its appearance
suggested a rendering whose underlying authorship could not be confirmed.
Two verified district views were screened for context and did not establish
the finished façade. No photographic material was traced, embedded or saved.
No Mapillary source was used.

## Attribution

[Machine-readable credits](vitri.sources.json) record the source versions,
dates, licences, use, modifications and share-alike requirements. The
Commons records include the original file checksums and pinned page revisions.

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the
  [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
  dated 2026-12-26 21:21:21 UTC. Footprints were projected, rounded and
  simplified. Attribute produced works and retain ODbL obligations for
  any publicly used derivative database.
- [Torre Vitri centro.jpg](https://commons.wikimedia.org/w/index.php?title=File:Torre_Vitri_centro.jpg&oldid=1207644032),
  123Hollic, 2010-09-16, own work, 368 × 766, uploaded 2010-09-17.
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) selected
  from the available licences. Viewed unchanged for comparison.
- [Skyline Costa del Este Panamá 2017.jpg](https://commons.wikimedia.org/w/index.php?title=File:Skyline_Costa_del_Este_Panam%C3%A1_2017.jpg&oldid=1038120884),
  123Hollic, 2017-07-25, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [Panama - Costa del Este - panoramio.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_-_Costa_del_Este_-_panoramio.jpg&oldid=1124904781),
  randreu, 2014-06-19, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
  Commons records the Panoramio licence review on 2017-04-11.

The two district photographs were reduced in memory for inspection.
If redistributing these photographs, retain credits, title, source and
licence links and identify changes. Distribute adaptations of the BY-SA
photographs under the same or a compatible licence.

## Reproduce and verify

Run from the standalone project root with Python 3.13 and headless
Blender Foundation bpy 5.3.1.

```sh
.venv-blender/bin/python -B models/skyline/vitri.py
.venv-blender/bin/python -B scripts/check_blender.py vitri
```

The generator reopens 38 editable meshes in seven collections, checks
25 named materials against their Principled settings and exports one
789,748-byte GLB with indexed, opaque, vertex-coloured Concrete, Glass,
Metal and Paint groups. It compares oriented triangles at millimetre
precision, colours and finish groups after GLB reimport. The independent
host verifier measured zero vertex and area deltas.

| Native selection | Triangles | Height | Roof projection retained |
| --- | ---: | ---: | ---: |
| Far, unprefixed | 670 | 280.7 m | 96.62% |
| Mid, including `Mid ` | 5,402 | 280.7 m | 100% |
| Near, including `Near ` | 11,126 | 280.7 m | 100% |

Roof coverage samples upward faces at or above 265.35 m on a 0.5 m grid.
All six Three.js tests passed, including the 32 survey controls, open
loggias, stair windows, crown heights, neighbouring mesh and drive clearance.
Isolated, in-memory visual checks covered all three detail levels, the
entry, inland façade and roof. For integration, aim at X 6197, Z −4491
from the bay to the south-southeast, then reverse across the inland spine.
Check the shared west boundary from above and the entrance from the drive.
