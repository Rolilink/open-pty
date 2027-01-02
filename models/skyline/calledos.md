# Bella Vista · Calle 52 y Ricardo Arias

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](calledos.blend) · [GLB](calledos.glb) · [Generator](calledos.py) · [Plan](calledos.plan.json) · [Sources](calledos.sources.json)

Start at the Hyatt corner for the raised yellow curb and the service lane. Follow Calle 52 past the rubble wall and the green forecourt to Calle Aquilino, then see Avenida 3 A Sur and its bend, and Calle Ricardo Arias.

Curbs and bays on Ricardo Arias are estimates from photos of 2015 with parked cars. Two hoardings at the bend of Avenida 3a Sur are left out because their position could not be measured. A plain box stands for one unmapped building. The Hyatt front leaves only 1 to 1.3 m of sidewalk in places, which needs a check on site. Where the scene crosses plain map streets, its floor rises by up to 11 cm to cover them, which is an estimate. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](calledos.sources.json) lists 6 OpenStreetMap features and 39 Mapillary photos with dates, creators, links, terms and what each one shows. Widths and positions come from panoramas with solved cameras, and are estimates. The photos informed original geometry. The export contains no source photos.

Local origin is -540 m east, -1290 m south in project coordinates. Its vertical offset is 10.833 m. The highest vertex is 21.08 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-calledos), [Calle 52 at the Hyatt](https://rolilink.github.io/open-pty/map/#street-centro-calledos), [the rubble wall and green forecourt](https://rolilink.github.io/open-pty/map/#street-centro-calledos-detail), [Avenida 3 A Sur](https://rolilink.github.io/open-pty/map/#street-centro-calledosavenida), [Calle Ricardo Arias](https://rolilink.github.io/open-pty/map/#street-centro-calledosricardo).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/calledos.py
.venv-blender/bin/python -B scripts/check_blender.py calledos
.venv-blender/bin/python -B scripts/native_lod.py --only calledos
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
