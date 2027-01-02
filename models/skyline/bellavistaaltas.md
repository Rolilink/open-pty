# Bella Vista · Torres del oeste

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](bellavistaaltas.blend) · [GLB](bellavistaaltas.glb) · [Generator](bellavistaaltas.py) · [Plan](bellavistaaltas.plan.json) · [Sources](bellavistaaltas.sources.json)

Start at Signature Point, then look up at Creta Palace and its deep bow with El Alcázar beside it. See the louvered podium of Azurre 42, Altamira Residences and the two towers of Bella Vista Gardens.

The bases of Creta Palace, El Alcázar and Torre Imperial are behind trees in every photo and are plain. So are the back of Signature Point, the west side of Altamira, the rear of Bella Vista Gardens and two sides of Panorama. Torre Imperial's roof is uncertain: 118 m above the ground is used, and the readings run from about 110 to 127 m. Recess depths and rails are estimates. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](bellavistaaltas.sources.json) lists 9 OpenStreetMap features and 43 Mapillary photos with dates, creators, links, terms and what each one shows. Tower outlines follow the mapped parts. Azurre 42 has a mapped height. The other heights come from sight lines in street photos, with about 4 percent error. The photos informed original geometry. The export contains no source photos.

Local origin is -1230 m east, -980 m south in project coordinates. Its vertical offset is 14.358 m. The highest vertex is 157.34 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-bellavistaaltas), [Signature Point](https://rolilink.github.io/open-pty/map/#street-centro-bellavistaaltas), [Creta Palace and El Alcázar](https://rolilink.github.io/open-pty/map/#street-centro-bellavistaaltas-detail), [PH Azurre 42](https://rolilink.github.io/open-pty/map/#street-centro-bellavistaaltasazurre), [Altamira Residences](https://rolilink.github.io/open-pty/map/#street-centro-bellavistaaltasaltamira), [Bella Vista Gardens](https://rolilink.github.io/open-pty/map/#street-centro-bellavistaaltasgardens).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/bellavistaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py bellavistaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only bellavistaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
