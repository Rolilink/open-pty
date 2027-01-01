# Amador · Restaurante, Pencas y Moses

[Issue #1238](https://github.com/Rolilink/open-pty/issues/1238) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](amadorlocal.blend) · [GLB](amadorlocal.glb) · [Generator](amadorlocal.py) · [Sources](amadorlocal.sources.json)

## Walk the three shop fronts

1. At w387009647, face the pavilion from the central verge. The rectangular glazed bay sits back under a solid triangular gable. Check the return wall for the projecting roof, stone facing and shadow between the terrace and edge.
2. At w387009648, follow the approach to Pencas. The stair rises to an open yellow gallery. Inspect the recessed openings under the slab, the transom and landing from an oblique angle.
3. At w387009649, walk past the bicycle shop. The stepped wall, high metal canopy, shaded core and bicycle stands belong to the same site.

The three outlines meet the [street model](amadorpaseo.md) at separate approach levels. Roof pitches, tread counts, door positions, interiors, bikes and hidden sides are estimates. Check all three stair joins again if the street crossfall changes.

The [lower return](https://rolilink.github.io/open-pty/map/#street-amador-pencas-bajo) passes around a parking column. At the [door](https://rolilink.github.io/open-pty/map/#street-amador-pencas-bajo-detail), a 1.90 m wide landing at 5.255 m clears the slope across both leaves. Its 1.23 m length reaches under the estimated frame. The simulated walkway is continuous. These are design dimensions and cannot establish real accessibility.

## Evidence and placement

The [register](amadorlocal.sources.json) names the OpenStreetMap features and credits 10 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -2800 m east, 3860 m south in project coordinates. Its vertical offset is 2.5817 m. The highest vertex is 16.33 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-amadorlocal), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-pencas) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-pencas-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/skyline/amadorlocal.py
.venv-blender/bin/python -B scripts/check_blender.py amadorlocal
.venv-blender/bin/python -B scripts/native_lod.py --only amadorlocal
node scripts/check_sources.mjs
node --test scripts/amador_walk.test.js
```

Update the [contributor record](../../credits/changes/amador-comercios.json) through the [credit workflow](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
