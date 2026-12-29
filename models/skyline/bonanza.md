# Calle 41 and Avenida Cuba · Calidonia

Calle 41 runs from Avenida Balboa past Escuela Americana and
Bonanza Plaza to Avenida Cuba. Across that avenue are Torre Habana
and Edificio Tarraco. The [Godot sample](../../examples/godot/README.md)
starts each pair above a roof and ends beside a door. Use the
following links as URL fragments in the web viewer.

| Stops | Site | Web views | Levels | Estimated height above model base |
| --- | --- | --- | ---: | ---: |
| 69–70 | Bonanza Plaza | `/#C1-bonanza` · `/#street-bonanza` | 20 | 69 m |
| 71–72 | [Torre Habana](habana.md) | `/#C1-habana` · `/#street-habana` | 16 | 56.5 m |
| 73–74 | [Edificio Tarraco](tarraco.md) | `/#C1-tarraco` · `/#street-tarraco` | 12 | 44.4 m |
| 75–76 | [Escuela Americana](americana.md) | `/#C1-americana` · `/#street-americana` | 6 | 23.5 m |

## P.H. Bonanza Plaza

[Source register](bonanza.sources.json) · [Plan](bonanza.plan.json) · [Blender generator](bonanza.py)

The four-level base w1568393505 v2 occupies the entire 827.19 m²
outline w1315833798 v3. Part w1568393504 v1 defines 297.27 m²
of upper floors. The plan uses the mapped total of 20 levels.
The model narrows above the estimated 15.1 m podium. A zigzag
screen across the base opens at a recessed doorway facing Calle 41.
The 4.4 m recess, screen design, colours and roof details are estimates.

## What the audit covers

The [report](bonanza-audit.json) records the footprints, projected
coordinates, tags, levels and versions. In the pinned extract, the
checker found no other closed building way overlapping these four
interiors. It checks closed building-part ways, and excludes multipolygon
relations. It found no entrance tags or shared highway nodes on
the four outline rings.

Each entrance is a modelling choice. Tests sample the walk surface
at 19 points from just inside the façade to the landing. The first
probe sits 15–22 cm inside the building. Its allowed height above the
displayed ground is under 4.5 cm. These tolerances describe the model.
They do not establish physical access, slope compliance or a route to a door.

Nine streets or service ways meet 16 other highway ways at 23 junctions.
The scan includes side streets omitted from the simplified display axes.
It also checks the gate between Avenida Cuba and a service loop.
Use the [street notes](../../AVENIDAS.md#calle-41-and-avenida-cuba--checkpoint-38)
to find the new signal heads and lane markings.

## Help with one detail

Check the claims on [issue #18](https://github.com/Rolilink/open-pty/issues/18)
and name one feature in a comment. A useful first contribution would be a
verified, openly licensed ground view of a single doorway or the screens at
Bonanza Plaza. Record the camera position, facing direction and what the
view actually proves in the [source register](bonanza.sources.json).
Use the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md) and
`Refs #18` in your pull request. Leave the package open for other contributors.

## Reproduce the check

The [checker](../../scripts/check_bonanza.py) verifies the SHA-256
of the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Keep the dated file in the ignored cache. The audit used Python
3.12, osmium 4.2.0 and Shapely 2.1.2. The default check compares
the entire output with the committed report. Add `--json` to print
a fresh report.

```sh
.cache/venv/bin/python -B scripts/check_bonanza.py .cache/panama-261226.osm.pbf
```

## Rebuild the models

Follow the [contributor setup](../../CONTRIBUTING.md) from the repository
root. The generators use the retained plans and local project code.
No API token, photographer's original or PBF is needed for this step.

```sh
for scene in bonanza habana tarraco americana
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py bonanza habana tarraco americana
.venv-blender/bin/python -B scripts/native_lod.py --only bonanza habana tarraco americana
node --test scripts/bonanza.test.js scripts/cuba_street.test.js scripts/avenidas41.test.js scripts/east.test.js
```

The [tests](../../scripts/bonanza.test.js) check names, tags, polygon
vertices, contact with the terrain, estimated door approaches, floor
setbacks and roof surfaces. The [street tests](../../scripts/cuba_street.test.js)
check the equipment against the road and building meshes. The [Godot sample](../../examples/godot/README.md)
reuses the models and cameras from the web scene.

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer any publicly used derivative database
or qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-38) licence, credit and disclaimer.
The [sources](../../SOURCES.md#checkpoint-38) record the limits of
the imagery search. Two CC0 street views by Virpana provided general context for Avenida Cuba. No pixels were imported.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original code, tests, prose and modelling details in this pass.
External data and pre-existing work retain their own terms.
