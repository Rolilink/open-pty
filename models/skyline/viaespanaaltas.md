# Vía España · Metropolis, Centrum, Hilton y Molon

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](viaespanaaltas.blend) · [GLB](viaespanaaltas.glb) · [Generator](viaespanaaltas.py) · [Plan](viaespanaaltas.plan.json) · [Sources](viaespanaaltas.sources.json)

Start north of Metropolis and Centrum and compare the banded tower with the white and blue one. Then see the grey glass front of Centrum, the ribbed deck of Metropolis, Hilton Garden Inn with its porch and garden, and the blue glass of Molon Tower.

No photo shows the south sides of Metropolis, the east side of the hotel or the low outer strip of Molon Tower. Those parts are plain. The garden of the hotel passes its outline by up to 8 m and keeps the mapped driveway free. Molon Tower shows about 16 storeys in photos and has 14 in the map data. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](viaespanaaltas.sources.json) lists 4 OpenStreetMap features and 20 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from joint camera fits of street photos, with an error of 2 to 3 m. The photos informed original geometry. The export contains no source photos.

Local origin is -950 m east, -1420 m south in project coordinates. Its vertical offset is 14.910 m. The highest vertex is 76.49 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-viaespanaaltas), [Metropolis and Centrum](https://rolilink.github.io/open-pty/map/#street-centro-viaespanaaltas), [the front of Centrum](https://rolilink.github.io/open-pty/map/#street-centro-viaespanaaltas-detail), [Hilton Garden Inn](https://rolilink.github.io/open-pty/map/#street-centro-viaespanaaltashotel), [the porch and garden of the hotel](https://rolilink.github.io/open-pty/map/#street-centro-viaespanaaltasporche), [Molon Tower](https://rolilink.github.io/open-pty/map/#street-centro-viaespanaaltasmolon).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/viaespanaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py viaespanaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only viaespanaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
