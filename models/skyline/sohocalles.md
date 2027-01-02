# Obarrio · Calles de Soho

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](sohocalles.blend) · [GLB](sohocalles.glb) · [Generator](sohocalles.py) · [Plan](sohocalles.plan.json) · [Sources](sohocalles.sources.json)

Walk around the Soho mall. Look for the pink sidewalk slabs, the yellow and blue painted kerbs, the poles with coloured bases and their wires, the planters by the stairs, and the drains and covers in the asphalt.

No photo shows Calle 54 Este between about 408 and 512 m along its mapped line, so that stretch has only carriageway, kerb and sidewalk. The outer parts of the four streets are plain carriageway. Pole, lamp and tree heights, the 14 cm kerb and slab sizes are read from photos against known widths. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](sohocalles.sources.json) lists 4 OpenStreetMap features and 55 Mapillary photos with dates, creators, links, terms and what each one shows. Street axes are mapped. Beside the mall, the real lanes of Avenida Ricardo Arango lie 4 to 6 m north of the mapped line, and the roadway covers both. The photos informed original geometry. The export contains no source photos.

Local origin is 10 m east, -1460 m south in project coordinates. Its vertical offset is 8.800 m. The highest vertex is 31.41 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-sohocalles), [Avenida Nicanor de Obarrio](https://rolilink.github.io/open-pty/map/#street-centro-sohocalles), [Avenida Ricardo Arango](https://rolilink.github.io/open-pty/map/#street-centro-sohocalles-detail), [the corner of Calle 54 Este](https://rolilink.github.io/open-pty/map/#street-centro-sohocallesesquina), [Calle Moisés Levy](https://rolilink.github.io/open-pty/map/#street-centro-sohocallesmoises).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/sohocalles.py
.venv-blender/bin/python -B scripts/check_blender.py sohocalles
.venv-blender/bin/python -B scripts/native_lod.py --only sohocalles
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
