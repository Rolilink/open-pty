# Obarrio · Avenida Samuel Lewis

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](samuellewis.blend) · [GLB](samuellewis.glb) · [Generator](samuellewis.py) · [Plan](samuellewis.plan.json) · [Sources](samuellewis.sources.json)

Start at the corner of Avenida 3 A Sur, under the large trees, and walk east with the traffic. Pass the forecourt with the yellow pole guard, then the iron gates and stone wall of the Santuario Nacional. Compare the worn concrete shoulders with the slab sidewalks, and see the brick paving and round kerbs beside Calle 54 Este and the flowering shrubs near the end.

Where cars stood, the floor is estimated. The court north of the avenue opposite P.H. Omega lies a little lower in reality and is flat here. Avenida 3 A Sur stands 5 to 7 m north-east of its mapped line and the corner follows the photos. Parking lines east of the brick paving fall inside a mapped building, so they are left out. There are fewer wires and cracks than in reality. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](samuellewis.sources.json) lists 1 OpenStreetMap features and 34 Mapillary photos with dates, creators, links, terms and what each one shows. Positions come from panoramas of 2024 with solved cameras, with an error of about 1.5 m along the street and up to 1 m across. Heights and crowns are estimates. The photos informed original geometry. The export contains no source photos.

Local origin is -260 m east, -1650 m south in project coordinates. Its vertical offset is 12.551 m. The highest vertex is 19.98 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-samuellewis), [the corner of Avenida 3 A Sur](https://rolilink.github.io/open-pty/map/#street-centro-samuellewis), [the forecourt and the yellow pole guard](https://rolilink.github.io/open-pty/map/#street-centro-samuellewis-detail), [the church gates](https://rolilink.github.io/open-pty/map/#street-centro-samuellewisiglesia), [the yellow planter](https://rolilink.github.io/open-pty/map/#street-centro-samuellewisjardinera), [brick paving by Calle 54 Este](https://rolilink.github.io/open-pty/map/#street-centro-samuellewisadoquines), [flowering shrubs and pinkish posts](https://rolilink.github.io/open-pty/map/#street-centro-samuellewisflores).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/samuellewis.py
.venv-blender/bin/python -B scripts/check_blender.py samuellewis
.venv-blender/bin/python -B scripts/native_lod.py --only samuellewis
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
