# Cocolí · Tinas y taludes

[Issue #1583](https://github.com/Rolilink/open-pty/issues/1583) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](cocolipresas.blend) · [GLB](cocolipresas.glb) · [Generator](cocolipresas.py) · [Sources](cocolipresas.sources.json)

The nine water-saving basins comprise three groups of three. [Follow the dividers](https://rolilink.github.io/open-pty/map/#Z3-cocolivertical) and inspect the outlets from the side. Each group has a common illustrative water height. These are 26.7, 18.5 and 10.3 m from the lake end toward the Pacific.

The shared [site profile](cocoli_site.py) carries the service roads, workshops and tower above the coarse terrain. This apron owns the ground outside the 68 m central strip. The roof rings in the plan constrain adjacent paved margins. The halls own their roofs. Compare the [full outline](https://rolilink.github.io/open-pty/map/#Z3-cocolialcance) with both channel openings. The slopes, inlets and outer shoreline are estimates.

### Check the Pacific end

The pale finger in [the seaward view](https://rolilink.github.io/open-pty/map/#Z3-cocolimar) is part of the existing [coastline w673999822 v10](https://www.openstreetmap.org/way/673999822/history/10). The ring extends from the chamber edge to approximately (−6807, −242) in scene metres, then doubles back. Its base is the existing zero-metre coastal mesh. Its material, crest height and function remain unresolved. Do not extend the service road over it.

## Evidence and placement

The [register](cocolipresas.sources.json) names the OpenStreetMap features and credits 4 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7518 m east, -1203 m south in project coordinates. Its vertical offset is 0 m. The highest vertex is 32.64 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-cocolipresas), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-cocolipresas) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-cocolipresas-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/cocoli_plan.py --write
.venv-blender/bin/python -B models/skyline/cocolipresas.py
.venv-blender/bin/python -B scripts/check_blender.py cocolipresas
.venv-blender/bin/python -B scripts/native_lod.py --only cocolipresas
node scripts/check_sources.mjs
node --test scripts/cocoli.test.js scripts/east.test.js scripts/west.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
