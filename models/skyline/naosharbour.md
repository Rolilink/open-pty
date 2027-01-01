# Naos · Residencias de Naos

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naosharbour.blend) · [GLB](naosharbour.glb) · [Generator](naosharbour.py) · [Sources](naosharbour.sources.json)

Compare the stepped outer wings with the lobby recess, screen, stair handrails and balcony edges. The model uses the outer footprint of w580974600. The visible recesses, openings, number of floors and driveway grade are estimates informed by the neighborhood. A photo taken in the vicinity cannot establish the treatment of each wing. Confirm each one in [#1593](https://github.com/Rolilink/open-pty/issues/1593).

## Evidence and placement

The [register](naosharbour.sources.json) names the OpenStreetMap features and credits 10 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1450 m east, 6115 m south in project coordinates. Its vertical offset is 2.82789 m. The highest vertex is 26.29 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naosharbour), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naosharbour) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naosharbour-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naosharbour.py
.venv-blender/bin/python -B scripts/check_blender.py naosharbour
.venv-blender/bin/python -B scripts/native_lod.py --only naosharbour
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
