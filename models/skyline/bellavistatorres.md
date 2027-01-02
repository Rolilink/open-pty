# Bella Vista · Torres hacia Avenida Balboa

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](bellavistatorres.blend) · [GLB](bellavistatorres.glb) · [Generator](bellavistatorres.py) · [Plan](bellavistatorres.plan.json) · [Sources](bellavistatorres.sources.json)

See five high-rises toward Avenida Balboa: the bank tower of Ocean Business Plaza with its diagonal bars and sunshades, the stepped Balboa Tower, Pacific Park, Vista Tower and Vista del Este.

Heights are good to 4 to 6 percent. The storey height of Vista del Este is assumed. Vista Tower is seen only from the north-east, so its other sides repeat that pattern. Podiums of Balboa Tower and Vista Tower are largely plain. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](bellavistatorres.sources.json) lists 5 OpenStreetMap features and 22 Mapillary photos with dates, creators, links, terms and what each one shows. Storey tags are mapped. Cameras were fitted to mapped corners, and no survey height was available. The photos informed original geometry. The export contains no source photos.

Local origin is -600 m east, -750 m south in project coordinates. Its vertical offset is 5.140 m. The highest vertex is 127.93 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-bellavistatorres), [the stepped tower](https://rolilink.github.io/open-pty/map/#street-centro-bellavistatorres), [the blue diagonal](https://rolilink.github.io/open-pty/map/#street-centro-bellavistatorres-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/bellavistatorres.py
.venv-blender/bin/python -B scripts/check_blender.py bellavistatorres
.venv-blender/bin/python -B scripts/native_lod.py --only bellavistatorres
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
