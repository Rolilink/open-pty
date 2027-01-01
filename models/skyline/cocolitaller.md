# Cocolí · Conjunto de talleres

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocolitaller.blend) · [GLB](cocolitaller.glb) · [Generator](cocolitaller.py) · [Sources](cocolitaller.sources.json)

The 57 small footprints are a provisional pass. Seven local building families vary roof, ventilation and entrance treatment while retaining each mapped ring. Inspect a building from both its entrance and a side elevation. The [canal-facing row](https://rolilink.github.io/open-pty/map/#Z3-cocolitaller) should remain readable when the camera pulls away.

### Continue with one footprint

Choose an ID from `cocolitaller.refs` in the [plan](cocoli.plan.json) and [#1586](https://github.com/Rolilink/open-pty/issues/1586). The matching objects stay individually named in Blender. Export through the shared four-finish writer. Separate draw calls for every building would cost 319 submissions in the closest view. The [test](../../scripts/cocoli.test.js) recovers ownership from the rings and probes the roof and footing twice per building after batching.

## Evidence and placement

The [register](cocolitaller.sources.json) names the OpenStreetMap features and credits 4 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7518 m east, -1203 m south in project coordinates. Its vertical offset is 11.42 m. The highest vertex is 35.86 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocolitaller), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocolitaller) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocolitaller-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_plan.py --write
.venv-blender/bin/python -B models/skyline/cocolitaller.py
.venv-blender/bin/python -B scripts/check_blender.py cocolitaller
.venv-blender/bin/python -B scripts/native_lod.py --only cocolitaller
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js scripts/east.test.js scripts/west.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
