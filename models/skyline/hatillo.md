# Edificio Hatillo · Calidonia

Start at `/#street-hatillo` to see the sky beneath the room that
joins the two upper wings. The smaller opening in the podium roof
is a different feature. It is a courtyard, mapped in OpenStreetMap.
The [Godot sample](../../examples/godot/README.md) has the same six
stops as the web viewer.

| Stops | Building | Web views | Levels | Estimated height above model base |
| --- | --- | --- | ---: | ---: |
| 77–78 | P.H. Hatillo | `/#C1-hatillo` · `/#street-hatillo` | 12 | 45.8 m |
| 79–80 | [Gorgas faculty building](gorgas.md) | `/#C1-gorgas` · `/#street-gorgas` | 5 | 20.25 m |
| 81–82 | [Hotel Latino](latino.md) | `/#C1-latino` · `/#street-latino` | 6 | 23.4 m |

## P.H. Hatillo

[Source register](hatillo.sources.json) · [Plan](hatillo.plan.json) · [Blender generator](hatillo.py)

The municipal building is an OSM multipolygon. The [audit](hatillo-audit.json)
checks two relations over the same ground. Each has its own outer
way. The two ways traverse the perimeter in opposite directions.
Both use the same inner way for the 80.91 m² courtyard.

| Record | Role in the model |
| --- | --- |
| r17955847 v5 · w108314794 | The main outline has 5,932.96 m² after subtracting the courtyard. |
| r21692022 v1 · w1568890541 | The lower four levels occupy the same footprint as the main outline. |
| w1309108773 v1 | This ring is open to the sky. The top of the podium wraps around it. |
| w1309144094 v3 | The upper floors fit in a 1,047.91 m² outline. The 12 levels include the base. |
| n14403879932 v1 | The City Hall point is inside the upper footprint in plan. |
| n14431104301 v1 | The Teatro Municipal Gladys Vidal point lies in the lower wing outside the upper footprint. |

The two points locate uses of the building. Neither is an entrance
or a floor plan. The upper footprint is 8.89 m from the nearest edge
of the courtyard. No part of the tower spans the courtyard.

## Reading the photographs

Two photographs taken on 29 September 2020 by Nacionpty507pan show
the [glazed bridge](https://commons.wikimedia.org/wiki/Special:PermanentLink/916507687)
and the [entrance](https://commons.wikimedia.org/wiki/Special:PermanentLink/788144385).
They show daylight under the top floor, a curved canopy, pale
vertical fins and the broad centre panel above the lobby.
The model omits the crest, lettering and signs.

The tower opening is an interpretation of these views. Its model width
is 8.4 m. It extends from the podium at 17.6 m to the underside of
the top floor at 40 m above model zero. The photos establish the
opening but do not measure it. The orientation toward Avenida Cuba
and the exact position of the door are estimates. The street address
tag on the relation names Avenida Justo Arosemena.

## Check the two openings

At each level of detail the [tests](../../scripts/hatillo.test.js)
clip every projected triangle against the courtyard with an 8 mm
rounding allowance. Four rays from the centre check for the
courtyard walls. At the upper opening the tests check the underside
of the bridge, the terrace below, the walls on either side and nine
lines of sight through the tower. The dimensions are model checks,
and cannot establish a safe or accessible route.

The PBF check covers closed building and part ways, and building
relations sharing the six selected rings. It does not search arbitrary
unrelated multipolygons. No entrance tags were found on these rings
and no highway shared a node with the three main outer ways.
The [street notes](../../AVENIDAS.md#hatillo--checkpoint-39) explain
the distinction between the six roads checked and the two junctions
with new signal models.

## Help with one detail

Pick a feature on [issue #18](https://github.com/Rolilink/open-pty/issues/18)
after checking existing claims. A verified camera position showing
which face has the covered lobby would be especially useful. Another
option is an open view of the theatre wing. Cite the precise image
version, direction, date and licence using the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md).
A research-only PR needs no Blender installation. Use `Refs #18` to
leave the broader zone open.

## Reproduce the check

The [checker](../../scripts/check_hatillo.py) verifies the SHA-256
of the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Keep the dated file in the ignored cache. The audit used Python
3.12, osmium 4.2.0 and Shapely 2.1.2. The default check compares
the entire output with the committed report. Add `--json` to print
a fresh report.

```sh
.cache/venv/bin/python -B scripts/check_hatillo.py .cache/panama-261226.osm.pbf
```

## Rebuild the models

Follow the [contributor setup](../../CONTRIBUTING.md) from the repository
root. The generators use the retained plans and local project code.
No API token, photographer's original or PBF is needed for this step.

```sh
for scene in hatillo gorgas latino
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py hatillo gorgas latino
.venv-blender/bin/python -B scripts/native_lod.py --only hatillo gorgas latino
node --test scripts/hatillo.test.js scripts/hatillo_street.test.js scripts/hatillo_roads.test.js scripts/east.test.js
```

The [tests](../../scripts/hatillo.test.js) check names, tags, polygon
vertices, contact with the terrain, estimated door approaches, floor
setbacks and roof surfaces. The [street tests](../../scripts/hatillo_street.test.js)
check the equipment against the road and building meshes. The [Godot sample](../../examples/godot/README.md)
reuses the models and cameras from the web scene.

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer any publicly used derivative database
or qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-39) licence, credit and disclaimer.
The [sources](../../SOURCES.md#checkpoint-39) record the limits of
the imagery search. The two images of Hatillo by Nacionpty507pan carry
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Their [source records](hatillo.sources.json) include checksums, exact
page revisions, dates and observations. The model uses independent
geometry and materials. No photographs or derived textures are included.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original code, tests, prose and modelling details in this pass.
External data and pre-existing work retain their own terms.
