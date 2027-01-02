# El Cangrejo · Frentes de Vía Argentina

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](argentinafrentes.blend) · [GLB](argentinafrentes.glb) · [Generator](argentinafrentes.py) · [Plan](argentinafrentes.plan.json) · [Sources](argentinafrentes.sources.json)

Compare 14 fronts along the avenue: the offset grey panels of Saba, the glazed grid beside it, the three storeys of Park View between open balconies, the orange block with its plum panel, the upturned roof, the white corner house with a stone base, and the ochre house with sails over its deck.

Storey counts match the map tags and the photos. Bay widths were fitted to the mapped frontage, with about 0.3 m of error. Recess depths, shop interiors, rear walls and roof tops are estimates. Trees hide the right half of the glazed block and parts of four ground floors. Signs are blank panels. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](argentinafrentes.sources.json) lists 14 OpenStreetMap features and 59 Mapillary photos with dates, creators, links, terms and what each one shows. Several panoramas fit the mapped corners better at their recorded GPS position than at the computed one. The photos informed original geometry. The export contains no source photos.

Local origin is -740 m east, -2090 m south in project coordinates. Its vertical offset is 18.033 m. The highest vertex is 30.11 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-argentinafrentes), [the south sidewalk](https://rolilink.github.io/open-pty/map/#street-centro-argentinafrentes), [the ochre house and turquoise awning](https://rolilink.github.io/open-pty/map/#street-centro-argentinafrentes-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/argentinafrentes.py
.venv-blender/bin/python -B scripts/check_blender.py argentinafrentes
.venv-blender/bin/python -B scripts/native_lod.py --only argentinafrentes
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
