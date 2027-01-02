# Bella Vista y Obarrio · Calle 50

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](callecincuenta.blend) · [GLB](callecincuenta.glb) · [Generator](callecincuenta.py) · [Plan](callecincuenta.plan.json) · [Sources](callecincuenta.sources.json)

Walk Calle 50 from the west end to the junction past the hotel. Look for the yellow lane dividers, the planted median with its totem, the worn crossing, the palms and hedges, the shade trees along the wall with a railing, and the utility poles with their cables.

Lane edges, sidewalk widths and planting positions between photographed points are estimates. Side streets stop at the edge of the scene. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](callecincuenta.sources.json) lists 3 OpenStreetMap features and 43 Mapillary photos with dates, creators, links, terms and what each one shows. The carriageway is mapped. Paving, kerbs, markings, planting and furniture are read from street photos. Recorded camera positions are off by several metres in places, so views were fitted to mapped corners. The photos informed original geometry. The export contains no source photos.

Local origin is -300 m east, -1180 m south in project coordinates. Its vertical offset is 6.984 m. The highest vertex is 18.55 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-callecincuenta), [the yellow dividers](https://rolilink.github.io/open-pty/map/#street-centro-callecincuenta), [the worn crossing](https://rolilink.github.io/open-pty/map/#street-centro-callecincuenta-detail), [the shade trees](https://rolilink.github.io/open-pty/map/#street-centro-callecincuentaarboles), [the palms](https://rolilink.github.io/open-pty/map/#street-centro-callecincuentapalmas).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/callecincuenta.py
.venv-blender/bin/python -B scripts/check_blender.py callecincuenta
.venv-blender/bin/python -B scripts/native_lod.py --only callecincuenta
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
