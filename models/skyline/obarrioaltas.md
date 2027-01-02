# Obarrio · Torres de oficinas y torre redonda

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](obarrioaltas.blend) · [GLB](obarrioaltas.glb) · [Generator](obarrioaltas.py) · [Plan](obarrioaltas.plan.json) · [Sources](obarrioaltas.sources.json)

Start across from the round tower for its glass lobby, entrance canopy and curved front beside the dark block of Edificio Central. Then see the white portico of Panama Business Tower, the recessed entrance and folded green glass of Fortune Plaza, both towers together, and the concrete frame of Mini Design House.

The map has no outline for the round tower. Its position has an error of about 2.5 m and its height of about 8 m, and its west side is simplified. The map gives 43 levels to Edificio Central, but photos show seven storeys there, and the 43 levels fit the round tower. Mini Design House was a bare frame in January 2024, and its podium is an estimate. The roofs of both office towers rely on storey counts. Hidden podium sides and backs are plain. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](obarrioaltas.sources.json) lists 4 OpenStreetMap features and 33 Mapillary photos with dates, creators, links, terms and what each one shows. The four mapped outlines set the position of the office buildings. Heights and the round tower come from street photos with solved cameras. The photos informed original geometry. The export contains no source photos.

Local origin is 0 m east, -1800 m south in project coordinates. Its vertical offset is 12.626 m. The highest vertex is 158.88 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-obarrioaltas), [the round tower and Edificio Central](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltas), [the corner of Edificio Central](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltas-detail), [the portico of Panama Business Tower](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltasbusiness), [the corner of Fortune Plaza](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltasfortune), [both office towers](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltastorres), [Mini Design House](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltasdesign), [the whole round tower](https://rolilink.github.io/open-pty/map/#street-centro-obarrioaltasredonda).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/obarrioaltas.py
.venv-blender/bin/python -B scripts/check_blender.py obarrioaltas
.venv-blender/bin/python -B scripts/native_lod.py --only obarrioaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
