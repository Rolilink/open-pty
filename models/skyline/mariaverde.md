# Santa María · Boulevard y bordes verdes

[Issue #1601](https://github.com/Rolilink/open-pty/issues/1601) · [E1 walk](../../zones/panama-este/E1/) · [Editable Blender scene](mariaverde.blend) · [GLB](mariaverde.glb) · [Generator](mariaverde.py) · [Sources](mariaverde.sources.json)

Compare the palm rows and staggered planting at the boulevard with the spreading trees on the cross street. Gaps between separate beds keep several approaches open. Check the grass, clipped screens and palms again from farther away to see the street edge at each detail level.

Nineteen stretches of verge, 165 low shrubs and 20 screens add a second layer of planting. The arrangement, species, road setbacks and planting heights represent nearby street character. They do not establish access to the golf course, private roads or individual entrances. Confirm those edges in [#1601](https://github.com/Rolilink/open-pty/issues/1601).

## Evidence and placement

The [register](mariaverde.sources.json) names the OpenStreetMap features and credits 8 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is 6360 m east, -6310 m south in project coordinates. Its vertical offset is 5.04831 m. The highest vertex is 17.77 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#E1-mariaverde), [the approach](https://rolilink.github.io/open-pty/map/#street-centro-mariaverde) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-mariaverde-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/mariaverde_plan.py --write
.venv-blender/bin/python -B models/skyline/mariaverde.py
.venv-blender/bin/python -B scripts/check_blender.py mariaverde
.venv-blender/bin/python -B scripts/native_lod.py --only mariaverde
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
