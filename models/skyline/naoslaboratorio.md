# Naos · Pabellones del Smithsonian

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naoslaboratorio.blend) · [GLB](naoslaboratorio.glb) · [Generator](naoslaboratorio.py) · [Sources](naoslaboratorio.sources.json)

Start at the three-storey wing, then follow the lower gallery to building 356. At the entrance, the red and pale paving meet at the foot of the steps. The planted strip falls below the window line. Check both corners of the landing on the rising ground.

Eight footprints are grouped here. The low entrance has three estimated risers. Roof pitch, window count, rear walls and access routes are uncertain. The smaller eastern gatehouse was trimmed back from the driveway. Preserve the clearance between 359 and the adjacent shed when revising either.

## Evidence and placement

The [register](naoslaboratorio.sources.json) names the OpenStreetMap features and credits 8 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1391 m east, 5928 m south in project coordinates. Its vertical offset is 0.47426 m. The highest vertex is 21.29 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naoslaboratorio), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naoslaboratorio) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naoslaboratorio-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naoslaboratorio.py
.venv-blender/bin/python -B scripts/check_blender.py naoslaboratorio
.venv-blender/bin/python -B scripts/native_lod.py --only naoslaboratorio
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
