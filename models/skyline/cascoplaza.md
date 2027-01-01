# San Felipe · Plaza de la Independencia

[Issue #184](https://github.com/Rolilink/open-pty/issues/184) · [H1 walk](../../zones/casco-antiguo/H1/) · [Editable Blender scene](cascoplaza.blend) · [GLB](cascoplaza.glb) · [Generator](cascoplaza.py) · [Sources](cascoplaza.sources.json)

Stand on the path beside the garden beds and look back toward the cathedral. Check the octagonal bandstand, its raised floor and the way the benches meet the paths. The square contains six beds, five mapped trees and seven anonymous busts on plinths. Low openwork railings follow the six planted beds.

The square uses w1571507728. The bandstand occupies w600782162, which has its own geometry here and is excluded from the San Felipe block batch. The stairs, accessible route, plaques, dates and exact planting are unverified. Do not infer identities from these markers.

## Evidence and placement

The [register](cascoplaza.sources.json) names the OpenStreetMap features and credits 7 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1621 m east, 1939 m south in project coordinates. Its vertical offset is 12.30519 m. The highest vertex is 26.14 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cascoplaza), [the approach](https://rolilink.github.io/open-pty/map/#street-centro-cascoplaza) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cascoplaza-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cascoplaza_plan.py --write
.venv-blender/bin/python -B models/skyline/cascoplaza.py
.venv-blender/bin/python -B scripts/check_blender.py cascoplaza
.venv-blender/bin/python -B scripts/native_lod.py --only cascoplaza
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
