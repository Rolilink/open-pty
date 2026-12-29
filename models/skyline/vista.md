# Calles 39 and 40 · Calidonia

Open the web scene at `/#C1-vista`. Look toward the bay to find
the taller waterfront towers. Turn inland to see how the streets
step up the slope toward Calle República de Bolivia. The first
number in each pair is the [Godot](../../examples/godot/README.md)
aerial stop. The second is the street stop.

| Stops | Building | Web views | Levels | Estimated height from model base |
| --- | --- | --- | ---: | ---: |
| 61–62 | Vista Balboa | `/#C1-vista` · `/#street-vista` | 32 | 106.5 m |
| 63–64 | [South Beach](southbeach.md) | `/#C1-southbeach` · `/#street-southbeach` | 30 | 100.4 m |
| 65–66 | [Balboa Bay](balboabay.md) | `/#C1-balboabay` · `/#street-balboabay` | 30 | 100 m |
| 67–68 | [Alexa](alexa.md) | `/#C1-alexa` · `/#street-alexa` | 16 | 55.5 m |

## P.H. Vista Balboa

[Source register](vista.sources.json) · [Plan](vista.plan.json) · [Blender generator](vista.py)

Way w386993453 v2 has 32 levels and a 750.02 m² footprint. The
address tag says Calle 40. The road is named Calle 40 Este. Part
w1585276870 v1 defines 422.48 m² of upper floors. The adjoining
w1585276871 v1 reaches level six. The model follows the full outline
up to 20.45 m and keeps the narrow recesses above it.

The [audit](vista-audit.json) found a 0.1977 m² triangle inside
the outline and outside the two parts near Calle 40 Este. The
model includes it in the base. The original coordinates and the
three vertices of the remainder are available for review. A ray
at its centroid reaches the top of the base at all three levels
of detail. No change to OSM is implied.

The perforated screen, lobby details and 4.35 m recess are
illustrative. Vista Balboa and South Beach sit on the transition
from the existing Yacht Club platform to the [terrain grid](../../TERRAIN.md#checkpoint-37).

## Other buildings and streets

The checker reads closed building-part ways across the extract and
looks for positive area overlap with four specific outlines. The
test excludes multipolygon relations. South Beach has adjoining
parts that fill its footprint. At Balboa Bay the lower part occupies
the whole site. Alexa has a single mapped outline. No tagged
entrance or shared footway node occurs on these four rings.

At n317441115, the two Calle 39 Este ways meet two stretches of
Avenida 5a Sur. The signal location comes from the shared OSM node.
There are three incoming directions. The three posts and heads in
the [street model](../../src/calidonia.js) illustrate them. The lenses
remain unlit. At Calle 40 Este, node n317441011 connects both stretches
of Avenida 5a Sur, including w561329248 to the north.

The two gates on the parking aisles use n13293697218 and n13293697219.
The arms stand open beside the model road. Hardware dimensions, offsets
and opening state are estimates. Across eight junctions and two gates,
the checker compares the ten selected ways with **every** highway way
that uses one of those node IDs. This establishes topology in the
dated extract. Physical access and crossing rights are unknown.

## Help with this block

Check [issue #18](https://github.com/Rolilink/open-pty/issues/18)
for existing claims and comment with a single way or node. Use
`Refs #18` in the pull request. The [mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
explains how to record sources. Useful starting points include
an openly licensed reference for one doorway, the street-facing
panels at Vista Balboa, or an observation of the signal heads.

In each detail tier, the first entrance sample sits 18–22 cm
inside the wall. Tests limit its rise above the displayed ground
to 4.5 cm and check the remaining samples against the landing.
These are model tolerances. They establish no accessibility rating.

## Reproduce the check

The [checker](../../scripts/check_vista.py) verifies the SHA-256
of the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Keep the dated file in the ignored cache. The audit used Python
3.12, osmium 4.2.0 and Shapely 2.1.2. The default check compares
the entire output with the committed report. Add `--json` to print
a fresh report.

```sh
.cache/venv/bin/python -B scripts/check_vista.py .cache/panama-261226.osm.pbf
```

## Rebuild the models

Follow the [contributor setup](../../CONTRIBUTING.md) from the repository
root. The generators use the retained plans and local project code.
No API token, photographer's original or PBF is needed for this step.

```sh
for scene in vista southbeach balboabay alexa
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py vista southbeach balboabay alexa
.venv-blender/bin/python -B scripts/native_lod.py --only vista southbeach balboabay alexa
node --test scripts/vista.test.js scripts/calidonia_street.test.js scripts/east.test.js
```

The [tests](../../scripts/vista.test.js) check names, tags, polygon
vertices, contact with the terrain, estimated door approaches, floor
setbacks and roof surfaces. The [street tests](../../scripts/calidonia_street.test.js)
check the equipment against the road and building meshes. The [Godot sample](../../examples/godot/README.md)
reuses the models and cameras from the web scene.

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer any publicly used derivative database
or qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-37) licence, credit and disclaimer.
The [sources](../../SOURCES.md#checkpoint-37) record the limits of
the imagery search. No external image or texture was used.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original code, tests, prose and modelling details in this pass.
External data and pre-existing work retain their own terms.
