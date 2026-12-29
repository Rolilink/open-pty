# P.H. Torre Mundial · Calidonia

Look down from `/#C1-mundial` to see the T-shaped office floors. The
four-level wing wraps around the back. Two steps down to Avenida
Balboa mark the transition to the entrance. In `/#street-mundial-detail`,
look for inclined glazing and the drive curving past the opening.

[Blender generator](mundial.py) · [Plan](mundial.plan.json) · [Source records](mundial.sources.json) · [Audit](mundial-audit.json)

## Tour the block

The [web cameras](../../AVENIDAS.md#torre-mundial--checkpoint-41)
and [Godot example](../../examples/godot/README.md) cover each building
from above and from two positions at street level. Each height includes
the embedded portion of the base and the estimated rooftop services.

| Godot stops | Building | Mapped levels | Estimated height |
| --- | --- | --- | ---: |
| 95–97 | P.H. Torre Mundial | 14, 4, 2 and 1 | 47.25 m |
| 98–100 | [Supreme Storage](supreme.md) | 15, 5 and 5 | 51.60 m |
| 101–103 | [Condominio Anayansi](anayansi.md) | 12 | 42.00 m |

## Read the map

The overall outline w386567270 v4 covers 1,047.076 m². The level count
for each part measures the entire section from its base. Adding the four
counts would overstate the tower height.

| Part | Levels | Area | Interpretation |
| --- | ---: | ---: | --- |
| w1568657985 | 14 | 348.7146 m² | T-shaped main volume |
| w1568657986 | 4 | 509.5533 m² | Western wing |
| w1586545397 | 2 | 94.6734 m² | Inner strip facing the drive |
| w1586545398 | 1 | 94.2068 m² | Outer strip facing the drive |

The boundary between the narrow strips extends past the outline on
the north side. Together they project 0.10734 m² outside it. A triangle
of 0.0353 m² is uncovered at the opposite end. The [audit](../../scripts/check_mundial.py)
measures both discrepancies against the pinned extract. It keeps full
precision for the calculations. The Blender plan stores the original
rings rounded to 0.1 mm. Only the mesh moves the two shared endpoints
to the perpendicular feet on edges 6 and 8. That makes one continuous
frontage within the original footprint.

The audit checks every closed part way that intersects one of the three
outlines and checks for building relations using those rings. No entrance
is tagged on the ten rings. No highway shares a node with the three
outlines. A nearby approach or a crossing without a common node can still
exist. The [drive](../../AVENIDAS.md#torre-mundial--checkpoint-41) comes
within 0.995 m of the building when measured to its centreline. The
entry position, pavement width, elevations and permissions are unverified.
The 24 connecting ways in the report supply junction context and tags.
Their full shapes are outside this check.

## What the images support

[edward’s approach sequence](../../MAPILLARY.md#checking-the-approach)
shows a pale diagonal frame, dark glass and a blue band beside a
drive. The model uses these features as a tentative interpretation
of the two lower strips. The camera headings disagree with the travel
bearing. A later curved canopy belongs to a different view and is
omitted. The colours, spacing of the fins, office grid, all entrances,
roof equipment and heights remain estimates.

## Help with one detail

1. Check [issue #18](https://github.com/Rolilink/open-pty/issues/18)
   for existing claims. Pick the Torre Mundial frontage or just one
   narrow end of Supreme Storage.
2. Follow the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
   to clear an independent open view from across the avenue. Look for
   the turn off Balboa and the alignment with Calle 41. Verify the image
   terms and creator before using the view.
3. Add the position, bearing, source version, licence, credit and
   observation to a research-only PR with `Refs #18`. Say what the view
   confirms and what remains uncertain. A written evidence correction
   needs neither an API token nor Blender.

## Reproduce the checks

The [contributor guide](../../CONTRIBUTING.md) covers Blender and Node
setup. The retained plans suffice for rebuilding. Each export has
seven editable Blender collections and four finish groups. The [tests](../../scripts/mundial.test.js)
check all three tiers, including the narrow roofs, the bases and the
last few centimetres of each threshold.

```sh
for scene in mundial supreme anayansi
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py mundial supreme anayansi
.venv-blender/bin/python -B scripts/native_lod.py --only mundial supreme anayansi
node --test scripts/mundial.test.js scripts/mundial_street.test.js
```

To repeat the map audit, place the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. We used Python 3.12, osmium 4.2.0 and Shapely
2.1.2. The script checks the file digest before reading the selected
records. It compares the JSON byte for byte. Use `--json` to inspect
the new report. In a shared worktree set `OPEN_PTY_PAUSE` to the main
checkout’s pause marker as described in the project instructions.

```sh
.cache/venv/bin/python -B scripts/check_mundial.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-41) notice and disclaimer.

[edward](https://www.mapillary.com/app/user/edward), 27 August 2025,
Mapillary via Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
[Individual titles, credits and digests](mundial.sources.json) and
[originals with permanent revisions](../../MAPILLARY.md#checking-the-approach)
cover all six observations. No image, texture, logo or text is included.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original code, modelling details, tests and writing in this pass.
Existing contributions and [external inputs](../../SOURCES.md#checkpoint-41)
retain their respective terms.
