# Cocolí · Torre y talleres

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocolitorre.blend) · [GLB](cocolitorre.glb) · [Generator](cocolitorre.py) · [Sources](cocolitorre.sources.json)

The observation room projects from a concrete core over the working apron. Compare the [glazed return](https://rolilink.github.io/open-pty/map/#street-canal-cocolitorresur) with the view of the [entrance from below](https://rolilink.github.io/open-pty/map/#street-canal-cocolivolado). Trace the lower roof, landing, glass line, cantilever, railing and cap in that order.

Check the [side of the blue podium](https://rolilink.github.io/open-pty/map/#street-canal-cocolipodio) and [parking edge](https://rolilink.github.io/open-pty/map/#street-canal-cocoliparqueo). This version uses a 5.71 m stair and 2.30 m upper landing. These dimensions are estimates from the model.

The small footprint w516774940 is a plausible shaft location. Its identity and the exterior dimensions remain estimates. The two other footprints are w516772989 and w516773005. Do not extend the small shaft ring to cover the projecting upper storey or move the service route underneath it. The paths are inspection viewpoints. Step-free entry and actual access remain unknown.

## Evidence and placement

The [register](cocolitorre.sources.json) names the OpenStreetMap features and credits 2 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7748 m east, -1423 m south in project coordinates. Its vertical offset is 28.34 m. The highest vertex is 63.90 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocolitorre), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocolitorre) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocolitorre-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_plan.py --write
.venv-blender/bin/python -B models/skyline/cocolitorre.py
.venv-blender/bin/python -B scripts/check_blender.py cocolitorre
.venv-blender/bin/python -B scripts/native_lod.py --only cocolitorre
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js scripts/east.test.js scripts/west.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
