# Obarrio · Santuario Nacional

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](santuarionacional.blend) · [GLB](santuarionacional.glb) · [Generator](santuarionacional.py) · [Plan](santuarionacional.plan.json) · [Sources](santuarionacional.sources.json)

Start at the gates on Avenida Samuel Lewis and look up the carved front: the rope and lattice bands of the portal, the scaled and twisted columns, the shell balcony with its two figures, the urns and the cross. Then see the red roof and stained windows of the nave, the bowed gable and round apse, and the arches and balconies of the convent wing.

The map draws the round end about 37 m wide, and photos show 19.5 m. The six-storey block stands 10.4 m west of the mapped outline, and its depth of 41 m rests on one photo. The model follows the photos in both cases. No photo shows the backs of the wing and the block, the west side of the nave or the last bay of the apse, so those faces are plain. The floor at the gates is about 0.8 m lower here than in life, which makes the entrance slope steeper. An angel statue in the west planter is left out. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](santuarionacional.sources.json) lists 2 OpenStreetMap features and 17 Mapillary photos with dates, creators, links, terms and what each one shows. Carving and entrance come from Wikimedia Commons photos of 2012 to 2016, and the newer roof terrace and block from street photos of January 2024. Heights have an error of about 0.5 m. The photos informed original geometry. The export contains no source photos.

Local origin is -285 m east, -1580 m south in project coordinates. Its vertical offset is 14.250 m. The highest vertex is 26.37 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-santuarionacional), [the front](https://rolilink.github.io/open-pty/map/#street-centro-santuarionacional), [the portal and the balcony](https://rolilink.github.io/open-pty/map/#street-centro-santuarionacional-detail), [the nave and porch from the east](https://rolilink.github.io/open-pty/map/#street-centro-santuarionacionaleste), [the front from the west](https://rolilink.github.io/open-pty/map/#street-centro-santuarionacionaloeste), [the nave and apse](https://rolilink.github.io/open-pty/map/#street-centro-santuarionacionalnave), [the convent wing](https://rolilink.github.io/open-pty/map/#street-centro-santuarionacionalconvento).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/santuarionacional.py
.venv-blender/bin/python -B scripts/check_blender.py santuarionacional
.venv-blender/bin/python -B scripts/native_lod.py --only santuarionacional
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
