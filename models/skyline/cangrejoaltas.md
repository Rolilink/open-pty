# El Cangrejo · Más torres

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cangrejoaltas.blend) · [GLB](cangrejoaltas.glb) · [Generator](cangrejoaltas.py) · [Plan](cangrejoaltas.plan.json) · [Sources](cangrejoaltas.sources.json)

Start at the shop fronts and podium of P.H. Marquis, then see it with Cranc. Look up at Sky Swiss and Aurora, and find Mirador del Cangrejo from farther away.

Mirador del Cangrejo was seen only from 230 m or more, and its podium is an estimate. Photos suggest its front is 26 m wide, but the map gives 29.9 m and the model follows the map. The west side and ground floor of Aurora, the rear podium walls of Marquis and Cranc and the back of Mirador are plain. Recess depths, planting and roof equipment are estimates. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](cangrejoaltas.sources.json) lists 5 OpenStreetMap features and 23 Mapillary photos with dates, creators, links, terms and what each one shows. Tower outlines follow the mapped parts. Cranc has a mapped height. The other heights come from sight lines in street photos. The photos informed original geometry. The export contains no source photos.

Local origin is -930 m east, -1880 m south in project coordinates. Its vertical offset is 22.605 m. The highest vertex is 116.88 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cangrejoaltas), [the podium of P.H. Marquis](https://rolilink.github.io/open-pty/map/#street-centro-cangrejoaltas), [Marquis and Cranc](https://rolilink.github.io/open-pty/map/#street-centro-cangrejoaltas-detail), [Sky Swiss and Aurora](https://rolilink.github.io/open-pty/map/#street-centro-cangrejoaltasswiss), [Mirador del Cangrejo](https://rolilink.github.io/open-pty/map/#street-centro-cangrejoaltasmirador).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/cangrejoaltas.py
.venv-blender/bin/python -B scripts/check_blender.py cangrejoaltas
.venv-blender/bin/python -B scripts/native_lod.py --only cangrejoaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
