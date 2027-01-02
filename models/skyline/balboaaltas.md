# Bella Vista · Torres de Avenida Balboa

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](balboaaltas.blend) · [GLB](balboaaltas.glb) · [Generator](balboaaltas.py) · [Plan](balboaaltas.plan.json) · [Sources](balboaaltas.sources.json)

Start below Costanera for its crown and V columns. Then see The Palace, the paired Blue Park and Prestige, Marina Park Tower, Dynasty Residences and Torre Cerromar with their podium fronts.

No photo shows the podium backs, the south faces of Blue Park and Prestige, most of the west face of Blue Park or the lower east face of The Palace. Those parts are plain. Garage passages are 9 m deep by estimate. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](balboaaltas.sources.json) lists 8 OpenStreetMap features and 57 Mapillary photos with dates, creators, links, terms and what each one shows. Tower outlines follow the mapped parts. Heights come from sight lines in street photos. The photos informed original geometry. The export contains no source photos.

Local origin is -1030 m east, -680 m south in project coordinates. Its vertical offset is 9.422 m. The highest vertex is 192.37 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-balboaaltas), [P.H. Costanera](https://rolilink.github.io/open-pty/map/#street-centro-balboaaltas), [The Palace](https://rolilink.github.io/open-pty/map/#street-centro-balboaaltas-detail), [Blue Park and Prestige](https://rolilink.github.io/open-pty/map/#street-centro-balboaaltasbluepark), [Marina Park Tower](https://rolilink.github.io/open-pty/map/#street-centro-balboaaltasmarina), [Dynasty Residences](https://rolilink.github.io/open-pty/map/#street-centro-balboaaltasdynasty), [Torre Cerromar](https://rolilink.github.io/open-pty/map/#street-centro-balboaaltascerromar).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/balboaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py balboaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only balboaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
