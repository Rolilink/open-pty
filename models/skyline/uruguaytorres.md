# Bella Vista · Torres junto a Calle Uruguay

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](uruguaytorres.blend) · [GLB](uruguaytorres.glb) · [Generator](uruguaytorres.py) · [Plan](uruguaytorres.plan.json) · [Sources](uruguaytorres.sources.json)

See five high-rises beside Calle Uruguay: Waldorf Astoria with its mirror wall and brown pylons, P.H. Las Palmeras, the Twin Towers on one podium, Banistmo with its sunshade tiers, and Hotel Terranova.

Waldorf Astoria measures about 124 m, good to about 5 percent. Heights of Twin Towers and Terranova are good to about 10 percent. Their south faces and the west side of Las Palmeras are plain because no photo shows them. Three entrance canopies are cut back to stay off the sidewalk. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](uruguaytorres.sources.json) lists 5 OpenStreetMap features and 24 Mapillary photos with dates, creators, links, terms and what each one shows. Outlines and storey tags are mapped. Storeys were counted in photos where they can be seen. The photos informed original geometry. The export contains no source photos.

Local origin is -560 m east, -800 m south in project coordinates. Its vertical offset is 5.236 m. The highest vertex is 125.04 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-uruguaytorres), [the stacked balconies](https://rolilink.github.io/open-pty/map/#street-centro-uruguaytorres), [the twin towers](https://rolilink.github.io/open-pty/map/#street-centro-uruguaytorres-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/uruguaytorres.py
.venv-blender/bin/python -B scripts/check_blender.py uruguaytorres
.venv-blender/bin/python -B scripts/native_lod.py --only uruguaytorres
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
