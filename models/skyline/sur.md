# Calidonia Sur

Start at `/#C1-calidonia-sur` to look inland from the bay. Four new
buildings face the park on either side of the existing Rivage tower.
Follow the south side of Avenida Ecuador to Avenida Balboa, then visit
the three public walks between Ecuador and Calle 31 Este. The junction
gaps keep intersecting roads open.

Use `/#C1-ID` to see each exterior and `/#street-ID` to see its entrance
or public space. The [view list](../../AVENIDAS.md#calidonia-sur--checkpoint-27)
gives the complete names.

| Site and credits | ID | X, Y, Z in metres | Vertical extent | Assemblies | Far / mid / near triangles |
| --- | --- | --- | --- | ---: | ---: |
| [Destiny Tower](destiny.md) | `destiny` | -1442.332, 6.08, 248.826 | 182 m OSM tag | 43 | 4,288 / 7,754 / 14,436 |
| [Café Boulevard Balboa](boulevard.md) | `boulevard` | -1451.114, 6.08, 276.302 | 3.2 m estimate | 17 | 718 / 1,810 / 5,118 |
| [P.H. Element](element.md) | `element` | -1553.787, 6.08, 391.123 | 118.4 m estimate | 29 | 4,806 / 9,060 / 17,080 |
| [Edificio Atalaya](atalaya.md) | `atalaya` | -1528.163, 6.08, 373.594 | 41.6 m estimate | 30 | 3,724 / 6,882 / 12,482 |
| [Avenida Ecuador · Calidonia](ecuador.md) | `ecuador` | -1460, 5.64988, 211 | 14.89278 m span | 52 | 9,210 / 15,760 / 24,268 |
| [Avenida Balboa · Ecuador a Calle 31 Este](balboasur.md) | `balboasur` | -1467, 5.25155, 338 | 9.28857 m span | 34 | 3,901 / 5,955 / 11,083 |

Atalaya and Element now use the [Calle 32 evidence and revised galleries](calle32.md).
The original parcel boundaries and vertical extents remain unchanged.

## Assembly in Godot and Three.js

The [building plan](sur.plan.json) preserves four parent ways and six
parts. The [Ecuador](ecuador.plan.json) and [Balboa](balboasur.plan.json)
plans use the same OSM projection. X increases east from longitude
−79.52 at 109,967 m per degree. Z increases south from latitude 8.97
at 110,601 m per degree. The Blender generators use east, north and
up. The GLB exports are already Y-up.

Use one translation from [the site register](../native.json) per GLB
and keep unit scale. Subtract the same tile origin from every position
when placing tile children. Y is the absolute placement on EGM2008.
The street scenes include changes in grade and buried edges. Their
spans are independent of building heights. See [terrain](../../TERRAIN.md)
for the local ground assumptions.

The six high-detail exports contain 76,033 triangles and 190 editable
source assemblies. Each export uses four material groups with vertex
colours. The mid and far levels contain 43,687 and 23,397 triangles.
Load one level per site. Remove the generic mass of each replaced parent
and its parts. Retain the roadway geometry on both avenues. For the
park crossing use the junction in [west.js](../../src/west.js) at the
first turn on w264349667 to avoid a duplicate path.

## Rebuild

Run at the repository root with the project's Blender 5.3.1 Python
environment and Node dependencies. The [shared writer](sur.py) loads
the new lots without changing the earlier Balboa scenes. Street meshes
sample the viewer's triangulated surface through
[cinta_ground.mjs](../../scripts/cinta_ground.mjs).

```sh
for site in destiny boulevard element atalaya ecuador balboasur
do
  .venv-blender/bin/python -B "models/skyline/$site.py"
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py destiny boulevard element atalaya ecuador balboasur
.venv-blender/bin/python -B scripts/native_lod.py --only destiny boulevard element atalaya ecuador balboasur
node --test scripts/sur.test.js
```

Each site links to an individual register. Plan © OpenStreetMap
contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
See [the source register](../../SOURCES.md#checkpoint-27) for the
Mapillary and Wikimedia Commons checks, geographic data and visual
uncertainty. The façades and public fittings are interpretations.
