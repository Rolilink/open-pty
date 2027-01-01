# Pedro Miguel · Talleres y nave longitudinal

[Issue #1584](https://github.com/Rolilink/open-pty/issues/1584) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](pedronaves.blend) · [GLB](pedronaves.glb) · [Generator](pedronaves.py) · [Sources](pedronaves.sources.json)

Four workshop footprints run along the inland bank. Start at the [fenced approach](https://rolilink.github.io/open-pty/map/#street-canal-pedroporton) and follow the long façades toward the water. Check the level changes between individual gables, vented ridges, recessed shutters, windows and projecting eaves.

Track w854960188 through w854960191 individually in [#1589](https://github.com/Rolilink/open-pty/issues/1589). The photos show the group from a distance. They do not establish which door belongs to each workshop. Check the buried ends of both the jambs and the screen posts after any floor adjustment. The road must remain separate from the footings.

## Evidence and placement

The [register](pedronaves.sources.json) names the OpenStreetMap features and credits 3 Mapillary frames and 3 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -10173 m east, -5178 m south in project coordinates. Its vertical offset is 22.71424 m. The highest vertex is 38.57 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-pedronaves), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-pedronaves) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-pedronaves-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/pedromiguel_plan.py --write
.venv-blender/bin/python -B models/skyline/pedronaves.py
.venv-blender/bin/python -B scripts/check_blender.py pedronaves
.venv-blender/bin/python -B scripts/native_lod.py --only pedronaves
node scripts/check_sources.mjs
node --test scripts/pedromiguel_approach.test.js scripts/pedromiguel_display.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
