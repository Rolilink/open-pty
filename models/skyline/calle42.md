# Three towers on Calle 42

Start at the corner of Calle República de Bolivia. Looking east from
[Aquazul](aquazul.md), the blue corner gives way to the nine levels
of bronze screens at [Nuovo](nuovo.md). Farther down the street, the
upper floors of [Marina Terraces](marina.md) narrow toward the bay.

| Above | Street | Subject | Godot |
| --- | --- | --- | ---: |
| `/#C1-marina` | `/#street-marina` | Marina Terraces and its diagonal tower edge | 55–56 |
| `/#C1-nuovo` | `/#street-nuovo` | Nuovo and its recessed podium entrance | 57–58 |
| `/#C1-aquazul` | `/#street-aquazul` | Aquazul and its chamfered street corner | 59–60 |

Calle 42 w265048833 is tagged as asphalt with two lanes and one-way
traffic. The display retains its 10 m width. The estimated lane
divider leaves a gap at the service road and Calle República de
Bolivia. The side streets and the rear parking aisle retain their
centre lines without added stripes. Their displayed widths are
estimates. No pedestrian crossing, entrance path or route is inferred.

## Reading the footprints

The [audit](calle42-audit.json) locates all three sites within
Calidonia r11381614 v10 in tile `-1_-1`. Areas use the local planar
grid. The last column gives estimated heights above the model bases.

| Site | Footprint | Upper footprint | Levels including base | Base levels | Estimates for base and total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aquazul | 1,155.69 m² | 401.53 m² | 20 | 3 | 11.36 m / 68.16 m |
| Nuovo | 2,007.05 m² | 1,092.31 m² | 34 | 9 | 30.85 m / 112 m |
| Marina Terraces | 883.67 m² | 429.90 m² | 30 | 7 | 22.45 m / 96 m |

At Nuovo and Marina Terraces, two complementary polygons fill each
outline. The smaller number of levels determines where the lower
volume stops. At Aquazul, the lower polygon already covers the entire
footprint and the upper ring lies inside it. Adding the two areas
would double-count 401.53 m².

The audit checks all six pairs between the three outlines and White
Tower. Nuovo and Aquazul share about 34.83 m of boundary. Marina
Terraces and White Tower share about 14.18 m. No pair has a positive
area overlap. Trims and screens fit inside their own footprints.

## What remains open

None of the nine building and part ways gives a measured height.
The extract has no entrance or footway connection on these three
outlines. The [ground ranges](../../TERRAIN.md#checkpoint-36) come
from the processed surface model. Façades, finishes, interior
thresholds and entrances are illustrative. No access is asserted.

A contributor can check one doorway, the roofline of one building,
or a sidewalk connection. Look for a claim in
[issue #18](https://github.com/Rolilink/open-pty/issues/18), name
your building or street segment there and use `Refs #18` in the PR.
The [mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
explains how to document open evidence. Keep provisional details
labelled until the source can be checked.

## Reproduce the check

The [checker](../../scripts/check_calle42.py) verifies the SHA-256
of the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Keep the dated file in the ignored cache. The audit used Python
3.12, osmium 4.2.0 and Shapely 2.1.2. The default check compares
the entire output with the committed report. Add `--json` to print
a fresh report.

```sh
.cache/venv/bin/python -B scripts/check_calle42.py .cache/panama-261226.osm.pbf
```

## Rebuild the models

Follow the [contributor setup](../../CONTRIBUTING.md) from the repository
root. The generators use the retained plans and local project code.
No API token, photographer's original or PBF is needed for this step.

```sh
for scene in marina nuovo aquazul
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py marina nuovo aquazul
.venv-blender/bin/python -B scripts/native_lod.py --only marina nuovo aquazul
node --test scripts/calle42.test.js scripts/east.test.js
```

The [tests](../../scripts/calle42.test.js) check names, tags, polygon
vertices, contact with the terrain, estimated door approaches, floor
setbacks and lane markings. The [Godot sample](../../examples/godot/README.md)
reuses the models and cameras from the web scene.

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer any publicly used derivative database
or qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-36) licence, credit and disclaimer.
The [sources](../../SOURCES.md#checkpoint-36) record the limits of
the imagery search. No external image or texture was used.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original code, tests, prose and modelling details in this pass.
External data and pre-existing work retain their own terms.
