# Obarrio · Frentes de Calle 50

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cincuentaeste.blend) · [GLB](cincuentaeste.glb) · [Generator](cincuentaeste.py) · [Plan](cincuentaeste.plan.json) · [Sources](cincuentaeste.sources.json)

See nineteen buildings on Calle 50. Look for the glass tower over a podium with a tall arched window, the tower of white piers, the grey box with fins, the ochre house with a tiled roof, the lavender offices, the balcony tower with a pierced spine, the low row under a green edge and the podium of folded fins.

Heights are estimates: w383709058 is uncertain by about 8 m. North faces and rear walls that no photo shows are plain. The order of the folded fins is approximate. No photo shows a roof from above. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](cincuentaeste.sources.json) lists 19 OpenStreetMap features and 46 Mapillary photos with dates, creators, links, terms and what each one shows. The shaft outline and storey tags of w383679712 are mapped. Recorded camera positions are off by several metres in places, so views were fitted to mapped corners. The photos informed original geometry. The export contains no source photos.

Local origin is -150 m east, -1300 m south in project coordinates. Its vertical offset is 9.708 m. The highest vertex is 91.91 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cincuentaeste), [the arched window](https://rolilink.github.io/open-pty/map/#street-centro-cincuentaeste), [the tower of white piers](https://rolilink.github.io/open-pty/map/#street-centro-cincuentaeste-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cincuentaeste.py
.venv-blender/bin/python -B scripts/check_blender.py cincuentaeste
.venv-blender/bin/python -B scripts/native_lod.py --only cincuentaeste
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
