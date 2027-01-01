# Cocolí · Vías de servicio

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocolivias.blend) · [GLB](cocolivias.glb) · [Generator](cocolivias.py) · [Sources](cocolivias.sources.json)

The 30 service ways cover about 9.38 km. Their estimated four-metre width narrows beside six tight wall edges. The centre lines stay in place. At each end of the two gate crossings, this mesh meets the separate [crossing deck](cocolicanal.md). The route is an exterior inspection. Public access is unknown.

Start at [the outer bend](https://rolilink.github.io/open-pty/map/#street-canal-cocolicurva). Follow w837594980 uphill through [the cut slope](https://rolilink.github.io/open-pty/map/#street-canal-cocolisubida) to the [rail](https://rolilink.github.io/open-pty/map/#street-canal-cocolirampa). Vegetation at the bend, lights, yellow edges and drainage hardware are estimates based on the visible surroundings. Use the mapped bend for alignment. Roadside photos do not establish the layout of inner gates.

### Surface checks

[Probe the assembled route](../../scripts/cocoli.test.js) through all junctions, crossing joins and the edge of the graded apron. Compare the open sky above each contact point. Keep the compacted surface clear of light bases and the rail. External road connections outside this plan still require independent evidence.

## Evidence and placement

The [register](cocolivias.sources.json) names the OpenStreetMap features and credits 4 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7518 m east, -1203 m south in project coordinates. Its vertical offset is 7.93484 m. The highest vertex is 37.25 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocolivias), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocolivias) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocolivias-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_plan.py --write
.venv-blender/bin/python -B models/skyline/cocolivias.py
.venv-blender/bin/python -B scripts/check_blender.py cocolivias
.venv-blender/bin/python -B scripts/native_lod.py --only cocolivias
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js scripts/east.test.js scripts/west.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
