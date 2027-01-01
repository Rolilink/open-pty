# Cocolí · Naves de servicio

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocolinaves.blend) · [GLB](cocolinaves.glb) · [Generator](cocolinaves.py) · [Sources](cocolinaves.sources.json)

Six service halls sit beside the basin sets. Compare the [lake end](https://rolilink.github.io/open-pty/map/#Z3-cocolicasetas) with a [side approach](https://rolilink.github.io/open-pty/map/#street-canal-cocoliescalera). The blue hipped roofs, raised ridge lights, pale walls and dark, inset loading bays come from visible local patterns.

Inspect the [loading thresholds](https://rolilink.github.io/open-pty/map/#street-canal-cocolipuertas) and the [shared court](https://rolilink.github.io/open-pty/map/#Z3-cocolirampa). In the model, five paved yards reach a mapped roadway. A transverse hall shares its neighbour’s yard. All 46 shutter transitions are estimates.

### Loading thresholds

The pale strip is an inclined concrete apron. It falls from 10 cm above the deck at the shutter to 5 cm at the pavement. The yellow islands end on either side of the opening. The generator casts rays along the middle and 2 cm inside both jambs, then checks the forward connection to the road at every level of detail. Keep these tests when rebuilding the halls.

### What needs confirmation

Use [#1590](https://github.com/Rolilink/open-pty/issues/1590) to take one of the six footprints. Check which door receives vehicles, how its apron joins the roadway and whether a raised curb continues around the corner. Treat opening counts, unseen walls and equipment as provisional. Mark the exact feature in the next review.

## Evidence and placement

The [register](cocolinaves.sources.json) names the OpenStreetMap features and credits 1 Mapillary frame and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7518 m east, -1203 m south in project coordinates. Its vertical offset is 0 m. The highest vertex is 37.88 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocolinaves), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocolinaves) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocolinaves-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_plan.py --write
.venv-blender/bin/python -B models/skyline/cocolinaves.py
.venv-blender/bin/python -B scripts/check_blender.py cocolinaves
.venv-blender/bin/python -B scripts/native_lod.py --only cocolinaves
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js scripts/east.test.js scripts/west.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
