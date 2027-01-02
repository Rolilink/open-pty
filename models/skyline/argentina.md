# El Cangrejo · Vía Argentina

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](argentina.blend) · [GLB](argentina.glb) · [Generator](argentina.py) · [Plan](argentina.plan.json) · [Sources](argentina.sources.json)

Walk the median between Plaza Einstein and Vía España. The concrete lanes run in lengthwise strips of muted brick, ochre, green and grey, 1.13 m wide with a joint every 2.6 m. Rounded stone bollards stand every 1.3 m along the grass, some with a red band. The section holds 127 trees, 477 bollards, flush crossings, cabinets, tree pits, heliconia and sansevieria.

Centre lines and some crossings are mapped. Lane and sidewalk widths, strip colours, tree positions, species and furniture are estimates from 2024 photos. East of x = -604 m the strips are plain concrete, as photographed. No open photo covers Plaza Einstein, so the scene ends before its monument. Vehicles seen in the photos are left out. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](argentina.sources.json) lists 3 OpenStreetMap features and 25 Mapillary photos with dates, creators, links, terms and what each one shows. Flat dashcam frames sit about 15 m behind their true position here, so panoramas fixed the median opening and the strip direction. The photos informed original geometry. The export contains no source photos.

Local origin is -610 m east, -2085 m south in project coordinates. Its vertical offset is 16.522 m. The highest vertex is 23.17 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-argentina), [the concrete strips](https://rolilink.github.io/open-pty/map/#street-centro-argentina), [the star plaza](https://rolilink.github.io/open-pty/map/#street-centro-argentina-detail), [a flush crossing](https://rolilink.github.io/open-pty/map/#street-centro-argentinacruce), [the heliconia bed](https://rolilink.github.io/open-pty/map/#street-centro-argentinaparque), [the east entrance](https://rolilink.github.io/open-pty/map/#street-centro-argentinaentrada).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/argentina.py
.venv-blender/bin/python -B scripts/check_blender.py argentina
.venv-blender/bin/python -B scripts/native_lod.py --only argentina
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
