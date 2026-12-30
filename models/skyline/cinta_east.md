# Cinta Costera · Bella Vista to Plaza de la Democracia

Continue east from [the Calidonia park](cinta.md). The promenade shares the
original way coordinates through the clip. Together the models cover the
2,717 m cycling axis w499546982 and the 2,814 m walking axis w147097595.
The pedestrian way has an extra 92 m at the eastern end. The widths,
colored strip, lighting and water level are visual estimates. The marina
and the [fishing wharf](puertofiscal.md) load separately.

| Section | Landmarks | Photo register |
| --- | --- | --- |
| [Bella Vista](cintacanchas.md) | Basketball, tennis, pool and the crossing beside the courts | [Sources](cintacanchas.sources.json) |
| [Miramar](cintamiramar.md) | The marina entrance, palm rows and breakwater | [Sources](cintamiramar.sources.json) |
| [Marbella](cintamarbella.md) | A looped bridge, the cycle strip and parking | [Sources](cintamarbella.sources.json) |
| [Plaza de la Democracia](cintaplaza.md) | Three crossings, water features and the amphitheater | [Sources](cintaplaza.sources.json) |

## Evidence and limits

The [plan](cinta_east.plan.json) contains the pinned OSM versions and tags,
projected coordinates in metres east and south, and explicit assignments to
sections. Two elongated lawns have a display cut at x = −314 m. Their OSM
outlines are retained. At the shared seam with Calidonia, the park uses the
unrounded axes in the [original plan](cinta.plan.json). The road renderer
omits the generic through paths and leaves 51 way IDs to these four scenes.
Tagged lane counts control the new road paint.

The 20 added bench nodes are mapped. The small setbacks leave room for the
walk. The planting includes one recorded tree and estimated infill inside
mapped lawns. The 38 promenade lights, curved bridge lamps, flower beds,
parked vehicles, road finish, bridge profiles and rock shapes are estimates.
Mapillary street views establish roadside context only. The name and form
of the small monument remain unverified. A plain marker occupies the node.
See [terms and credits](../../SOURCES.md#eastern-cinta-costera-park).

## Rebuild and verify

Use the same pinned Panama PBF, Python environment and Blender 5.3.1 setup
as [the marina](clubdeyates.md#rebuild-both-harbors). Regenerate the candidate
plan in the cache before using `--write` to adopt a reviewed change.

```sh
"$GEO" -B scripts/cinta_inventory.py --pbf "$PBF"
"$GEO" -B scripts/cinta_east.py
cmp .cache/cinta-east-plan.json models/skyline/cinta_east.plan.json
set -- cintacanchas cintamiramar cintamarbella cintaplaza
for scene in "$@"
do
    "$BPY" -B "models/skyline/$scene.py"
done
"$BPY" -B scripts/native_lod.py --only "$@"
"$BPY" -B scripts/check_blender.py "$@"
node --test scripts/cinta.test.js scripts/cinta_east.test.js scripts/east.test.js
```

Distances in the registry are metres. Each local file uses east, north and
up relative to the plan origin, with the lowest vertex placed at −1.58 m.
The visual tide is at −1.4 m. Source terrain is the modified Copernicus
grade. The material and placement checks refer to the exported GLBs.
Every geometry or photo change needs its own [contribution entry](../../credits).
