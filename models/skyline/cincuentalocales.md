# Bella Vista · Locales de Calle 50

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cincuentalocales.blend) · [GLB](cincuentalocales.glb) · [Generator](cincuentalocales.py) · [Plan](cincuentalocales.plan.json) · [Sources](cincuentalocales.sources.json)

See eight smaller buildings between the towers of Calle 50, among them the green glass offices, the house with curved steps and an arched niche, and the long low bank.

Heights are good to about 10 percent. Most sides, rears and roofs are plain because no photo shows them. The mapped outline of w383673787 looks slightly larger than in the photos. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](cincuentalocales.sources.json) lists 8 OpenStreetMap features and 20 Mapillary photos with dates, creators, links, terms and what each one shows. Outlines and two storey tags are mapped. Recorded camera positions are off by several metres in places, so views were fitted to mapped corners. The photos informed original geometry. The export contains no source photos.

Local origin is -480 m east, -1050 m south in project coordinates. Its vertical offset is 7.209 m. The highest vertex is 32.85 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cincuentalocales), [Calle 50 toward the west](https://rolilink.github.io/open-pty/map/#street-centro-cincuentalocales), [the corner of towers](https://rolilink.github.io/open-pty/map/#street-centro-cincuentalocales-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cincuentalocales.py
.venv-blender/bin/python -B scripts/check_blender.py cincuentalocales
.venv-blender/bin/python -B scripts/native_lod.py --only cincuentalocales
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
