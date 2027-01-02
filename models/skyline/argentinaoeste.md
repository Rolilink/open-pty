# El Cangrejo · Avenida Argentina, tramo oeste

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](argentinaoeste.blend) · [GLB](argentinaoeste.glb) · [Generator](argentinaoeste.py) · [Plan](argentinaoeste.plan.json) · [Sources](argentinaoeste.sources.json)

Start at the striped crossing of Calle Motta. Follow the median past the garden path, the lilies and the stone bollards, and compare the block and slab sidewalks. Then see the striped crossing of Calle 49B Oeste, the median by the hotel, and the royal palms near Avenida Manuel Espinosa Batista.

West of Avenida 49A the only close photos are from 2015. That part is simpler, its positions have an error of about 3 m, and its dark asphalt may have changed since. Photos and the map disagree on two median turnings by 7 and 18 m, and the model follows the photos. Some building fronts on the south side stand 3 to 4 m behind their outlines. Floor under parked cars, a stretch of sidewalk with works in 2024, and one light pole near the filling station are not shown in detail. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](argentinaoeste.sources.json) lists 4 OpenStreetMap features and 54 Mapillary photos with dates, creators, links, terms and what each one shows. Positions up to station 400 come from panoramas of 2024 with solved cameras, with an error of about 1.5 m. Heights and crowns are estimates. The photos informed original geometry. The export contains no source photos.

Local origin is -1110 m east, -1990 m south in project coordinates. Its vertical offset is 27.731 m. The highest vertex is 25.03 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-argentinaoeste), [the crossing of Calle Motta](https://rolilink.github.io/open-pty/map/#street-centro-argentinaoeste), [the path and garden of the median](https://rolilink.github.io/open-pty/map/#street-centro-argentinaoeste-detail), [bollards and block sidewalks](https://rolilink.github.io/open-pty/map/#street-centro-argentinaoestebolardos), [the stripes of Calle 49B Oeste](https://rolilink.github.io/open-pty/map/#street-centro-argentinaoestefranjas), [the median by the hotel](https://rolilink.github.io/open-pty/map/#street-centro-argentinaoestemediana), [the royal palms](https://rolilink.github.io/open-pty/map/#street-centro-argentinaoestepalmas).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/argentinaoeste.py
.venv-blender/bin/python -B scripts/check_blender.py argentinaoeste
.venv-blender/bin/python -B scripts/native_lod.py --only argentinaoeste
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
