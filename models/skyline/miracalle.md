# Miraflores · Entrada y paradas

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](miracalle.blend) · [GLB](miracalle.glb) · [Generator](miracalle.py) · [Sources](miracalle.sources.json)

## Follow the visitor road

Eight road segments lead past two lower stops and two parking areas. From the [median opening](https://rolilink.github.io/open-pty/map/#Z3-miraisla), follow the painted crossing to the [stairs](miraloma.md). Compare the shaded walk, tactile strips, curb openings, parking stripes, drainage, tree pits and small vehicles from both directions. The [cinema entry](miracine.md) meets a separate apron under a projecting canopy.

Use the lower road IDs in the [shared plan](miraloma.plan.json) to match extensions to the surrounding road network. [w263956805](https://www.openstreetmap.org/way/263956805) stays in the base road network. The asphalt finish extends across its first four segments to cover both parking junctions. Check the [flush openings](https://rolilink.github.io/open-pty/map/#street-canal-mirarefugio) and the paint relief on top. The car positions, paint, street furniture and plants illustrate the setting. The stops do not establish service schedules or current public access.

## Evidence and placement

The [register](miracalle.sources.json) names the OpenStreetMap features and credits 12 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7790 m east, -3110 m south in project coordinates. Its vertical offset is 5.266 m. The highest vertex is 16.92 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-miracalle), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-miracalle) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-miracalle-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 scripts/miraloma_plan.py --write
.venv-blender/bin/python -B models/skyline/miracalle.py
.venv-blender/bin/python -B scripts/check_blender.py miracalle
.venv-blender/bin/python -B scripts/native_lod.py --only miracalle
node scripts/check_sources.mjs
node --test scripts/miraflores_arrival.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
