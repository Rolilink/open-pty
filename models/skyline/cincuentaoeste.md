# Bella Vista · Torres de Calle 50

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cincuentaoeste.blend) · [GLB](cincuentaoeste.glb) · [Generator](cincuentaoeste.py) · [Plan](cincuentaoeste.plan.json) · [Sources](cincuentaoeste.sources.json)

See three of the tallest towers on Calle 50: the faceted tower with a gold seam, the dark tower with an open slot and louvered prow, and the blue tower with rounded bands.

The crown of w383646839 (213 m) and the roofs of w336197245 (209 m, sail 231 m) are measured in photos, good to about 5 percent. The north-west face of w336197244 and the rear podium sides of w336197245 are plain because no photo shows them. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](cincuentaoeste.sources.json) lists 3 OpenStreetMap features and 18 Mapillary photos with dates, creators, links, terms and what each one shows. Shaft outlines, storey tags and one 122 m height tag are mapped. Heights were read by sight lines from photos on several sides. The photos informed original geometry. The export contains no source photos.

Local origin is -450 m east, -1100 m south in project coordinates. Its vertical offset is 7.027 m. The highest vertex is 235.15 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cincuentaoeste), [the gold seam](https://rolilink.github.io/open-pty/map/#street-centro-cincuentaoeste), [the rounded bands](https://rolilink.github.io/open-pty/map/#street-centro-cincuentaoeste-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cincuentaoeste.py
.venv-blender/bin/python -B scripts/check_blender.py cincuentaoeste
.venv-blender/bin/python -B scripts/native_lod.py --only cincuentaoeste
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
