# El Cangrejo · Torres

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cangrejotorres.blend) · [GLB](cangrejotorres.glb) · [Generator](cangrejotorres.py) · [Plan](cangrejotorres.plan.json) · [Sources](cangrejotorres.sources.json)

See eight residential towers in El Cangrejo: three Luxor shafts with waving balconies, Kubic with its orange rib, Cangrejo 507 with a lilac strip, Mandalay, Zaphiro and Park City.

Heights are good to 1 to 3 m where a roof is visible. Podiums, ground floors and recess depths are estimates in all eight. The north shaft of Kubic and most north and west sides are estimates. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](cangrejotorres.sources.json) lists 8 OpenStreetMap features and 21 Mapillary photos with dates, creators, links, terms and what each one shows. Storey tags are mapped. Luxor 300 shows 36 window rows above the podium, so the tag of 40 levels is too low. Zaphiro also fits more levels than its tag. The photos informed original geometry. The export contains no source photos.

Local origin is -690 m east, -2070 m south in project coordinates. Its vertical offset is 17.833 m. The highest vertex is 178.43 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cangrejotorres), [the waving balconies](https://rolilink.github.io/open-pty/map/#street-centro-cangrejotorres), [the lilac strip](https://rolilink.github.io/open-pty/map/#street-centro-cangrejotorres-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cangrejotorres.py
.venv-blender/bin/python -B scripts/check_blender.py cangrejotorres
.venv-blender/bin/python -B scripts/native_lod.py --only cangrejotorres
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
