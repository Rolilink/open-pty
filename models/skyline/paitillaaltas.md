# Punta Paitilla · Torres altas

[Issue #1607](https://github.com/Rolilink/open-pty/issues/1607) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](paitillaaltas.blend) · [GLB](paitillaaltas.glb) · [Generator](paitillaaltas.py) · [Plan](paitillaaltas.plan.json) · [Sources](paitillaaltas.sources.json)

Start south of Bayshore and look up its bays. Then see the turquoise tower and its entrance, the curved towers from the bay side, the stepped front with its round bay, and Winston Churchill over its planted deck.

The inner sides that face other towers, several south and west faces and parts of the podiums appear in no photo and are plain. The lowest rows of one tower are hidden by trees and follow the storey spacing above. The west face of The Landmark is narrower in the photos than in the map data, which the model follows. Report corrections in [#1607](https://github.com/Rolilink/open-pty/issues/1607).

## Evidence and placement

The [register](paitillaaltas.sources.json) lists 10 OpenStreetMap features and 59 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from joint camera fits of street photos and one aerial photo. The photos informed original geometry. The export contains no source photos.

Local origin is 370 m east, -300 m south in project coordinates. Its vertical offset is 0.010 m. The highest vertex is 143.95 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-paitillaaltas), [Bayshore from the south](https://rolilink.github.io/open-pty/map/#street-centro-paitillaaltas), [the turquoise tower and its entrance](https://rolilink.github.io/open-pty/map/#street-centro-paitillaaltas-detail), [the curved towers from the bay side](https://rolilink.github.io/open-pty/map/#street-centro-paitillaaltascurvas), [the stepped front](https://rolilink.github.io/open-pty/map/#street-centro-paitillaaltasescalonado), [Winston Churchill](https://rolilink.github.io/open-pty/map/#street-centro-paitillaaltaschurchill).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/paitillaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py paitillaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only paitillaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
