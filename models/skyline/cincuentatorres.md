# Obarrio · Más torres de Calle 50

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cincuentatorres.blend) · [GLB](cincuentatorres.glb) · [Generator](cincuentatorres.py) · [Plan](cincuentatorres.plan.json) · [Sources](cincuentatorres.sources.json)

See four high-rises near Calle 50: the hotel with a black podium and a columned lobby, Galeria Uno with its stacked round balconies, the cream hotel with cornices and a gabled roof, and Torre VIP with its terracotta bands.

Heights are good to about 6 percent. Torre VIP may be up to 10 percent taller. The east face of Galeria Uno, the west end of the black-podium hotel and most of the base of Torre VIP are estimates. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](cincuentatorres.sources.json) lists 4 OpenStreetMap features and 24 Mapillary photos with dates, creators, links, terms and what each one shows. Window rows were counted in photos and compared with the storey tags. Galeria Uno shows 17 rows over a blank base against a tag of 22. The notes keep both. The photos informed original geometry. The export contains no source photos.

Local origin is -250 m east, -1290 m south in project coordinates. Its vertical offset is 9.527 m. The highest vertex is 149.77 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cincuentatorres), [the black podium](https://rolilink.github.io/open-pty/map/#street-centro-cincuentatorres), [Torre VIP](https://rolilink.github.io/open-pty/map/#street-centro-cincuentatorres-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cincuentatorres.py
.venv-blender/bin/python -B scripts/check_blender.py cincuentatorres
.venv-blender/bin/python -B scripts/native_lod.py --only cincuentatorres
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
