# Atalaya, Element and Calle 32 Este

[Calidonia · C1](https://github.com/Rolilink/open-pty/issues/18) · [Source notes](../../SOURCES.md#checkpoint-33) · [Terrain](../../TERRAIN.md#checkpoint-33)

Look inland from Avenida Balboa at `/#C1-atalaya`. The warm panels of
the lower tower face the avenue. Next door, `/#C1-element` shows the
coloured gallery edges and dark base. Follow `/#street-paseo32` to see
three street entrances behind them. The [view list](../../AVENIDAS.md#calle-32-este--checkpoint-33)
has direct links. The corresponding Godot controls use the arrow keys.

| Godot stops | Site, assets and credits | Editable parts | Far / medium / near triangles |
| ---: | --- | ---: | ---: |
| 31–32 | [Atalaya](atalaya.md) | 30 | 3,724 / 6,882 / 12,482 |
| 33–34 | [Element](element.md) | 29 | 4,806 / 9,060 / 17,080 |
| 35–36 | [Edificio Balboa 32](balboa32.md) | 8 | 2,380 / 3,832 / 5,176 |
| 37–38 | [Two low buildings](casas32.md) | 16 | 1,396 / 2,592 / 3,084 |
| 39–40 | [Southwest sidewalk](paseo32.md) | 11 | 3,720 / 4,084 / 12,060 |

The table counts the shipped triangles. The reduced pavement bakes exclude
faces that collapse during centimetre rounding. The fully detailed GLB
uses four finish groups in one mesh per scene. All editable scenes have
seven nonempty collections. Use unit scale and each [registered translation](../native.json)
in metres. The GLBs already use X east, Y up and Z south. Subtract the
same origin from all positions when loading a smaller tile.

## Reading the block

The [original tower plan](sur.plan.json) gives Atalaya 13 levels and a
two-level wing. Element has 37 levels including the seven-level podium.
The 2012 photograph names Atalaya. The identification of Element is
probable. Colours, the sequence of planted balconies, the recessed
partitions behind Element’s rails and obscured façades are estimates.

The [Calle 32 plan](calle32.plan.json) keeps the three lower buildings
separate. The shared [loader](calle32.py) reads the building footprints.
The [paving plan](paseo32.plan.json) uses the same door anchors. The
buildings use the footprints and levels in the dated map. Their
appearances and entrance positions are estimates. Only nearby street
context was visible in the [cleared Mapillary photographs](../../MAPILLARY.md#atalaya-element-and-calle-32-este).

The old 4 m display width for the driveway beside Balboa 32 intersected
the footprint. The [renderer](../../src/west.js) uses a 2.8 m strip
for that single way. Its centreline, the gate position in the source
data and the width of the rear drive stay intact. This leaves about
12 cm between the modelled building and the nearest edge. The front
paving stops before the drive.

## Rebuild

Follow the [contributor setup](../../CONTRIBUTING.md) first. Run from
the project root with its Blender 5.3.1 Python environment and Node
dependencies. The retained plans suffice for a rebuild.

```sh
for site in atalaya element balboa32 casas32 paseo32
do
  .venv-blender/bin/python -B "models/skyline/$site.py"
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py atalaya element balboa32 casas32 paseo32
.venv-blender/bin/python -B scripts/native_lod.py --only atalaya element balboa32 casas32 paseo32
node --test scripts/calle32.test.js scripts/sur.test.js scripts/east.test.js
```

The [block checks](../../scripts/calle32.test.js) sample each entrance,
the fitted walk and the driveway edges. They also check the roofs,
foundation depths and the separation of photo evidence from estimates.
Use the [tower checks](../../scripts/sur.test.js) for the two higher sites.

## Credits and reuse

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and make a public derivative database available under
the same terms. See the [source register](../../SOURCES.md#checkpoint-33)
for the original file versions, licences and the terrain credit.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for the independently authored code, text, tests and original modelling
details added in this pass to the five scenes and their viewer integration.
No attribution is required for those additions. Existing material, map
data, elevation data, photos and their notices keep their own terms.
