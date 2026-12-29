# Avenida Ecuador west of Avenida México

At `/#street-ecuadoroeste`, follow the yellow kerb past four palms.
[Residencial México](mexico.md) stands opposite the planted strip.
Behind it, [Las Dunas](dunas.md) and [Turístico Cancún](cancun.md)
face Calle 33 in the model. Only the positions, building outlines and
level counts are established for these residences.

[Blender generator](ecuadoroeste.py) · [Plan](ecuadoroeste.plan.json) · [Source records](ecuadoroeste.sources.json) · [Block audit](ecuadoroeste-audit.json)

## Tour the block

The [web cameras](../../AVENIDAS.md#avenida-ecuador-oeste--checkpoint-45)
match the [Godot stops](../../examples/godot/README.md). Each set starts
overhead and continues with two street views. Model heights include
the embedded base and rooftop details.

| Stops | Site | Mapped levels | Estimated height |
| --- | --- | ---: | ---: |
| 134–136 | [Residencial Las Dunas](dunas.md) | 5 | 19.50 m |
| 137–139 | [Residencial Turístico Cancún](cancun.md) | 3 | 12.49 m |
| 140–142 | [Residencial México](mexico.md) | 5 | 19.08 m |
| 143–145 | Avenida Ecuador west median | — | 16.86 m from the model base |

## Where the planting fits

[The north carriageway](https://www.openstreetmap.org/way/380227014/history/9)
and [the south carriageway](https://www.openstreetmap.org/way/384060298/history/8)
each have one lane. Their distance apart changes along the road.
The model keeps both routes and fits a 41.19 m strip in the wider part
of the gap. Near its western tip the kerbs meet. The road continues
past this point. The [existing median](ecuador.md) begins east of
Avenida México.

[Six open photographs](../../MAPILLARY.md#palms-and-hedges) show
grass, yellow concrete, palms and low, clipped hedges along the route.
The island outline, plant positions, quantities, species and dimensions
are design estimates. Each palm has a bowed trunk and arching fronds.
The generator measures the kerb and trunk clearance against both
the full mapped axes and the simplified streets in the display tile.
The lightest mesh keeps extra leaflet pairs to preserve the crowns.

## Eight trees between the lanes

On Avenida México, the [tree layer](../../src/mexico_trees.js)
retains the original fifteen points. Eight sit between the road axes
and seven lie outside the median. Two estimated planting beds fit the
eight trunks. The trees follow the ground and the beds follow the two
carriageways. No tree in this set establishes the location of a palm
on Avenida Ecuador.

The [display offsets](../../AVENIDAS.md#tree-positions) avoid placing
trunks on the estimated pavement. Use the original node locations for
mapping. The audit's nearest street calculation considers only its ten
selected ways. A check against [actual rendered geometry](../../scripts/ecuador_trees.test.js)
includes the surrounding roads, buildings and the older Ecuador scene.

## Check a frontage

A first contribution can focus on a single building. On
[issue #18](https://github.com/Rolilink/open-pty/issues/18), name the
way ID and the side you plan to check. Read the
[open data rules](../../.agents/skills/map-open-pty/SKILL.md) first.

1. Find an original, openly licensed view on Wikimedia Commons or offer
   your own photo under an accepted licence. Check the individual file
   and author. A search hit or location alone cannot establish a façade.
2. Use the corner of Calle 33 and Avenida México or a second identifiable
   structure to place the view. Count the visible bays and storeys.
   Note whether the shaded opening is a window or a working entrance.
3. In a small PR with `Refs #18`, record the source URL, revision, author,
   date, licence and attribution, your reasoning and what remains uncertain.
   Keep pictures, identifying details and tokens out of Git. No Blender
   installation is needed for a research note.

## Reproduce the checks

Use the [contributor setup](../../CONTRIBUTING.md). The retained plans
suffice for rebuilding. The four scenes have seven editable Blender
collections and four finish groups apiece.

```sh
for scene in dunas cancun mexico ecuadoroeste
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py dunas cancun mexico ecuadoroeste
.venv-blender/bin/python -B scripts/native_lod.py --only dunas cancun mexico ecuadoroeste
node --test scripts/ecuador*.test.js
```

For the independent [audit](../../scripts/check_ecuadoroeste.py), put the
[26 December 2026 extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. We used Python 3.12, osmium 4.2.0 and Shapely 2.1.2.
The script checks the file digest and compares its report byte for byte.
It checks all closed part ways with positive area overlap at the three residences.
It also checks building and multipolygon relations that name one of the
three outlines. It cannot rule out every possible part represented
through different relation members. A mapped contact is evidence of a shared node
or edge only. In a shared worktree, set `OPEN_PTY_PAUSE` to the main
checkout’s marker as described in the project instructions.

```sh
.cache/venv/bin/python -B scripts/check_ecuadoroeste.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or qualifying
changes under ODbL. Each plan preserves the processed [terrain](../../TERRAIN.md#checkpoint-45)
notice and disclaimer.

[edward](https://www.mapillary.com/app/user/edward), Mapillary, 27 August 2025,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
See the [six separate records](../../MAPILLARY.md#palms-and-hedges).

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original modelling details, code, tests and writing in this pass.
Existing work and [external inputs](../../SOURCES.md#checkpoint-45)
retain their own terms.
