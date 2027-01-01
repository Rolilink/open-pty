# Catedral Basílica Santa María la Antigua

[Issue #184](https://github.com/Rolilink/open-pty/issues/184) · [H1 walk](../../zones/casco-antiguo/H1/) · [Editable Blender scene](cascocatedral.blend) · [GLB](cascocatedral.glb) · [Generator](cascocatedral.py) · [Sources](cascocatedral.sources.json)

Start across the square. The stone centre projects in front of two white towers. Step into the approach to see the mouldings, recessed niches and different widths of the three doorways. From the side, look through each belfry. The entrance treads pick up the crossfall of the square.

The OSM outline w140348509 carries two levels and a roof colour. The façade follows the dated square photographs. The 34.4 m height, side and rear walls, roof geometry, relief and access dimensions are estimates. June 2026 photographs show a pale wall and the arched side opening. Vehicles obscure the bottom of the wall. Its footing, pier spacing and public entrance widths remain uncertain. The former outline is excluded to avoid drawing a second church beneath this one.

## Evidence and placement

The [register](cascocatedral.sources.json) names the OpenStreetMap features and credits 7 Mapillary frames and 3 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1688 m east, 1922 m south in project coordinates. Its vertical offset is 12.8 m. The highest vertex is 47.20 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cascocatedral), [the approach](https://rolilink.github.io/open-pty/map/#street-centro-cascocatedral) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cascocatedral-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/catedral_plan.py --write
.venv-blender/bin/python -B models/skyline/cascocatedral.py
.venv-blender/bin/python -B scripts/check_blender.py cascocatedral
.venv-blender/bin/python -B scripts/native_lod.py --only cascocatedral
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
