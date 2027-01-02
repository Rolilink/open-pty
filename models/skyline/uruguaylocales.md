# Bella Vista · Más frentes de Calle Uruguay

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](uruguaylocales.blend) · [GLB](uruguaylocales.glb) · [Generator](uruguaylocales.py) · [Plan](uruguaylocales.plan.json) · [Sources](uruguaylocales.sources.json)

See nineteen more buildings around Calle Uruguay: the yellow apartments with tiled eaves, the yellow villa with arched grilles, the restaurant with striped awnings, the blue and yellow house with a corner pavilion, the black glass front with a red pylon, and the tower behind a woven screen.

Heights are good to about 10 percent, and unseen sides are estimates. The screened building w1221221263 is tagged with one storey, but photos show about nine, at 27 m. Trees hide w1580903632, so it is an estimate. The shed on w383665942 is gone in the photos, so an open lot stands there. Fences and pole signs away from the mapped outlines are left out. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](uruguaylocales.sources.json) lists 19 OpenStreetMap features and 48 Mapillary photos with dates, creators, links, terms and what each one shows. Computed photo positions were unreliable here, so original positions or cameras fitted to mapped corners were used. The photos informed original geometry. The export contains no source photos.

Local origin is -580 m east, -860 m south in project coordinates. Its vertical offset is 5.469 m. The highest vertex is 30.01 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-uruguaylocales), [the yellow apartments](https://rolilink.github.io/open-pty/map/#street-centro-uruguaylocales), [the yellow villa](https://rolilink.github.io/open-pty/map/#street-centro-uruguaylocales-detail), [the woven screen](https://rolilink.github.io/open-pty/map/#street-centro-uruguaylocalespantalla).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/uruguaylocales.py
.venv-blender/bin/python -B scripts/check_blender.py uruguaylocales
.venv-blender/bin/python -B scripts/native_lod.py --only uruguaylocales
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
