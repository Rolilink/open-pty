# Amador · Jardines del Biomuseo y paseo

[Issue #1238](https://github.com/Rolilink/open-pty/issues/1238) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](biojardin.blend) · [GLB](biojardin.glb) · [Generator](biojardin.py) · [Sources](biojardin.sources.json)

## From the promenade to the atrium

Follow w863562497 across the divided avenue and the cycle strip. The first metre overlaps the retained shore walk w495813261. A graded link blends the crossing into the road and cycle surfaces. Follow the garden paths to w608734680, where the ramp rises to the [Biomuseo](../canal/biomuseo.md) landing at 3.10 m in the project. Inspect the separate stair landings, gardens, two-arm lamps, hedges and seaward benches from eye height.

The [survey](biojardin.plan.json) contains 43 features. This scene replaces 20 base road and path lines in tile `-2_2`. The [avenue generator](amador_avenue.py) shares the ground mask with the garden. The render estimates surface widths, ramp profiles, street planting, stonework and individual lamps. OpenStreetMap locates the paths and stops. Repeated palms and low flower beds reflect the photographic evidence. Their placement is illustrative.

The [walk tests](../../scripts/amador_walk.test.js) use actual triangles from all three levels. They measure both path edges and the center at 8 cm intervals on selected transitions, allow centimetre-scale export rounding, and compare both ends of the entrance against the museum. They do not certify slopes for public use.

## Evidence and placement

The [register](biojardin.sources.json) names the OpenStreetMap features and credits 26 Mapillary frames and 1 Wikimedia Commons photograph. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -2724 m east, 4211 m south in project coordinates. Its vertical offset is -0.38 m. The highest vertex is 17.21 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-biojardin), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-biotramo) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-biotramo-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 scripts/biojardin_plan.py --pbf .cache/panama-latest.osm.pbf --write
.venv-blender/bin/python -B models/skyline/biojardin.py
.venv-blender/bin/python -B scripts/check_blender.py biojardin
.venv-blender/bin/python -B scripts/native_lod.py --only biojardin
node scripts/check_sources.mjs
node --test scripts/amador_walk.test.js
```

Update the [contributor record](../../credits/changes/amador-biojardin.json) through the [credit workflow](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
