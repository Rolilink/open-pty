# Naos · Parque de la Calzada

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naosparque.blend) · [GLB](naosparque.glb) · [Generator](naosparque.py) · [Sources](naosparque.sources.json)

Follow the red path between the palms from the zebra crossing. Follow the cycle loop for about 277 m to the rest bays and look toward the lookout. The landscape includes 22 palms, 13 shade trees and 204 flowering shrubs. Sixteen twin lamps mark the loop and nearby rest areas.

This is a provisional arrangement. The paths use mapped geometry. Bench positions, planting densities, shoreline protection, footings and parking markings need closer evidence. Do not treat the shore as a surveyed tide line.

## Evidence and placement

The [register](naosparque.sources.json) names the OpenStreetMap features and credits 11 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -947 m east, 6040 m south in project coordinates. Its vertical offset is -1.85 m. The highest vertex is 9.13 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naosparque), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naosparque) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naosparque-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naosparque.py
.venv-blender/bin/python -B scripts/check_blender.py naosparque
.venv-blender/bin/python -B scripts/native_lod.py --only naosparque
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
