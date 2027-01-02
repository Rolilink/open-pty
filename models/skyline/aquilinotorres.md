# Bella Vista · Torres de Aquilino y The Seawaves

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](aquilinotorres.blend) · [GLB](aquilinotorres.glb) · [Generator](aquilinotorres.py) · [Plan](aquilinotorres.plan.json) · [Sources](aquilinotorres.sources.json)

Start on Calle 47 near Avenida Balboa for the blue glass of Torre Banco General, the turquoise podium of Coral Reef and the tall white tower beside it. Then see Condominio Marbella, the teal and sand steps of Marinn Place, the green lattice of the Hyatt entrance and the blue loops on The Seawaves.

No photo shows the south and east of the Torre Banco General podium, the north and east of the Coral Reef podium, the base of the white tower, the lowest 15 m of Marinn Place, the south-east end and base of the Hyatt, or the south and west of The Seawaves podium. Those parts are plain. Window rows repeat on half of the south-west front of the Hyatt. Its second wing is outside this scene. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](aquilinotorres.sources.json) lists 10 OpenStreetMap features and 55 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from sight lines in one to four photos per tower, with an error of about 5 percent. The Seawaves shows 45 levels in the photos and 42 in the map data. The photos informed original geometry. The export contains no source photos.

Local origin is -330 m east, -980 m south in project coordinates. Its vertical offset is 7.030 m. The highest vertex is 151.58 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-aquilinotorres), [Torre Banco General and Coral Reef](https://rolilink.github.io/open-pty/map/#street-centro-aquilinotorres), [The Seawaves](https://rolilink.github.io/open-pty/map/#street-centro-aquilinotorres-detail), [Marinn Place](https://rolilink.github.io/open-pty/map/#street-centro-aquilinotorresmarinn), [the Hyatt](https://rolilink.github.io/open-pty/map/#street-centro-aquilinotorreshyatt).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/aquilinotorres.py
.venv-blender/bin/python -B scripts/check_blender.py aquilinotorres
.venv-blender/bin/python -B scripts/native_lod.py --only aquilinotorres
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
