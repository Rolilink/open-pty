# Bella Vista · Torres de La Cresta

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](crestaaltas.blend) · [GLB](crestaaltas.glb) · [Generator](crestaaltas.py) · [Plan](crestaaltas.plan.json) · [Sources](crestaaltas.sources.json)

Start at the entrance of El Botánico, then see its perforated screen and planted garage. Continue to the balconies and gold screen of P.H. Miranda, the ribbon openings and corner canopy of Lemon Tower, the turquoise bays of 44 & Park behind Blue Park, and the blue shop front of P.H. Republic.

Elite and Torre La Cresta were seen only from far away. Two small window columns on the north wall of Torre La Cresta are not modelled. The end wall of P.H. Republic is 11 to 12 m wide in the photos and 9.8 m in the map data, which the model follows. Its south side shows only the three openings seen in a photo. A sign at P.H. Miranda reads Cresta View, and the map name is kept. Hidden podium sides and backs are plain. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](crestaaltas.sources.json) lists 7 OpenStreetMap features and 43 Mapillary photos with dates, creators, links, terms and what each one shows. Tower outlines follow the mapped parts. Heights come from street photos with solved cameras, with an error of 2 to 4 m. The photos informed original geometry. The export contains no source photos.

Local origin is -1290 m east, -850 m south in project coordinates. Its vertical offset is 11.539 m. The highest vertex is 109.75 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-crestaaltas), [the entrance of El Botánico](https://rolilink.github.io/open-pty/map/#street-centro-crestaaltas), [the perforated screen and planted garage](https://rolilink.github.io/open-pty/map/#street-centro-crestaaltas-detail), [P.H. Miranda](https://rolilink.github.io/open-pty/map/#street-centro-crestaaltasmiranda), [Lemon Tower](https://rolilink.github.io/open-pty/map/#street-centro-crestaaltaslemon), [44 & Park](https://rolilink.github.io/open-pty/map/#street-centro-crestaaltaspark), [P.H. Republic](https://rolilink.github.io/open-pty/map/#street-centro-crestaaltasrepublic).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/crestaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py crestaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only crestaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
