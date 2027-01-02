# Punta Paitilla · Torres de la bahía

[Issue #1607](https://github.com/Rolilink/open-pty/issues/1607) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](paitillasur.blend) · [GLB](paitillasur.glb) · [Generator](paitillasur.py) · [Plan](paitillasur.plan.json) · [Sources](paitillasur.sources.json)

Start on Calle Roberto Lewis for the curved car park of Crillón between Regent and Maresias. Then see the white tower beside Mediterrané, and the two round towers with the scalloped crown of Plaza Paitilla Inn.

Two heights are uncertain. Regent is 93 m here, and one photo suggests about 100 m. Maresias is 88 m here, while street photos suggest about 80 m. The east wall of Regent, the west half of the round apartment tower, the south-west side of Plaza Paitilla Inn, the backs of Mediterrané and the north and west of the white tower are plain. Passage and terrace depths are estimates. Report corrections in [#1607](https://github.com/Rolilink/open-pty/issues/1607).

## Evidence and placement

The [register](paitillasur.sources.json) lists 7 OpenStreetMap features and 19 Mapillary photos with dates, creators, links, terms and what each one shows. Towers stand on their mapped outlines. No outline has a mapped height, so heights come from storey counts and sight lines in street photos. The photos informed original geometry. The export contains no source photos.

Local origin is 340 m east, -230 m south in project coordinates. Its vertical offset is -0.400 m. The highest vertex is 99.50 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-paitillasur), [the white tower and Mediterrané](https://rolilink.github.io/open-pty/map/#street-centro-paitillasur), [Plaza Paitilla Inn](https://rolilink.github.io/open-pty/map/#street-centro-paitillasur-detail), [Calle Roberto Lewis](https://rolilink.github.io/open-pty/map/#street-centro-paitillasurlewis), [the two round towers](https://rolilink.github.io/open-pty/map/#street-centro-paitillasurredondas), [Regent, Crillón and Maresias](https://rolilink.github.io/open-pty/map/#street-centro-paitillasurcrillon).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/paitillasur.py
.venv-blender/bin/python -B scripts/check_blender.py paitillasur
.venv-blender/bin/python -B scripts/native_lod.py --only paitillasur
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
