# Bella Vista · Frentes de Calle Uruguay

[Issue #655](https://github.com/Rolilink/open-pty/issues/655) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](uruguayfrentes.blend) · [GLB](uruguayfrentes.glb) · [Generator](uruguayfrentes.py) · [Plan](uruguayfrentes.plan.json) · [Sources](uruguayfrentes.sources.json)

Compare 16 plots around Calle Uruguay and Calles 47, 48 and 49 Este: the creeper wall, the white portal and stone planter, the stacked dark terraces, the curved balconies with plants and the glazed office with a parking deck beside it.

Three mapped houses are gone in 2024 photos. Their plots show a gravel lot, a paved plaza, and a second plaza with the surviving party wall. No plot has a storey tag, so every height is read by eye. The two-storey house w383669579 shows only part of an upper gallery between trees. The rest of it is an estimate. Murals are plain colour fields and signs are blank panels. The bar fence on its rubble base around the lawn of w383669578 was placed from one photo, good to about 2 m, and its gate is not visible. Report corrections in [#655](https://github.com/Rolilink/open-pty/issues/655).

## Evidence and placement

The [register](uruguayfrentes.sources.json) lists 17 OpenStreetMap features and 50 Mapillary photos with dates, creators, links, terms and what each one shows. Most photos are from 2024. Four night photos are from 2026. Each frame was matched to a plot by what it shows, because flat frames sit up to 25 m from their stated position. The photos informed original geometry. The export contains no source photos.

Local origin is -600 m east, -850 m south in project coordinates. Its vertical offset is 6.856 m. The highest vertex is 36.54 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-uruguayfrentes), [the timber corner](https://rolilink.github.io/open-pty/map/#street-centro-uruguayfrentes), [the creeper wall](https://rolilink.github.io/open-pty/map/#street-centro-uruguayfrentes-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/uruguayfrentes.py
.venv-blender/bin/python -B scripts/check_blender.py uruguayfrentes
.venv-blender/bin/python -B scripts/native_lod.py --only uruguayfrentes
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
