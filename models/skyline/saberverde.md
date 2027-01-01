# Ciudad del Saber · Carlos Lara y Alberto Oriol Tejada

[Issue #1600](https://github.com/Rolilink/open-pty/issues/1600) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](saberverde.blend) · [GLB](saberverde.glb) · [Generator](saberverde.py) · [Sources](saberverde.sources.json)

Look across the open lawns and down the approach. The sample includes 82 shade trees, 16 palms, 13 lights, six benches, three tables and eight painted crossings. Sixteen low planting beds extend the lawn edge near Carlos Lara. The highest uphill crowns persist as you move away from the area.

Only nine trees have mapped positions in this scene. The other locations, curb openings, lamps, crossing paint and species are estimates. Confirm each driveway and entrance separately in [#1600](https://github.com/Rolilink/open-pty/issues/1600).

## Evidence and placement

The [register](saberverde.sources.json) names the OpenStreetMap features and credits 10 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -6860 m east, -3340 m south in project coordinates. Its vertical offset is 18.57085 m. The highest vertex is 39.16 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-saberverde), [the approach](https://rolilink.github.io/open-pty/map/#street-centro-saberverde) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-saberverde-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/saberverde_plan.py --write
.venv-blender/bin/python -B models/skyline/saberverde.py
.venv-blender/bin/python -B scripts/check_blender.py saberverde
.venv-blender/bin/python -B scripts/native_lod.py --only saberverde
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
