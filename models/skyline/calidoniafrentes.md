# Calidonia · Frentes de Avenida Central

[Issue #1603](https://github.com/Rolilink/open-pty/issues/1603) · [C1 walk](../../zones/panama-centro/C1/) · [Editable Blender scene](calidoniafrentes.blend) · [GLB](calidoniafrentes.glb) · [Generator](calidoniafrentes.py) · [Plan](calidoniafrentes.plan.json) · [Sources](calidoniafrentes.sources.json)

See 28 fronts on Avenida Central: the gridded offices beside a red block, the leaning panels over the sidewalk, the slim tower with gilded screens, the balconies between concrete fins and the curved corner of dark glass.

Every roof is an estimate. Most rears and side walls are estimates. Storeys read from photos differ from the map tag in several buildings. A shop in an unmapped gap has a guessed depth. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1603](https://github.com/Rolilink/open-pty/issues/1603).

## Evidence and placement

The [register](calidoniafrentes.sources.json) lists 28 OpenStreetMap features and 51 Mapillary photos with dates, creators, links, terms and what each one shows. Outlines and storey tags are mapped. Bays, depths and colours are read by eye from photos. The photos informed original geometry. The export contains no source photos.

Local origin is -2210 m east, 490 m south in project coordinates. Its vertical offset is 9.905 m. The highest vertex is 28.51 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C1-calidoniafrentes), [the gridded offices](https://rolilink.github.io/open-pty/map/#street-centro-calidoniafrentes), [the gilded screens](https://rolilink.github.io/open-pty/map/#street-centro-calidoniafrentes-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/calidoniafrentes.py
.venv-blender/bin/python -B scripts/check_blender.py calidoniafrentes
.venv-blender/bin/python -B scripts/native_lod.py --only calidoniafrentes
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
