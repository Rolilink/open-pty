# Amador · Paseo de los comercios

[Issue #1238](https://github.com/Rolilink/open-pty/issues/1238) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](amadorpaseo.blend) · [GLB](amadorpaseo.glb) · [Generator](amadorpaseo.py) · [Sources](amadorpaseo.sources.json)

## From the beach path to the roundabout

At the beach, find the gap in the waterfront edge. Walk the balustrade and turn inland to the [three commercial buildings](amadorlocal.md). Check where the yellow edges stop for each entrance. The road changes material near the roundabout. Look back across the planted center toward the museum approach and the [next crossing](biojardin.md).

The [survey](amadorpaseo.plan.json) records 51 features. This scene replaces 16 road and walking lines across tiles `-2_1` and `-2_2`. It includes approximately 148 m of waterfront paving, lanterns, planters and a row of flagpoles. The lanes and steps follow the mapped routes. Widths, planting, the shape of the figures on the traffic island, the flag folds, the level changes and the finish of the plaza are estimates. The planting leaves room for each entrance.

Rebuild the commercial scene first if its frontage anchors change. Verify that the curb breaks align with the walking surfaces and both ends of the roundabout meet the existing pavement.

## Evidence and placement

The [register](amadorpaseo.sources.json) names the OpenStreetMap features and credits 22 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -2810 m east, 3890 m south in project coordinates. Its vertical offset is 0.047 m. The highest vertex is 14.43 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-amadorpaseo), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-row) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-row-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 scripts/amadorpaseo_plan.py --pbf .cache/panama-latest.osm.pbf --write
.venv-blender/bin/python -B models/skyline/amadorpaseo.py
.venv-blender/bin/python -B scripts/check_blender.py amadorpaseo
.venv-blender/bin/python -B scripts/native_lod.py --only amadorpaseo
node scripts/check_sources.mjs
node --test scripts/amador_walk.test.js
```

Update the [contributor record](../../credits/changes/amador-paseo.json) through the [credit workflow](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
