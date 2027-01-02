# Bella Vista · Calle 47 y Aquilino de la Guardia

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](aquilino.blend) · [GLB](aquilino.glb) · [Generator](aquilino.py) · [Plan](aquilino.plan.json) · [Sources](aquilino.sources.json)

Walk Calle 47 from Calle Uruguay and turn into Calle Aquilino de la Guardia toward Calle 50. Look for the slot drain, the block paving and bollards, the whitewashed tree by a hydrant, the checkered sidewalk with palms in hedges, the double yellow line and the round planters in front of the podium.

Four stretches have no usable photo and stay plain: Calle 47 between 28 and 60 m from Aquilino on the north side and its east spur, and Aquilino between 430 and 450 m and between 490 and 511 m from Calle 50. The first 15 m below Calle 52 and the other side street stubs are estimates. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](aquilino.sources.json) lists 3 OpenStreetMap features and 56 Mapillary photos with dates, creators, links, terms and what each one shows. Street axes are mapped. Original photo positions were used, except for four photos where the computed position fitted better. The photos informed original geometry. The export contains no source photos.

Local origin is -400 m east, -900 m south in project coordinates. Its vertical offset is 5.000 m. The highest vertex is 18.34 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-aquilino), [Calle 47](https://rolilink.github.io/open-pty/map/#street-centro-aquilino), [the checkered sidewalk](https://rolilink.github.io/open-pty/map/#street-centro-aquilino-detail), [the whitewashed tree](https://rolilink.github.io/open-pty/map/#street-centro-aquilinoarboles), [the round planters](https://rolilink.github.io/open-pty/map/#street-centro-aquilinomaceteros).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/aquilino.py
.venv-blender/bin/python -B scripts/check_blender.py aquilino
.venv-blender/bin/python -B scripts/native_lod.py --only aquilino
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
