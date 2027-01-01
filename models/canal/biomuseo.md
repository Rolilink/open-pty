# Biomuseo · Calzada de Amador

[Issue #1238](https://github.com/Rolilink/open-pty/issues/1238) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](biomuseo.blend) · [GLB](biomuseo.glb) · [Generator](biomuseo.py) · [Sources](biomuseo.sources.json)

## Test the two sides of the atrium

Start under the folded eaves and look through the atrium toward the water. Follow the wide landing to [the garden paths](../skyline/biojardin.md). Check the slender edge of the red gallery from the street, then look back from the entrance to see how its diagonal members meet the supports. The canopy projects beyond the enclosed walls. Daylight should pass between the roof planes.

The outline is w74450873. The side views show the layered roof, projecting galleries and deep concrete edges. The underside views help separate a canopy rib from a full-depth truss. The model gives each inclined support a bearing. Roof elevations, fold angles, structure, glazing divisions and concealed walls are estimates. The 3.10 m landing is a shared model level for the ramp and both stairs. It does not establish accessibility in the field.

## Evidence and placement

The [register](biomuseo.sources.json) names the OpenStreetMap features and credits 6 Mapillary frames and 3 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -2724 m east, 4211 m south in project coordinates. Its vertical offset is 0 m. The highest vertex is 23.82 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-biomuseo), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-biomuseo) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-biomuseo-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/canal/biomuseo.py
.venv-blender/bin/python -B scripts/check_blender.py biomuseo
.venv-blender/bin/python -B scripts/native_lod.py --only biomuseo
node scripts/check_sources.mjs
node --test scripts/amador_walk.test.js
```

Update the [contributor record](../../credits/changes/amador-biomuseo.json) through the [credit workflow](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
