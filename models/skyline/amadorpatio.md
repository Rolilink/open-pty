# Amador · Estacionamiento y pabellón provisional

[Issue #1238](https://github.com/Rolilink/open-pty/issues/1238) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](amadorpatio.blend) · [GLB](amadorpatio.glb) · [Generator](amadorpatio.py) · [Sources](amadorpatio.sources.json)

## Five buildings to verify under the trees

**Quick pass.** [Follow-up #1577](https://github.com/Rolilink/open-pty/issues/1577) tracks every footprint. The photos establish dense vegetation and the setting. They give little direct evidence for these buildings. Keep unconfirmed entries provisional.

- w580974586 surrounds parking node n11146516105. The open canopy, columns, painted bays, aisle and vehicles illustrate a possible layout. The node alone cannot establish roof type or public access. The canopy stops about 13.5 m short of the modeled Transversal F road edge. No connecting driveway has been assumed.
- w580974587, w580974588 and w580974589 are distinct outlines marked abandoned in the extract. They use gabled, lean-to and hipped roofs. See the [north gable](https://rolilink.github.io/open-pty/map/#street-amador-galera-norte) from the adjacent road. The roof profiles, aging, boarded openings and current condition need direct confirmation.
- w1313553719 sits beside the garden paths w1313553717 and w1313553718. Check both sides of the pavilion. The doors and threshold joins are estimated. The route beyond w1313553718 remains unverified.

This scene uses the [commercial strip plan](amadorpaseo.plan.json). Walk past each tree screen before evaluating the roof. Preserve tree cover when choosing a more informative camera.

## Evidence and placement

The [register](amadorpatio.sources.json) names the OpenStreetMap features and credits 10 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -2830 m east, 4050 m south in project coordinates. Its vertical offset is 1.30581 m. The highest vertex is 19.33 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-amadorpatio), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-estacionar) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-estacionar-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 scripts/amadorpaseo_plan.py --pbf .cache/panama-latest.osm.pbf --write
.venv-blender/bin/python -B models/skyline/amadorpatio.py
.venv-blender/bin/python -B scripts/check_blender.py amadorpatio
.venv-blender/bin/python -B scripts/native_lod.py --only amadorpatio
node scripts/check_sources.mjs
node --test scripts/amador_walk.test.js
```

Update the [contributor record](../../credits/changes/amador-patio.json) through the [credit workflow](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
