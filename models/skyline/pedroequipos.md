# Pedro Miguel · Grúa y locomotoras

[Issue #1584](https://github.com/Rolilink/open-pty/issues/1584) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](pedroequipos.blend) · [GLB](pedroequipos.glb) · [Generator](pedroequipos.py) · [Sources](pedroequipos.sources.json)

A rail crane and four towing locomotives sit on the existing Pedro Miguel lock. Inspect the [boom from below](https://rolilink.github.io/open-pty/map/#street-canal-pedropluma) and [the two drums](https://rolilink.github.io/open-pty/map/#street-canal-pedrotambor). The 18 triangulated bays tie the two sides of the boom together. Follow the cables past the cab, then check the sheaves and hook.

The [upper-stage locomotive](https://rolilink.github.io/open-pty/map/#street-canal-pedroruedas) and [lower-stage locomotive](https://rolilink.github.io/open-pty/map/#street-canal-pedrotren) use different rail elevations. Recheck all 40 wheel contacts whenever the underlying lock or tracks change. The short dark strips beneath the bogies support the rails.

The reference photographs span different dates and show different equipment positions. This scene is a static interpretation. The number of vehicles, placement, load, dimensions and cable routing do not establish an actual operating configuration.

## Evidence and placement

The [register](pedroequipos.sources.json) names the OpenStreetMap features and credits 1 Mapillary frame and 6 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -10173 m east, -5178 m south in project coordinates. Its vertical offset is 19.32 m. The highest vertex is 37.20 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-pedroequipos), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-pedroequipos) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-pedroequipos-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/pedromiguel_plan.py --write
.venv-blender/bin/python -B models/skyline/pedroequipos.py
.venv-blender/bin/python -B scripts/check_blender.py pedroequipos
.venv-blender/bin/python -B scripts/native_lod.py --only pedroequipos
node scripts/check_sources.mjs
node --test scripts/pedromiguel_approach.test.js scripts/pedromiguel_display.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
