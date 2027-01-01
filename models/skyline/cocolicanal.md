# Cocolí · Cámaras y compuertas

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocolicanal.blend) · [GLB](cocolicanal.glb) · [Generator](cocolicanal.py) · [Sources](cocolicanal.sources.json)

Follow the three chambers along w424792996. Eight rolling gates occupy four pairs of positions. The two traces at the first head inform a single slab and its recess. Keep the long weighted faces separate from the short interspaces. Here the gates are static, with nine illustrative water surfaces between 26.0 and 0.58 m. These elevations and mechanical parts do not describe a working lock cycle.

### From one bank to the other

Use [the near landing](https://rolilink.github.io/open-pty/map/#street-canal-cocolipasarela) and [the return from the basin side](https://rolilink.github.io/open-pty/map/#street-canal-cocolisegunda). The shared high stage is at 28.5 m. This asset carries w1286110502 and w1286110503 between the two apron seams. The [service roads](cocolivias.md) pick up the same axes on land. The [contact test](../../scripts/cocoli.test.js) checks all 96 posts at both ends of the supports. A close frontal view can hide one of the posts behind the frame edge.

## Evidence and placement

The [register](cocolicanal.sources.json) names the OpenStreetMap features and credits 2 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7518 m east, -1203 m south in project coordinates. Its vertical offset is -1 m. The highest vertex is 46.48 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocolicanal), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocolicanal) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocolicanal-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_plan.py --write
.venv-blender/bin/python -B models/skyline/cocolicanal.py
.venv-blender/bin/python -B scripts/check_blender.py cocolicanal
.venv-blender/bin/python -B scripts/native_lod.py --only cocolicanal
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js scripts/east.test.js scripts/west.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
