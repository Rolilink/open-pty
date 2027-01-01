# Pedro Miguel · Calles de servicio

[Issue #1584](https://github.com/Rolilink/open-pty/issues/1584) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](pedrovia.blend) · [GLB](pedrovia.glb) · [Generator](pedrovia.py) · [Sources](pedrovia.sources.json)

The model follows 24 service ways with about 2.86 km of mapped centre lines. At w62161271 the retained highway carries the last 5.79 m. A narrow trim keeps the roadway outside the workshop and three adjacent buildings. Widths, curb profiles, paint and fixtures are estimates. Public access is unknown.

Inspect the [upper rail approach](https://rolilink.github.io/open-pty/map/#street-canal-pedroriel) and [return along the fence](https://rolilink.github.io/open-pty/map/#street-canal-pedroregreso). Dark asphalt changes to concrete only at the transverse tracks. The two modelled transitions on w854960187 and w62161647 leave the rail heads exposed by about 5 cm. These are rendering measurements, not accessibility or safety assessments.

After adjusting grade, test the exported surfaces together with the retained tracks and the underlying sloped bank. Treat the seam between the two materials and any actual break in the pavement as different checks.

## Evidence and placement

The [register](pedrovia.sources.json) names the OpenStreetMap features and credits 5 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -10173 m east, -5178 m south in project coordinates. Its vertical offset is 16.7 m. The highest vertex is 33.95 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-pedrovia), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-pedrovia) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-pedrovia-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/pedromiguel_plan.py --write
.venv-blender/bin/python -B models/skyline/pedrovia.py
.venv-blender/bin/python -B scripts/check_blender.py pedrovia
.venv-blender/bin/python -B scripts/native_lod.py --only pedrovia
node scripts/check_sources.mjs
node --test scripts/pedromiguel_approach.test.js scripts/pedromiguel_display.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
