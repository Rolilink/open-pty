# Calidonia · Más frentes de Avenida Central

[Issue #1603](https://github.com/Rolilink/open-pty/issues/1603) · [C1 walk](../../zones/panama-centro/C1/) · [Editable Blender scene](calidonialocales.blend) · [GLB](calidonialocales.glb) · [Generator](calidonialocales.py) · [Plan](calidonialocales.plan.json) · [Sources](calidonialocales.sources.json)

See seventeen more fronts on Avenida Central and Plaza 5 de Mayo: the curved corner with a ribbed grey and red box, the hall with round grilles and silver columns, the yellow finned corner, the mustard fascia under blue balconies and the long arcade.

The ground floor of w385149611 is almost black in the photos. Three fronts appear only at the edge of a photo. Roofs, rears and party walls are estimates. Each building has one floor level, so uphill ends sit up to 0.9 m below the sidewalk. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1603](https://github.com/Rolilink/open-pty/issues/1603).

## Evidence and placement

The [register](calidonialocales.sources.json) lists 17 OpenStreetMap features and 33 Mapillary photos with dates, creators, links, terms and what each one shows. Outlines and storey tags are mapped. Bays, openings, heights and colours are read by eye from photos. The photos informed original geometry. The export contains no source photos.

Local origin is -2230 m east, 620 m south in project coordinates. Its vertical offset is 6.409 m. The highest vertex is 29.74 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C1-calidonialocales), [the blue balconies](https://rolilink.github.io/open-pty/map/#street-centro-calidonialocales), [the curved corner](https://rolilink.github.io/open-pty/map/#street-centro-calidonialocales-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/calidonialocales.py
.venv-blender/bin/python -B scripts/check_blender.py calidonialocales
.venv-blender/bin/python -B scripts/native_lod.py --only calidonialocales
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
