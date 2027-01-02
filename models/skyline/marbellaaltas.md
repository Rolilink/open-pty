# Marbella · Ultramar, Solimar, Alfil, Royal Center y Vista Bella

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](marbellaaltas.blend) · [GLB](marbellaaltas.glb) · [Generator](marbellaaltas.py) · [Plan](marbellaaltas.plan.json) · [Sources](marbellaaltas.sources.json)

Start below Ultramar Plaza and look up its two staggered balcony bays. Then see the twin towers of Royal Center over their low complex with the gate booth, Solimar, the white balustrades of Alfil, and Vista Bella Plaza over its parking podium.

The map has no outline for the parking podium of Vista Bella Plaza, and its tower passes the mapped outline by up to 6 m, so both are estimates. Its south-west widths are estimates too. No photo shows the back of Ultramar Plaza, the west side of Solimar, the north side of Alfil or the south and west sides of Royal Center. Those faces are plain. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](marbellaaltas.sources.json) lists 5 OpenStreetMap features and 22 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from camera fits of street photos, with an error of about 1 m. Photos of Vista Bella Plaza disagree, and its roof has an error of 3 m. The photos informed original geometry. The export contains no source photos.

Local origin is 0 m east, -860 m south in project coordinates. Its vertical offset is 3.855 m. The highest vertex is 66.04 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-marbellaaltas), [Ultramar Plaza](https://rolilink.github.io/open-pty/map/#street-centro-marbellaaltas), [Royal Center](https://rolilink.github.io/open-pty/map/#street-centro-marbellaaltas-detail), [Solimar](https://rolilink.github.io/open-pty/map/#street-centro-marbellaaltassolimar), [Alfil](https://rolilink.github.io/open-pty/map/#street-centro-marbellaaltasalfil), [Vista Bella Plaza](https://rolilink.github.io/open-pty/map/#street-centro-marbellaaltasvista).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/marbellaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py marbellaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only marbellaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
