# La Exposición · Parque Belisario Porras

Start at the [park](porras.md) and look across Calle de la Concordia.
The [Gobernación](gobernacion.md) has green window hoods. A clock marks
the [former Palacio de Arte](artes.md). A small [circular building](glorieta.md)
stands between them. On the far side of the plaza the central arcade of
[Palacio de España](espana.md) faces Calle 34 Este.

| Godot | Aerial view | Street view | Look for |
| --- | --- | --- | --- |
| 45–46 | `/#C1-espana` | `/#street-espana` | Three portals under the blue awnings |
| 47–48 | `/#C1-gobernacion` | `/#street-gobernacion` | Green awnings and a raised gallery |
| 49–50 | `/#C1-artes` | `/#street-artes` | The clock gable and split stair |
| 51–52 | `/#C1-porras` | `/#street-porras` | The two stone piers across the plaza |
| 53–54 | `/#C1-glorieta` | `/#street-glorieta` | A sienna tiled cone between the palaces |

The [Godot sample](../../examples/godot/README.md) includes four context
tiles. The web viewer and Godot draw the same five sites at three
levels of detail. Select a model in the browser to see its sources.
All five heights are estimates. The street cameras are viewpoints,
with no implication that a visitor may enter a site.

## What the map establishes

The [audit](exposicion-audit.json) checks the 26 December 2026 Panama
snapshot. It measures planar geometry in local metres and tests
connections by shared node IDs. The counts apply to a single park
and its immediate surroundings.

* The park spans tiles `-1_-1` and `-1_0`. Way w304803492 covers
  6,567.72 m². The paved relation r18213897 covers 3,123.10 m² after
  subtracting four holes. Four lawns fit the holes and another four
  follow the perimeter. No lawn has a positive area overlap with paving.
* Six internal footways have a combined projected length of about 501 m.
  All six use the park mesh. The seven crossing approaches and both
  sidewalks remain in the street layer.
* On Calle de la Concordia, n12242458359 has a marking tag. The eight
  bars illustrate that tag. Both crossings at Calle 34 Este are tagged
  unmarked. The first reaches w1569787854 via n14300169530 and the
  second via n14300169531. The main door of Palacio de España connects
  to that sidewalk by w1569787857 at n14300169538.
* Four ways, w1323022997 through w1323023000, end at crossing nodes
  on Avenida Cuba or Avenida Perú. Their markings and onward walking
  links remain unknown. Lane counts follow w619834153 and w702927500.
  All widths, striping dimensions and displayed grades are estimates.

## Pick up part of the block

Look at [C1](https://github.com/Rolilink/open-pty/issues/18) for claims.
Comment there with the object or segment and put `Refs #18` in the PR.
Start with the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md).
A well-sourced correction to a single entrance or floor count is useful.

Within 32 projected metres of the park the checker found 12 closed
building ways. The count excludes three building parts and does not
search for multipolygon buildings. Four footprints have dedicated
models in this pass. The eight other ways are listed below. Numbers
in the levels column are OSM tags. Names reflect this dated snapshot.

| Way | Name in the extract | Levels | Next useful check |
| --- | --- | ---: | --- |
| [w611272755](https://www.openstreetmap.org/way/611272755) | Pabellón de Cuba | 2 | Main entrance n14374545394 has no footway sharing that node. Verify the approach. |
| [w698721737](https://www.openstreetmap.org/way/698721737) | Casa Porras | Unknown | Find open evidence for its level count. |
| [w157402116](https://www.openstreetmap.org/way/157402116) | Antiguo Edificio del Tribunal Electoral | 4 | Verify the façade facing the park. |
| [w384909794](https://www.openstreetmap.org/way/384909794) | Edificio María | 4 | Check the entrance and corner. |
| [w387001969](https://www.openstreetmap.org/way/387001969) | Banco General | 5 | Check roof form and street frontage. |
| [w387001970](https://www.openstreetmap.org/way/387001970) | Cámara de Comercio, Industrias, y Agricultura de Panamá | 3 | Check setbacks and entrances. |
| [w255532411](https://www.openstreetmap.org/way/255532411) | Unnamed | 2 | Identify the frontage before adding detail. |
| [w384909793](https://www.openstreetmap.org/way/384909793) | Unnamed | 2 | Check the outline and street side. |

A gap in mapped topology does not establish that a physical barrier
exists. No field inspection, legal access or step-free route is claimed.

## Reproduce the check

The [script](../../scripts/check_exposicion.py) reads the unchanged
[Geofabrik extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
from the path given on the command line. Keep it in the ignored
cache. With no path the script looks for `.cache/panama-latest.osm.pbf`.
It accepts only the pinned digest regardless of the filename.
The script checks SHA-256 before parsing and compares the full
result with the committed report. Add `--json` to inspect a fresh
report. The audit used Python 3.12, osmium 4.2.0 and Shapely 2.1.2.

```sh
.cache/venv/bin/python -B scripts/check_exposicion.py .cache/panama-261226.osm.pbf
```

## Rebuild the models

Follow the [contributor setup](../../CONTRIBUTING.md) from the repository
root. The generators use the retained plans and local project code.
No API token, photographer's original or PBF is needed for this step.

```sh
for scene in espana gobernacion artes porras glorieta
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py espana gobernacion artes porras glorieta
.venv-blender/bin/python -B scripts/native_lod.py --only espana gobernacion artes porras glorieta
node --test scripts/exposicion.test.js scripts/east.test.js
```

The [physical checks](../../scripts/exposicion.test.js) trace all six
paths, check the seven connections, locate the paint on the correct
street, sample the España threshold and keep the five meshes inside
their rings at every detail level.

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Keep attribution and offer any publicly used derivative database
or qualifying changes under ODbL. The [source register](../../SOURCES.md#checkpoint-35)
lists six individually verified Commons references and links to their
licences. Only observations of architecture and landscaping informed
the original designs. No image, artwork or likeness is reproduced.
Each plan retains the [terrain](../../TERRAIN.md#checkpoint-35) licence,
credit and disclaimer. The relief is a processed surface model.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for the original modelling details, code, tests and prose in this pass.
Existing work and external data retain their own terms.
