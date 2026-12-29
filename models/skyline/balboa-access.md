# From the Cinta Costera footbridge to Avenida Balboa

The inland approach splits at [the bend](https://www.openstreetmap.org/node/3048489172/history/4).
Following the longer arm to the parking boundary misses the marked crossing.
The table below describes the OSM graph in the December 2026 extract.
It carries no claim about present conditions or access rights.

| From the bend | Distance along mapped way | Endpoint |
| --- | ---: | --- |
| w300746723 towards the parking area | 182.60 m | n6521714814, also vertex 8 of the parking outline |
| w300746748 towards Avenida Balboa | 43.42 m | n3048489218 on the bay-side roadway |
| Same branch, continuing across the median | 59.15 m total | n3048489220 on the inland roadway |
| Same branch to its end | 63.90 m total | n3048489223 |

[The parking edge](parqueobalboa.md) and [the crossing](crucebalboa.md)
are distinct scenes. The [footbridge and loop ramp](cintasur.md) remain
in the earlier scene. w300746723 meets the span w300746756 at n3048489229.
A shared polygon vertex does not create a pedestrian edge across the lot.
The service aisle ends 13.80 m away in plan. That straight-line measurement
describes the gap between mapped endpoints only.
A verified open survey of the boundary would improve this area.

## Inspect both scenes

| Godot | Three.js | What to check |
| ---: | --- | --- |
| 41 | `/#C1-parqueobalboa` | Parking outline and dark service strip |
| 42 | `/#street-parqueobalboa` | The estimated bays from the service aisle |
| 43 | `/#C1-crucebalboa` | Markings across both carriageways |
| 44 | `/#street-crucebalboa` | Median and illustrative push buttons |

Use the [Godot sample](../../examples/godot/README.md) for its four context
blocks. The browser loads the same native exports and compact silhouettes.
Select a surface in the browser to see the source links and estimated elevation.

## Recheck the graph

With Python 3.11 or later and the `osmium` package, pass the unchanged
[dated Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
to the [checker](../../scripts/check_balboa_access.py). Keep the extract
in the ignored cache. From the repository root, run

```sh
.cache/venv/bin/python -B scripts/check_balboa_access.py .cache/panama-261226.osm.pbf
```

The script verifies SHA-256 before parsing, checks the ways incident at
ten nodes and prints projected lengths in the project grid. It visits
628,591 ways. A new snapshot requires new evidence and a separate review.
The two scene rebuilds below only require the retained plans and project data.

## Rebuild

Start with the [contributor setup](../../CONTRIBUTING.md). Run the following
from the project root with Blender 5.3.1 Python and project dependencies.

```sh
.venv-blender/bin/python -B models/skyline/parqueobalboa.py
.venv-blender/bin/python -B models/skyline/crucebalboa.py
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py parqueobalboa crucebalboa
.venv-blender/bin/python -B scripts/native_lod.py --only parqueobalboa crucebalboa
node --test scripts/balboa_access.test.js scripts/oeste.test.js scripts/east.test.js
```

[Geometry tests](../../scripts/balboa_access.test.js) use all three levels
to check the joint at the parking boundary, separation from the service
strip and continuity to the park walk. They compare the stored terrain
values to the grid before viewer adjustments. The source model can
retain local height errors from trees and structures.

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and provide public derivative databases or qualifying
changes under ODbL. [Source notes](../../SOURCES.md#checkpoint-34)
link to per-feature versions. The two scene registers describe OSM inputs.
Each plan separately records the original-work terms, the terrain sources,
licence, required credit and disclaimer. See the [elevation notes](../../TERRAIN.md#checkpoint-34).
No photography was used to model these scenes.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for the original details, prose, tests and code added in this pass.
Previous work and external data retain their own terms.
