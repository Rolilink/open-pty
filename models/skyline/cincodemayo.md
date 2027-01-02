# Calidonia · Plaza 5 de Mayo

[Issue #1603](https://github.com/Rolilink/open-pty/issues/1603) · [C1 walk](../../zones/panama-centro/C1/) · [Editable Blender scene](cincodemayo.blend) · [GLB](cincodemayo.glb) · [Generator](cincodemayo.py) · [Plan](cincodemayo.plan.json) · [Sources](cincodemayo.sources.json)

Walk around Plaza 5 de Mayo. Look for the stained retaining wall, the relief panels and the monolith under the trees, the stalls by the viaduct, the traffic island below it, and the yard of the National Assembly with its parking bays and low walls.

Planting inside the plaza and the layout of the Assembly yard away from its edge are partly estimates. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1603](https://github.com/Rolilink/open-pty/issues/1603).

## Evidence and placement

The [register](cincodemayo.sources.json) lists 23 OpenStreetMap features and 27 Mapillary photos with dates, creators, links, terms and what each one shows. Streets and the plaza outline are mapped. Walls, paving, steps, trees and furniture are read from street photos. Recorded camera positions are off by several metres in places, so views were fitted to mapped corners. The photos informed original geometry. The export contains no source photos.

Local origin is -2290 m east, 860 m south in project coordinates. Its vertical offset is 6.391 m. The highest vertex is 25.77 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C1-cincodemayo), [the wall and trees](https://rolilink.github.io/open-pty/map/#street-centro-cincodemayo), [the reliefs](https://rolilink.github.io/open-pty/map/#street-centro-cincodemayo-detail), [the Assembly yard](https://rolilink.github.io/open-pty/map/#street-centro-cincodemayoasamblea).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cincodemayo.py
.venv-blender/bin/python -B scripts/check_blender.py cincodemayo
.venv-blender/bin/python -B scripts/native_lod.py --only cincodemayo
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
