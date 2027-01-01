# Pedro Miguel · Patio de servicio

[Issue #1584](https://github.com/Rolilink/open-pty/issues/1584) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](pedropatio.blend) · [GLB](pedropatio.glb) · [Generator](pedropatio.py) · [Sources](pedropatio.sources.json)

Eleven individual outlines use five families of service buildings. The roof shapes, fins, shutters and threshold details are provisional. See [#1589](https://github.com/Rolilink/open-pty/issues/1589) for the remaining work.

Follow the [downhill face](https://rolilink.github.io/open-pty/map/#street-canal-pedroterrazas) of w854960196 to the [entrance](https://rolilink.github.io/open-pty/map/#street-canal-pedroumbral). Three planted terraces step up to the corner. The covered doorway has four risers and a recessed landing. Check both handrails against the landing, then follow each post to its footing. Grade and planting are inferred. No public through path or step-free access has been established.

## Evidence and placement

The [register](pedropatio.sources.json) names the OpenStreetMap features and credits 3 Mapillary frames and 4 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -10173 m east, -5178 m south in project coordinates. Its vertical offset is 16.59 m. The highest vertex is 31.98 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-pedropatio), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-pedropatio) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-pedropatio-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/pedromiguel_plan.py --write
.venv-blender/bin/python -B models/skyline/pedropatio.py
.venv-blender/bin/python -B scripts/check_blender.py pedropatio
.venv-blender/bin/python -B scripts/native_lod.py --only pedropatio
node scripts/check_sources.mjs
node --test scripts/pedromiguel_approach.test.js scripts/pedromiguel_display.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
