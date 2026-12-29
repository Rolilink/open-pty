# Basílica Don Bosco and Avenida Central

Open `/#street-basilica` to see the square bell tower on the left,
the rose window and the white arcade. Switch to `/#C1-basilica` for
the nave, its sloping side roofs and the three rear sections. The
[gate and steps](../../AVENIDAS.md#don-bosco--checkpoint-46) belong
to the street layer. The church is a separate editable Blender scene.

[Blender generator](basilica.py) · [Plan](basilica.plan.json) · [Source records](basilica.sources.json) · [Block audit](basilica-audit.json)

## Tour the block

The [web cameras](../../AVENIDAS.md#don-bosco--checkpoint-46) match the
[Godot stops](../../examples/godot/README.md). Each group has an aerial
view followed by two street views. The heights below include foundations
and rooftop details. Only the bell tower has a height tag in metres.

| Stops | Site | Roof | Estimated height above model base |
| --- | --- | --- | ---: |
| 146–148 | Basílica Don Bosco | Eight parts | 32.93 m |
| 149–151 | [Edificio Central](central34.md) | Flat | 20.14 m |
| 152–154 | [Edificio La Granja](granja.md) | Gabled | 22.10 m |
| 155–157 | [Edificio Saloon](saloon.md) | Flat | 21.22 m |

## One church across two tiles

The [outline](https://www.openstreetmap.org/way/255532408/history/10)
covers 1,540.87 m². Some 300.03 m² lie in the western tile `-2_-1`.
The model origin lies in `-1_-1`, which owns the single replacement.
Keep the eight parts in the same scene so the western roofs remain
attached to the nave when switching levels of detail.

| Way | Part | Map evidence |
| --- | --- | --- |
| w1490874654 | Front gallery | One level |
| w1490874655 | Bell tower | Brick construction and 30 m height |
| w1490874657 | Side aisle | Two levels and a single slope facing 225° |
| w1490874658 | Side aisle | Two levels and a single slope facing 45° |
| w1490874659 | Nave | Three levels and a gable |
| w1490874660, w1490874661, w1583038175 | Rear sections | Three levels each |

The [height calculation](../../TERRAIN.md#checkpoint-46) uses the
ground under the tower. Its footprint shares a 5.78 m edge with
w387026452. The [main entrance](https://www.openstreetmap.org/node/13663758892/history/1)
is on the outer edge of the gallery. The recessed door, threshold,
steps and planting are original estimates. The door location in the
model does not establish which route is open.

## Two views of the façade

* [Carmen Miranda S., 30 September 2012](https://commons.wikimedia.org/wiki/Special:PermanentLink/1283835583),
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The central arch, gable, circular window and terracotta recesses are visible.
* [MrJaca26, 15 February 2024](https://commons.wikimedia.org/wiki/Special:PermanentLink/1220900228),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The wider view shows three white bays on each side of the portal,
  a square tower with a projecting cornice and railings along the front.

Both images informed architectural observations only. No pixels, text
or figurative artwork were copied. The side and rear elevations, exact
dimensions and finishes remain estimates. Retain the author, licence
and change notices when reusing photographs. Adaptations of the 2012
photograph require the same or a compatible licence. The
[Mapillary search](../../MAPILLARY.md#basílica-don-bosco-and-avenida-central)
recorded candidates only.

## Check the side streets

Claim one of the three adjacent buildings in
[issue #18](https://github.com/Rolilink/open-pty/issues/18).
Read the [open mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
and identify the street corner or a second structure in an openly
licensed view. Find the entrance bay and distinguish a door from a
shutter, grille or window. Retain the observation date and uncertainty.

A research-only PR can use `Refs #18` and the way ID. Record the
author, source revision, date, licence link, attribution and how the
view was located. Keep images, tokens and personal details out of Git.
A nearby coordinate alone cannot locate an entrance.

## Reproduce the checks

Use the [contributor setup](../../CONTRIBUTING.md). The retained plans
suffice for rebuilding. The four scenes have seven editable Blender
collections and four finish groups apiece.

```sh
for scene in basilica central34 granja saloon
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py basilica central34 granja saloon
.venv-blender/bin/python -B scripts/native_lod.py --only basilica central34 granja saloon
node --test scripts/basilica*.test.js
```

For the [independent audit](../../scripts/check_basilica.py), place
the [26 December 2026 extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. The audit uses Python 3.12, osmium 4.2.0 and
Shapely 2.1.2. It checks the digest and compares the report byte for
byte. It tests positive-area intersections with closed part ways,
including the union of all eight church parts. Other relation-based
geometry could need separate checks. In a shared worktree set
`OPEN_PTY_PAUSE` to the main checkout's marker.

```sh
.cache/venv/bin/python -B scripts/check_basilica.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. Each plan preserves the processed
[terrain](../../TERRAIN.md#checkpoint-46) notice and disclaimer.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original modelling details, code, tests and writing in this pass.
Existing work and [external inputs](../../SOURCES.md#checkpoint-46)
retain their own terms.
