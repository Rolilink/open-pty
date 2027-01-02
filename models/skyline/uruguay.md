# Bella Vista · Calle Uruguay

[Issue #655](https://github.com/Rolilink/open-pty/issues/655) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](uruguay.blend) · [GLB](uruguay.glb) · [Generator](uruguay.py) · [Plan](uruguay.plan.json) · [Sources](uruguay.sources.json)

Walk the one-way streets around Calle Uruguay. The junctions are dark setts flush with the sidewalk behind curved yellow lines. Light and dark pavers run across the walks in broad stripes. Look for the slot drain between the lane and the pale parking bay on Calle 49, the red and sage cabinets between heliconias on Calle 48, the whitewashed trees at the corner restaurant and the small square with lawns. The scene holds 124 trees, 152 round concrete bollards and 46 lights.

Centre lines, service entrances and building footprints are mapped. Street widths, stripe spacing, paver sizes, drains, tree positions, species and furniture are estimates. Outer blocks have few photos and repeat the section seen near the junctions. The pale triangles inlaid in one stretch of sidewalk, visible in a 2026 night photo, are not modeled. Vehicles seen in the photos are left out. Report corrections in [#655](https://github.com/Rolilink/open-pty/issues/655).

## Evidence and placement

The [register](uruguay.sources.json) lists 5 OpenStreetMap features and 38 Mapillary photos with dates, creators, links, terms and what each one shows. Most photos are from January 2024, with a few night frames from 2026. The photos informed original geometry. The export contains no source photos.

Local origin is -600 m east, -850 m south in project coordinates. Its vertical offset is 5.650 m. The highest vertex is 17.54 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-uruguay), [the Calle 48 crossing](https://rolilink.github.io/open-pty/map/#street-centro-uruguay), [the cabinets and heliconias](https://rolilink.github.io/open-pty/map/#street-centro-uruguay-detail), [the shared roadway](https://rolilink.github.io/open-pty/map/#street-centro-uruguaynorte), [the small square](https://rolilink.github.io/open-pty/map/#street-centro-uruguayplaza), [the slot drain on Calle 49](https://rolilink.github.io/open-pty/map/#street-centro-uruguaydesague), [the fenced lawn on Calle 47](https://rolilink.github.io/open-pty/map/#street-centro-uruguayjardin).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/uruguay.py
.venv-blender/bin/python -B scripts/check_blender.py uruguay
.venv-blender/bin/python -B scripts/native_lod.py --only uruguay
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
