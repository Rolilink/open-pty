# Cocolí · Accesos de la ladera

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocoliborde.blend) · [GLB](cocoliborde.glb) · [Generator](cocoliborde.py) · [Sources](cocoliborde.sources.json)

Five building outlines sit on the outer slope. The four enclosed buildings use stepped or tapered foundations. The fifth is an overhead roof on six piers. Its shared edge with w1113774806 follows the mapped ring. Follow [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocoliborde) under the canopy and look back from [the south entrance](https://rolilink.github.io/open-pty/map/#street-canal-cocoliborde-detail).

Rebuild the [apron](cocolipresas.md) and [service roads](cocolivias.md) first. The generator checks the minimum gap over the whole crossing, including the road paint. The independent test samples the centre line and the feet of all six piers. These checks are for rendering. They do not give usable vehicle clearances.

The floor levels, roof shapes, stairs and doors are provisional. Keep [#1595](https://github.com/Rolilink/open-pty/issues/1595) open until each location has its own street view and grade review.

## Evidence and placement

The [register](cocoliborde.sources.json) names the OpenStreetMap features and credits 4 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7518 m east, -1203 m south in project coordinates. Its vertical offset is 10.15502 m. The highest vertex is 34.97 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocoliborde), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocoliborde) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocoliborde-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_borde.py --write
.venv-blender/bin/python -B models/skyline/cocoliborde.py
.venv-blender/bin/python -B scripts/check_blender.py cocoliborde
.venv-blender/bin/python -B scripts/native_lod.py --only cocoliborde
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
