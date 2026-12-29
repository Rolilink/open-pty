# Calidonia · Avenida Balboa

Five buildings and the street at their feet face Cinta Costera. Enter
`/#C1-avenida` for the aerial view. For each ID below, use `/#C1-ID`
for the exterior and `/#street-ID` for pedestrian height. For example,
`/#street-skyres` looks into the entrance on the Balboa frontage.
The older `/#C1-yacht-street` also opens an elevated podium view.

| Scene and source notes | ID | X, Y, Z in metres | Vertical extent | Assemblies | Far / mid / near triangles |
| --- | --- | --- | --- | ---: | ---: |
| [Sky Residences](skyres.md) | `skyres` | -1094.249, 6.03, -255.838 | 163.2 m estimate | 32 | 3,896 / 13,738 / 21,716 |
| [P.H. Balboa Point](balboapoint.md) | `balboapoint` | -1105.223, 6.03, -227.57 | 28.8 m estimate | 38 | 1,808 / 4,226 / 6,406 |
| [P.H. Yacht Club](yacht.md) | `yacht` | -1138.701, 6.03, -193.603 | 196 m tag | 44 | 2,217 / 7,393 / 13,367 |
| [Edificio Torre Miramar](torremar.md) | `torremar` | -1152.863, 6.03, -168.423 | 48 m estimate | 35 | 1,484 / 4,650 / 7,604 |
| [P.H. La Ensenada](ensenada.md) | `ensenada` | -1164.49, 5.75, -88.105 | 96 m estimate | 18 | 1,698 / 4,118 / 9,876 |
| [Avenida Balboa · Acera de Calidonia](acera.md) | `acera` | -1100, 5.21123, -179 | 7.63 m span | 21 | 5,307 / 8,515 / 15,111 |

## Scale and assembly

The buildings follow [the five mapped parents and twelve parts](balboa.plan.json).
The [street plan](acera.plan.json) records the junctions, bus stop,
fence, gate, footway and three paths at the landing. Both files use
the local OSM projection. X increases east and Z south, from
longitude −79.52 and latitude 8.97, at 109,967 m per degree of longitude
and 110,601 m per degree of latitude. Each parcel's counterclockwise
authoring frame faces the water along local −Y. The Blender writer
rotates it into east, north, up before export.

Load each GLB once. In Godot 4 or Three.js, translate it by the XYZ
origin in [the registry](../native.json) and retain unit scale. The Y
origin is an absolute model grade in metres on EGM2008. Do not add the
terrain a second time. A floating origin must apply the same offset to all
six files. The pavement's origin is its lowest buried corner. The height
field is its mesh span. It does not encode a structure height.

Each GLB is self-contained, indexed and uses four opaque finishes with
vertex colours. The six full-detail scenes total 188 editable assemblies
and 74,080 triangles. The two lighter levels contain 42,640 and
16,410 triangles. They use the same origins and centimetre positions.
Only the four-point crossing replaces a generic path. Each building
replaces just its own parent and covers its assigned parts.

## Reproduction

Use the project's existing Blender environment with bpy 5.3.1. Run at
the repository root with Node dependencies present. The shared writer
in [point.py](point.py) handles scene setup and mesh equality after
reimport. [balboa.py](balboa.py) adds the parcel frames. The acera
generator uses the park's original terrain sampler and mesh helpers.
The source imagery stays outside the build and repository.

```sh
for site in skyres balboapoint yacht torremar ensenada acera
do
  .venv-blender/bin/python -B models/skyline/"$site".py
done
.venv-blender/bin/python -B scripts/check_blender.py skyres balboapoint yacht torremar ensenada acera
.venv-blender/bin/python -B scripts/native_lod.py --only skyres balboapoint yacht torremar ensenada acera
node scripts/check_sources.mjs
node --test scripts/balboa.test.js models/skyline/yacht.test.js scripts/cinta.test.js
```

The [block checks](../../scripts/balboa.test.js) exercise occupancy,
plot boundaries, all detail levels, street continuity and approach
slopes. The [tower checks](yacht.test.js) also sample all 50 upper
courses and the crown, entrance and podium. Godot 4.7.2 and Three.js
loaded the same GLB bytes at the same origins, with identical triangle,
vertex and colour counts. Differences in measured world bounds stayed
under 0.11 mm. That is an interoperability check. It gives no indication
of survey accuracy.

Plan © OpenStreetMap contributors, ODbL 1.0. The models use the
[terrain estimates and notices](../../TERRAIN.md) and the open evidence
in [source checkpoint 26](../../SOURCES.md#checkpoint-26). No new use
of held imagery is implied by a shared viewer ID.
