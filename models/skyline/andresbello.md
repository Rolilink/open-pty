# El Cangrejo · Parque Andrés Bello

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](andresbello.blend) · [GLB](andresbello.glb) · [Generator](andresbello.py) · [Plan](andresbello.plan.json) · [Sources](andresbello.sources.json)

Enter from Vía Argentina across the tan esplanade with its pale diamond panels. Low walls hold the raised lawns. Follow the curved drain to the blue canopies, the round fountain, the basketball court, the skate area and the playground under tall shade trees.

The outline, footways, courts, fountain, 26 trees, 23 benches, seven bins and play equipment points are mapped. Another 36 trees, all heights, colours, court markings, fences and equipment shapes are estimates. North of the courts no open photo was found, so that part follows the map only. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](andresbello.sources.json) lists 10 OpenStreetMap features and 11 Mapillary photos with dates, creators, links, terms and what each one shows. Seasonal decoration in the photos is left out. The photos informed original geometry. The export contains no source photos.

Local origin is -655 m east, -2195 m south in project coordinates. Its vertical offset is 20.200 m. The highest vertex is 21.75 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-andresbello), [the esplanade](https://rolilink.github.io/open-pty/map/#street-centro-andresbello), [the lawn and canopies](https://rolilink.github.io/open-pty/map/#street-centro-andresbello-detail), [the fountain](https://rolilink.github.io/open-pty/map/#street-centro-andresbellofuente), [the court](https://rolilink.github.io/open-pty/map/#street-centro-andresbellocancha).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/andresbello.py
.venv-blender/bin/python -B scripts/check_blender.py andresbello
.venv-blender/bin/python -B scripts/native_lod.py --only andresbello
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
