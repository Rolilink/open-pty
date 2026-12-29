# Avenida Balboa between Calle 30 Este and Calle 31 Este

The open terrace in front of H2O gives the quickest check on this block.
It should stay visible from the bay when the web map switches detail
levels. Follow the pavement around the corner to see the lower building
on Calle 31. These sites belong to [Calidonia, C1](https://github.com/Rolilink/open-pty/issues/18).

| Site | From above | Street | Godot stops | Triangles at far / middle / near |
| --- | --- | --- | --- | ---: |
| [P.H. H2O on The Ocean](h2o.md) | `/#C1-h2o` | `/#street-h2o` | 25–26 | 3,464 / 10,148 / 31,208 |
| [Edificio Daniela](daniela.md) | `/#C1-daniela` | `/#street-daniela` | 27–28 | 1,369 / 4,657 / 8,701 |
| [Paseo Treinta](paseotreinta.md) | `/#C1-paseotreinta` | `/#street-paseotreinta` | 29–30 | 3,484 / 3,944 / 13,620 |

## Placement

Use the [registered origins](../native.json) for block `-1_0`. The table
rounds metres to three decimals. All three
GLBs use metres and Y up. Apply each translation once at unit scale with
no rotation. The Godot overview already positions each site. Exchange
the corresponding node when switching to the detailed GLB.

| Scene | X east | Y up | Z south | Replaced outline |
| --- | ---: | ---: | ---: | --- |
| h2o | −1582.806 | 4.800 | 445.148 | r17960636 |
| daniela | −1602.320 | 5.720 | 411.126 | w1093272146 |
| paseotreinta | −1580 | 4.620 | 430 | None |

The [building plan](treinta.plan.json) stores the relation, parts and
individual parcel. The [pavement plan](paseotreinta.plan.json) records
the road segments, limits, door positions and surface assumptions.
Both use the [city grid](../../README.md#rebuild-the-geography).
The 53 editable objects in these scenes include the underground portions
of the buildings. Each building has a different base elevation. Align
the sills with the [estimated grade](../../TERRAIN.md#checkpoint-32).

## Rebuild

Run from the project root with Node dependencies and the Blender 5.3.1
Python environment installed. The building scripts share [treinta.py](treinta.py)
and the Balboa writer. The street script also reads the existing terrain
and generates the local road triangles through Node. In a linked worktree,
set `OPEN_PTY_PAUSE` to the shared pause marker. Each generator also
checks `.cache/PAUSE` in this checkout.

```sh
for site in h2o daniela paseotreinta
do
  .venv-blender/bin/python -B "models/skyline/$site.py"
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py h2o daniela paseotreinta
.venv-blender/bin/python -B scripts/native_lod.py --only h2o daniela paseotreinta
node --test scripts/treinta.test.js scripts/east.test.js
```

At all three detail levels the [block tests](../../scripts/treinta.test.js)
check the rear courtyard, tower setback, continuous base, road clearance,
walk around the corner and both door thresholds. The [source notes](../../SOURCES.md#checkpoint-32)
separate mapped features, photographic observations and estimates.

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), Geofabrik Panama,
26 December 2026.
