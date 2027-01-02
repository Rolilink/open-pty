# Punta Paitilla · Calles Winston Churchill y Roberto Lewis

[Issue #1607](https://github.com/Rolilink/open-pty/issues/1607) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](paitillacalles.blend) · [GLB](paitillacalles.glb) · [Generator](paitillacalles.py) · [Plan](paitillacalles.plan.json) · [Sources](paitillacalles.sources.json)

Start at the round entrance on Calle Winston Churchill, with its low steps, planters and yellow curb. Then see the palms of the loop, the white planter with its sidewalks, the grey fence, and the climb of Calle Roberto Lewis.

Photos and building outlines disagree by up to 15 m around the loop, and the real corner with Avenida Italia stands about 10 m from its mapped place. Curbs keep their measured distance from each other. On the lower part of Calle Roberto Lewis the features are right in kind and order, not in exact place. Steps, a kiosk and a garage mouth are left out where one outline stands 6 m from the centre line. Sidewalks hidden by parked cars are estimates. Report corrections in [#1607](https://github.com/Rolilink/open-pty/issues/1607).

## Evidence and placement

The [register](paitillacalles.sources.json) lists 5 OpenStreetMap features and 48 Mapillary photos with dates, creators, links, terms and what each one shows. Positions come from a chain of 30 panoramas of 2024, and every pole and wire was seen in a photo. Calle Roberto Lewis relies on flat photos. The photos informed original geometry. The export contains no source photos.

Local origin is 430 m east, -240 m south in project coordinates. Its vertical offset is -0.100 m. The highest vertex is 32.81 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-paitillacalles), [the round entrance](https://rolilink.github.io/open-pty/map/#street-centro-paitillacalles), [the palms of Calle Winston Churchill](https://rolilink.github.io/open-pty/map/#street-centro-paitillacalles-detail), [the white planter](https://rolilink.github.io/open-pty/map/#street-centro-paitillacallesjardinera), [the grey fence](https://rolilink.github.io/open-pty/map/#street-centro-paitillacallesvalla), [the climb of Calle Roberto Lewis](https://rolilink.github.io/open-pty/map/#street-centro-paitillacalleslewis).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/paitillacalles.py
.venv-blender/bin/python -B scripts/check_blender.py paitillacalles
.venv-blender/bin/python -B scripts/native_lod.py --only paitillacalles
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
