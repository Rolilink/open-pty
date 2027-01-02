# Calidonia · Avenida Central

[Issue #1603](https://github.com/Rolilink/open-pty/issues/1603) · [C1 walk](../../zones/panama-centro/C1/) · [Editable Blender scene](calidoniacentral.blend) · [GLB](calidoniacentral.glb) · [Generator](calidoniacentral.py) · [Plan](calidoniacentral.plan.json) · [Sources](calidoniacentral.sources.json)

Walk Avenida Central through Calidonia. Look for the raised sidewalk with a railing, the checkered tiles and parasols, the market stalls, the worn crossings, the flower buckets and the coloured fence by the market.

Stall positions change from day to day; the scene shows a typical arrangement. Sidewalk levels between photographed points are estimates. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1603](https://github.com/Rolilink/open-pty/issues/1603).

## Evidence and placement

The [register](calidoniacentral.sources.json) lists 3 OpenStreetMap features and 41 Mapillary photos with dates, creators, links, terms and what each one shows. The carriageway is mapped. Paving, kerbs, stalls, planting and poles are read from street photos. Recorded camera positions are off by several metres in places, so views were fitted to mapped corners. The photos informed original geometry. The export contains no source photos.

Local origin is -2210 m east, 490 m south in project coordinates. Its vertical offset is 9.072 m. The highest vertex is 14.71 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C1-calidoniacentral), [the raised sidewalk](https://rolilink.github.io/open-pty/map/#street-centro-calidoniacentral), [the checkered tiles](https://rolilink.github.io/open-pty/map/#street-centro-calidoniacentral-detail), [the coloured fence](https://rolilink.github.io/open-pty/map/#street-centro-calidoniacentralcerca).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/calidoniacentral.py
.venv-blender/bin/python -B scripts/check_blender.py calidoniacentral
.venv-blender/bin/python -B scripts/native_lod.py --only calidoniacentral
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
