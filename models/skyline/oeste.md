# Calidonia Oeste

Open `/#C1-calidonia-oeste` to look inland from the bay. The two towers
have similar estimated heights. The clearest differences are the dark
recess beside the office core and the light grid of paired windows
above the mall. Approach from the pavement to see the entrances.

| Site | Aerial view | Street view | X, Y, Z in metres | Far / mid / near triangles |
| --- | --- | --- | --- | ---: |
| [Balboa Office Center](officecenter.md) | `#C1-officecenter` | `#street-officecenter` | −1741.949, 3.27, 685.032 | 736 / 2,350 / 14,282 |
| [The Sands Apartments & Mall](sands.md) | `#C1-sands` | `#street-sands` | −1857.945, 4.44, 923.525 | 1,568 / 6,690 / 19,448 |
| [Avenida Balboa](balboaoeste.md) | `#C1-balboaoeste` | `#street-balboaoeste` | −1779, 3.15734, 833 | 7,744 / 9,768 / 13,190 |

## Placement in Godot and Three.js

The [building plan](oeste.plan.json) retains two parent outlines and
five parts. The [paving plan](balboaoeste.plan.json) records streets,
constraints and the two estimated door approaches. Both use the project's
local metre grid. X increases east from longitude −79.52 at 109,967 m
per degree. Z increases south from latitude 8.97 at 110,601 m per degree.

Each Blender source uses X east, Y north and Z up. The runtime GLBs
are already Y-up. Place the individual GLBs once at their [registered
translations](../native.json) with unit scale and no rotation. The block
overview GLB contains those translations already. Replace its corresponding
node when loading a finer level. Keep all three scenes on the same terrain
and never raise the pavement to the roof or flatten the land to a single
foundation level. See the [surface notes](../../TERRAIN.md#checkpoint-29).

The three scenes contain 84 editable assemblies. They share four material
groups per export and use vertex colours. The far, mid and near totals
are 10,048, 18,808 and 46,920 triangles. The surrounding OSM buildings,
carriageways and crossing path remain. The towers replace only their
own parcels and parts.

## Rebuild

Run these commands at the project root with the Blender 5.3.1 Python
environment and Node dependencies installed. The tower generators use
[oeste.py](oeste.py) and the existing Balboa writer. The paving generator
samples the viewer's relief. The local pause file is `.cache/PAUSE`.
When working from a linked checkout, set `OPEN_PTY_PAUSE` to the shared
pause file as well.

```sh
for site in officecenter sands balboaoeste
do
  .venv-blender/bin/python -B "models/skyline/$site.py"
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py officecenter sands balboaoeste
.venv-blender/bin/python -B scripts/native_lod.py --only officecenter sands balboaoeste
node --test scripts/oeste.test.js
```

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), Geofabrik Panama,
26 December 2026. [Evidence and limitations](../../SOURCES.md#checkpoint-29)
include the two reference photographs and the limitations of the Mapillary
coverage check. Only mesh geometry and colour are included in the GLBs.
