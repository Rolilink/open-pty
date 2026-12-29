# Marañón · Calidonia

Start at `/#C1-calidonia-maranon`. Bay View spans a tile boundary. Its
rounded wings and raised glazed oval are visible from the waterfront.
Behind it, two much lower blocks form Plaza del Pacífico. The yellow
edge strips and entrance gates of the bus shelter are easiest to see
from the platform.

| Site | Aerial view | Street view | X, Y, Z in metres | Far / mid / near triangles |
| --- | --- | --- | --- | ---: |
| [P.H. Bay View](bayview.md) | `#C1-bayview` | `#street-bayview` | −2020.462, 4.73, 1050.56 | 2,412 / 9,194 / 29,474 |
| [P.H. Plaza del Pacífico](plazapacifico.md) | `#C1-plazapacifico` | `#street-plazapacifico` | −1965.136, 4.47, 1014.057 | 2,020 / 5,752 / 12,906 |
| [Zona Paga del Marañón](zonapaga.md) | `#C1-zonapaga` | `#street-zonapaga` | −2147.87, 6.34822, 963.257 | 1,784 / 4,316 / 9,654 |

## Placement and streaming

The [building plan](maranon.plan.json) preserves two parent footprints
and nine parts. The [shelter plan](zonapaga.plan.json) records the roof
and 16 neighbouring features. X increases east from longitude −79.52 at
109,967 m per degree. Z increases south from latitude 8.97 at 110,601 m
per degree. Blender uses Z up. The self-contained GLBs use Y up.

Place each individual GLB once at the [registered coordinates](../native.json)
with unit scale and no rotation. Overview nodes already carry that
translation. Replace just the matching node as the camera approaches.
Bay View and the shelter belong to `-2_0`. Plaza del Pacífico belongs
to `-1_0`. Load the neighbours near a boundary so the part of Bay View
east of X = −2000 remains visible. The 113 editable assemblies export
to four finish groups per site. All three models together use 6,216,
19,262 and 52,034 triangles at increasing detail.

The sample uses a 4 km square of context blocks. One of those blocks
has terrain, streets and buildings without detailed replacements.
The [road clipper](../../scripts/block_roads.mjs) interpolates the
centre line height at each block edge before the mesh is widened.
The [terrain guide](../../TERRAIN.md#checkpoint-30) gives local grades.

## Rebuild

Run these commands at the project root with the Blender 5.3.1 Python
environment and Node dependencies installed. The building generators use
[maranon.py](maranon.py) and the existing Balboa writer. The shelter generator
samples the viewer's relief. The local pause file is `.cache/PAUSE`.
When working from a linked checkout, set `OPEN_PTY_PAUSE` to the shared
pause file as well.

```sh
for site in bayview plazapacifico zonapaga
do
  .venv-blender/bin/python -B "models/skyline/$site.py"
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py bayview plazapacifico zonapaga
.venv-blender/bin/python -B scripts/native_lod.py --only bayview plazapacifico zonapaga
node --test scripts/maranon.test.js scripts/block_roads.test.js
```

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), Geofabrik Panama,
26 December 2026. [Evidence and limitations](../../SOURCES.md#checkpoint-30)
include the reference panorama and the limitations of the Mapillary
coverage check. Only mesh geometry and colour are included in the GLBs.
