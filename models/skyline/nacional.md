# Hospital Nacional · Calidonia

At `/#C1-nacional`, follow the roof edge beside the taller medical
centre. A strip just over two metres wide runs between the buildings.
It belongs to the centre. Switch to `/#street-nacional-detail` to see
the canopy and the stepped supports above the entrance.

[Blender generator](nacional.py) · [Plan](nacional.plan.json) · [Source records](nacional.sources.json) · [Audit](hospital-audit.json)

## Tour the block

The [web viewer](../../AVENIDAS.md#hospital-nacional--checkpoint-43) and
[Godot sample](../../examples/godot/README.md) start each group above
the roof and continue with two street views. Heights include the
embedded base and estimated roof equipment.

| Godot stops | Building | Mapped total | Estimated height |
| --- | --- | ---: | ---: |
| 113–115 | [Clínica Bella Vista](clinicabv.md) | 5 levels | 19.35 m |
| 116–118 | [Centro Médico Integral de Alta Especialidad](integral.md) | 11 levels | 40.75 m |
| 119–121 | Hospital Nacional | 4 levels | 18.60 m |

## One building in three records

The [relation](https://www.openstreetmap.org/relation/18042490/history/2)
holds the name and total of four levels. Its only member, w385872848 v7,
supplies the outside edge. A separate building part w1569293684 v1
starts two nodes later on the same ring and has the same four levels.
This yields one 3,859.73 m² footprint. Adding the counts or areas would
double both. The long shared edge runs between n11905639902 and
n11905639905. It measures 53.0874 m in the local grid.

The [audit](../../scripts/check_hospital.py) checks closed part ways
with positive overlap and building relations that use the selected
members. It checks all six rings for entrances and the three outlines
for highway connections at common nodes. None were recorded. A door
or connection could exist without a shared node. The nearby driveway
and parking aisles lie across streets. See [the two stops](../../AVENIDAS.md#bus-stops)
for the difference between a source point and a display marker.

## The photo

[Virpana’s CC0 photograph](https://commons.wikimedia.org/wiki/Special:PermanentLink/1200575837)
shows three rows of paired windows above the entrance level. Look
for the pale window surrounds, coral inserts in the pilasters, white
bands, angled brackets and light ribbed canopy. The model uses original
geometry for those features. It omits logos, lettering, people, vehicles,
cables and the fence. The [source record](nacional.sources.json) pins
the revision and original file digest. No image or texture is embedded.

The picture has no confirmed camera position. Cars travel toward
the right on a multi-lane street. This is consistent with a view
from Avenida Cuba, the side we chose for the canopy. The address
names Avenida 2 Sur and Avenida Justo Arosemena. The medical centre
lies between this footprint and the latter avenue. An address can
refer to a complex. The photo alone cannot settle the street, the
precise entrance bay or the other elevations. Those are estimates.
The other two buildings have no verified photo matches.

## Help with one detail

1. Check claims in [issue #18](https://github.com/Rolilink/open-pty/issues/18).
   Pick the hospital canopy. No modelling software is needed.
2. Use the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md) to
   clear a second view showing the canopy and a street junction. The
   [Mapillary examples](../../MAPILLARY.md#hospital-nacional-and-neighbouring-clinics)
   are unverified leads.
3. Record the source, creator, exact licence, capture date, position,
   direction and visible corner. State whether that changes the
   entrance side. Submit a research PR with `Refs #18`. Keep image
   files, tokens and personal details out of the repository.

## Reproduce the checks

The [contributor guide](../../CONTRIBUTING.md) covers Blender and Node
setup. The retained plans suffice for rebuilding. Each export has
seven editable Blender collections and four finish groups. The [tests](../../scripts/hospital.test.js)
check all three tiers, including the shared edge, the bases and the
last few centimetres of each threshold.

```sh
for scene in clinicabv integral nacional
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py clinicabv integral nacional
.venv-blender/bin/python -B scripts/native_lod.py --only clinicabv integral nacional
node --test scripts/hospital.test.js scripts/hospital_stops.test.js scripts/hospital_roads.test.js
```

To repeat the map audit, place the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. We used Python 3.12, osmium 4.2.0 and Shapely
2.1.2. The script checks the file digest before reading the selected
records. It compares the JSON byte for byte. Use `--json` to inspect
the new report. In a shared worktree set `OPEN_PTY_PAUSE` to the main
checkout’s pause marker as described in the project instructions.

```sh
.cache/venv/bin/python -B scripts/check_hospital.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-43) notice and disclaimer.

[Virpana](https://commons.wikimedia.org/wiki/User:Virpana), 25 October 2025,
[Hospital Nacional (Ciudad de Panamá).jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1200575837),
Wikimedia Commons, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original modelling details, code, tests and writing in this pass.
Existing contributions and [external inputs](../../SOURCES.md#checkpoint-43)
retain their respective terms.
