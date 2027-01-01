# Naos · Avenida Amador

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naoscalzada.blend) · [GLB](naoscalzada.glb) · [Generator](naoscalzada.py) · [Sources](naoscalzada.sources.json)

Start at the first roundabout. Trace the stripes from the verge to the median and then across to the path. The model uses the retained city roads for contact height. Additional paving connects the path heads and the Isla Perico-R stop. Look for five stops, eleven mapped crossing points, cycle markings, twin lamps, palms and planting beside the road.

Twenty-one approach panels cover about 33 m². Endpoints of w1053826534, w863562492 and w1053826535 need more evidence. Some retained surfaces rise by about 8 cm. Dimensions, curb breaks, planted margins and stop furniture are estimates. The paths have no verified accessibility rating.

## Evidence and placement

The [register](naoscalzada.sources.json) names the OpenStreetMap features and credits 13 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1490 m east, 5670 m south in project coordinates. Its vertical offset is -0.11 m. The highest vertex is 10.99 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naoscalzada), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naoscalzada) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naoscalzada-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naoscalzada.py
.venv-blender/bin/python -B scripts/check_blender.py naoscalzada
.venv-blender/bin/python -B scripts/native_lod.py --only naoscalzada
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
