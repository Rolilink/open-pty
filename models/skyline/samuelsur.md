# Obarrio · Avenida Samuel Lewis, lado sur

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](samuelsur.blend) · [GLB](samuelsur.glb) · [Generator](samuelsur.py) · [Plan](samuelsur.plan.json) · [Sources](samuelsur.sources.json)

Start below P.H. Omega for its folded mirror bands, the recessed slots and the boxes under its crown. Then see Torre Generali over its open parking decks, the rounded corner and terraces of AFRA, the folded glass and clay-coloured bands of Plaza Globus, and the western towers with the white prow-shaped podium.

Torre Generali stands on five mapped shop outlines that are one building, and its tower is up to 37 m wide in the photos. The front slab of the dark western tower stands 5.6 m from the mapped corner. One wing of Plaza Globus passes its outline by 9 m. The map draws a low building, w382498098, where the photos show open paving, so only its floor is built. The models follow the photos in these cases. The recess depth, pergola and plants of AFRA are estimates. The building on round columns keeps its mapped front, which the photos place about 2.7 m further back, and one view suggests its roof is 3 to 4 m higher. No photo shows most rear faces or the south side of Plaza Globus, so they are plain. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](samuelsur.sources.json) lists 17 OpenStreetMap features and 34 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from street photos with solved cameras. Omega is known within about 1 m, the dark tower within 2 m and the top of Torre Generali within 4 m. The photos informed original geometry. The export contains no source photos.

Local origin is -230 m east, -1620 m south in project coordinates. Its vertical offset is 13.200 m. The highest vertex is 138.80 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-samuelsur), [P.H. Omega](https://rolilink.github.io/open-pty/map/#street-centro-samuelsur), [Omega and Torre Generali](https://rolilink.github.io/open-pty/map/#street-centro-samuelsur-detail), [the Generali parking decks](https://rolilink.github.io/open-pty/map/#street-centro-samuelsurgenerali), [the corner of AFRA](https://rolilink.github.io/open-pty/map/#street-centro-samuelsurafra), [Plaza Globus](https://rolilink.github.io/open-pty/map/#street-centro-samuelsurglobus), [the western towers](https://rolilink.github.io/open-pty/map/#street-centro-samuelsuroeste), [the white podium](https://rolilink.github.io/open-pty/map/#street-centro-samuelsurpodio), [the building on round columns](https://rolilink.github.io/open-pty/map/#street-centro-samuelsurcolumnas).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/samuelsur.py
.venv-blender/bin/python -B scripts/check_blender.py samuelsur
.venv-blender/bin/python -B scripts/native_lod.py --only samuelsur
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
