# El Cangrejo · Torres de Vía Argentina norte

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cangrejonorte.blend) · [GLB](cangrejonorte.glb) · [Generator](cangrejonorte.py) · [Plan](cangrejonorte.plan.json) · [Sources](cangrejonorte.sources.json)

Start west of Mont Royale for its window columns and sloped crowns, with Astoria and a red tiled spire behind it. Then walk Vía Argentina past Torre El Cangrejo, the arched entrance of Argentina Tower and the curved podium of Cristal Park. Look back for the wavy front of Terrazas and the spires of Terranova, Portanova and Vistanova.

Vistanova was seen only from far away and has no deep recesses. Terrazas may be up to 10 m taller than modelled. Most east faces, the backs of Vistanova, Cristal Park, Argentina Tower and Torre El Cangrejo, and the podiums of Terranova, Astoria, Portanova and Terrazas are plain because other buildings or trees hide them. Trees also hide the lower storeys of four south-east sides, where the window columns are continued as an estimate. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](cangrejonorte.sources.json) lists 9 OpenStreetMap features and 28 Mapillary photos with dates, creators, links, terms and what each one shows. Tower outlines follow the mapped parts. Heights come from street photos with solved cameras, with an error of 1 to 5 m for most towers. The photos informed original geometry. The export contains no source photos.

Local origin is -1085 m east, -2120 m south in project coordinates. Its vertical offset is 34.154 m. The highest vertex is 139.65 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cangrejonorte), [Mont Royale and Astoria](https://rolilink.github.io/open-pty/map/#street-centro-cangrejonorte), [Cristal Park on Vía Argentina](https://rolilink.github.io/open-pty/map/#street-centro-cangrejonorte-detail), [Argentina Tower and Torre El Cangrejo](https://rolilink.github.io/open-pty/map/#street-centro-cangrejonorteargentina), [Terrazas and the tiled spires](https://rolilink.github.io/open-pty/map/#street-centro-cangrejonorteterrazas), [Mont Royale from the south](https://rolilink.github.io/open-pty/map/#street-centro-cangrejonorteroyale).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/cangrejonorte.py
.venv-blender/bin/python -B scripts/check_blender.py cangrejonorte
.venv-blender/bin/python -B scripts/native_lod.py --only cangrejonorte
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
