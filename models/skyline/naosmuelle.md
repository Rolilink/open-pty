# Naos · Muelle y anexos

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naosmuelle.blend) · [GLB](naosmuelle.glb) · [Generator](naosmuelle.py) · [Sources](naosmuelle.sources.json)

Follow the paved approach and its yellow edge toward the open shelter. The path changes to timber above the water. In the model the gangway falls from 0.36 m to 0.024 m, with rails clear of the walking width. The forecourt has a contrasting strip, two twin lanterns and four benches.

The ten roof outlines, four pier polygons and individual bearings are provisional. Confirm the timber surface, bench spacing, water level and public entrance before relying on any dimensions. The shore grades do not represent tidal conditions. See [#1593](https://github.com/Rolilink/open-pty/issues/1593).

## Evidence and placement

The [register](naosmuelle.sources.json) names the OpenStreetMap features and credits 14 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1480 m east, 5800 m south in project coordinates. Its vertical offset is -2.02 m. The highest vertex is 13.45 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naosmuelle), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naosmuelle) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naosmuelle-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naosmuelle.py
.venv-blender/bin/python -B scripts/check_blender.py naosmuelle
.venv-blender/bin/python -B scripts/native_lod.py --only naosmuelle
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
