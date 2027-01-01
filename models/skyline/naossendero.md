# Naos · Senderos de la isla

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naossendero.blend) · [GLB](naossendero.glb) · [Generator](naossendero.py) · [Sources](naossendero.sources.json)

Approach the lookout stairs from the side, then look back from the deck. The model rises from 0.35 to 4.16 m across 21 estimated steps. The landing rests on a crossbeam. The handrails turn into the sides so that the 1.55 m clear route stays open. Check the adjoining deck separately when moving the landing.

The step dimensions, path surfaces and handrails are estimates. The dark solid beyond the landing represents the separate bunker w885365051. A walkable model connection does not establish access rights or a step-free route.

## Evidence and placement

The [register](naossendero.sources.json) names the OpenStreetMap features and credits 14 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1240 m east, 6080 m south in project coordinates. Its vertical offset is -0.13 m. The highest vertex is 21.56 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naossendero), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naossendero) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naossendero-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naossendero.py
.venv-blender/bin/python -B scripts/check_blender.py naossendero
.venv-blender/bin/python -B scripts/native_lod.py --only naossendero
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
