# P.H. Bella Vista · Perejil

At `/#C1-bellavista`, look for the low glass wing facing the parking
aisle. The two roof heights here come from a split in the footprint.
About 220 m southwest, [Carmana](carmana.md) has a different arrangement.
Its tower stands inside a base that spans the entire footprint.

[Blender generator](bellavista.py) · [Plan](bellavista.plan.json) · [Source records](bellavista.sources.json) · [Audit](perejil-audit.json)

## Tour the block

The [web cameras](../../AVENIDAS.md#perejil--checkpoint-42) and
[Godot example](../../examples/godot/README.md) include an aerial
and two street views for each residence. Heights include the portion
below the ground surface and estimated rooftop equipment.

| Godot stops | Building | Mapped total | Estimated height |
| --- | --- | ---: | ---: |
| 104–106 | P.H. Bella Vista | 20 levels | 69.50 m |
| 107–109 | [Condominio Carmana](carmana.md) | 10 levels | 34.80 m |
| 110–112 | [P.H. Connie](connie.md) | 7 levels | 27.04 m |

## Read the map

| Way | Area | Levels | How the model uses the record |
| --- | ---: | ---: | --- |
| w382572620 v3 | 788.7017 m² | 20 | Overall outline |
| w1431075072 v1 | 487.6912 m² | Unknown | Assumes the building’s full count |
| w1431075073 v1 | 301.0105 m² | 1 | Southern wing |

The two parts cover the whole site. Their level counts illustrate a
common pitfall. The taller part has no level tag. The plan retains
that gap. The model assumes a common ground floor with 19 more floors
on the larger section. A survey or a clear, licensed image could
change that reading. All three designs use estimated elevations,
doors, roof details, finishes and balconies. No photograph was used.

The [audit](../../scripts/check_perejil.py) checks closed part ways
with positive overlap, plus building relations that use one of the
selected rings. The seven rings have no mapped entrance. No street
shares a node with the outlines. The parking aisle w1431071402 comes
within 2.967 m of Bella Vista, measured to its centreline. A connection
can exist without a shared node. The 21 adjoining ways have selected
tags and junction membership only. See [streets and gates](../../AVENIDAS.md#perejil--checkpoint-42)
for access limitations.

## Help with one detail

1. Check the claims in [issue #18](https://github.com/Rolilink/open-pty/issues/18)
   and pick the low wing or the taller roof.
2. Follow the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
   to verify a view showing the roof transition and a known street.
   The [Mapillary leads](../../MAPILLARY.md#perejil-and-avenida-central)
   still need a confirmed subject, creator and licence.
3. Add the source, author, licence, date, position, direction of view
   and observed feature in a research PR with `Refs #18`. Explain any
   hidden floors. A source-only contribution needs no Blender setup.
   Please keep reference images and contact information out of Git.

## Reproduce the checks

The [contributor guide](../../CONTRIBUTING.md) covers Blender and Node
setup. The retained plans suffice for rebuilding. Each export has
seven editable Blender collections and four finish groups. The [tests](../../scripts/perejil.test.js)
check all three tiers, including the shared edge, the bases and the
last few centimetres of each threshold.

```sh
for scene in bellavista carmana connie
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py bellavista carmana connie
.venv-blender/bin/python -B scripts/native_lod.py --only bellavista carmana connie
node --test scripts/perejil.test.js scripts/perejil_gates.test.js scripts/perejil_roads.test.js
```

To repeat the map audit, place the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. We used Python 3.12, osmium 4.2.0 and Shapely
2.1.2. The script checks the file digest before reading the selected
records. It compares the JSON byte for byte. Use `--json` to inspect
the new report. In a shared worktree set `OPEN_PTY_PAUSE` to the main
checkout’s pause marker as described in the project instructions.

```sh
.cache/venv/bin/python -B scripts/check_perejil.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-42) notice and disclaimer.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original modelling details, code, tests and writing in this pass.
Existing contributions and [external inputs](../../SOURCES.md#checkpoint-42)
retain their respective terms.
