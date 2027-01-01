# Esclusas de Miraflores · Cámaras y compuertas

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](miracanal.blend) · [GLB](miracanal.glb) · [Generator](miracanal.py) · [Sources](miracanal.sources.json)

## Read the two flights from the water

The waterways follow [r11382234](https://www.openstreetmap.org/relation/11382234) and [r11491019](https://www.openstreetmap.org/relation/11491019). Start [over the chambers](https://rolilink.github.io/open-pty/map/#Z3-miraplanta). Zoom in on a [meeting seam](https://rolilink.github.io/open-pty/map/#street-canal-miracierre), the [hinge](https://rolilink.github.io/open-pty/map/#street-canal-mirabisagra-detail) and a [tow locomotive](https://rolilink.github.io/open-pty/map/#street-canal-riel-detail). Walk back to the [control house](../canal/miraflores.md) on the 19.40 m island.

The 12 pairs of gates, stepped pools, guide rails, towing machines and deck lighting form one static scene. The illustrated stages differ across the two lanes. The number and position of vehicles, the hardware, underwater shape and water levels are estimates. This scene cannot be used to predict lock operation, clearance or tides.

## Evidence and placement

The [register](miracanal.sources.json) names the OpenStreetMap features and credits 10 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7867.518 m east, -2932.746 m south in project coordinates. Its vertical offset is 2.05 m. The highest vertex is 42.81 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-miracanal), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-miracanal) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-miracanal-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/skyline/miracanal.py
.venv-blender/bin/python -B scripts/check_blender.py miracanal
.venv-blender/bin/python -B scripts/native_lod.py --only miracanal
node scripts/check_sources.mjs
node --test scripts/miraflores.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
