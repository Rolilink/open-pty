# Obarrio · Calle José de la Cruz Herrera

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cruzherrera.blend) · [GLB](cruzherrera.glb) · [Generator](cruzherrera.py) · [Plan](cruzherrera.plan.json) · [Sources](cruzherrera.sources.json)

Start south of Calle 50, on worn concrete lanes beside a grass strip and parking courts. Cross Calle 50 and walk past the garden with palms and white stones, the yellow islands and the blue wall with its planted bank. End at the iron fence and stone wall of the Santuario Nacional.

The painted centre of the street is up to 2.3 m west of the mapped line. The front of one tower near Calle 50 is about 30 m longer in the photos than in the map data. Avenida 3 A Sur crosses about 3 m north of its mapped line. The drive under the building on round columns is level here and climbs about 1 m in reality. The large trees at the corner of Calle Ricardo Arango are left out because their position could not be measured. Floor under parked cars is estimated. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](cruzherrera.sources.json) lists 2 OpenStreetMap features and 24 Mapillary photos with dates, creators, links, terms and what each one shows. Positions come from 24 panoramas with solved cameras, with an error of 1 to 2.5 m along the street and about 0.5 m across. Heights, crowns and crack shapes are estimates. The photos informed original geometry. The export contains no source photos.

Local origin is -130 m east, -1420 m south in project coordinates. Its vertical offset is 10.844 m. The highest vertex is 16.73 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cruzherrera), [the blue wall](https://rolilink.github.io/open-pty/map/#street-centro-cruzherrera), [the iron fence of the church](https://rolilink.github.io/open-pty/map/#street-centro-cruzherrera-detail), [the sidewalk south of Calle 50](https://rolilink.github.io/open-pty/map/#street-centro-cruzherreracalle50), [the grass strip and parking courts](https://rolilink.github.io/open-pty/map/#street-centro-cruzherreragrama), [the garden with palms and white stones](https://rolilink.github.io/open-pty/map/#street-centro-cruzherrerajardin), [the street towards the church](https://rolilink.github.io/open-pty/map/#street-centro-cruzherrerasantuario).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/cruzherrera.py
.venv-blender/bin/python -B scripts/check_blender.py cruzherrera
.venv-blender/bin/python -B scripts/native_lod.py --only cruzherrera
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
