# Bella Vista · Avenida Federico Boyd

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](federicoboyd.blend) · [GLB](federicoboyd.glb) · [Generator](federicoboyd.py) · [Plan](federicoboyd.plan.json) · [Sources](federicoboyd.sources.json)

Start at Avenida Balboa beside Parque Urracá and walk north on the east side. Pass the blue wall at Calle 48, the long stone retaining wall after Calle 49 and the red brick court. Cross Calle 50 at the bust, follow the trees to Calle 52, and end at the obelisk by Vía España.

Some street works were open when the photos were taken, so the finished curbs and the brick strip by the retaining wall are estimates. The retaining wall stands 1.5 to 2.5 m west of its mapped place. Two houses and a podium look 6 to 10 m off their outlines in the photos, and the model follows the map. Stones in the walls are larger than the real ones. A dark board near Vía España is left out because its position could not be measured. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](federicoboyd.sources.json) lists 8 OpenStreetMap features and 41 Mapillary photos with dates, creators, links, terms and what each one shows. Positions come from 41 panoramas with solved cameras, with an error of about 2 m along the street and 0.5 m across. Heights, crowns and crack shapes are estimates. The photos informed original geometry. The export contains no source photos.

Local origin is -800 m east, -930 m south in project coordinates. Its vertical offset is 5.770 m. The highest vertex is 30.10 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-federicoboyd), [the black stone wall and railings by Calle 49](https://rolilink.github.io/open-pty/map/#street-centro-federicoboyd), [the red brick court](https://rolilink.github.io/open-pty/map/#street-centro-federicoboyd-detail), [the crossing by Avenida Balboa](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydbalboa), [the blue wall](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydazul), [the bust at Calle 50](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydbusto), [the sidewalk to Calle 51](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydcalle51), [the stone wall and trees](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydarboles), [the obelisk by Vía España](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydobelisco), [the stone retaining wall](https://rolilink.github.io/open-pty/map/#street-centro-federicoboydmuro).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/federicoboyd.py
.venv-blender/bin/python -B scripts/check_blender.py federicoboyd
.venv-blender/bin/python -B scripts/native_lod.py --only federicoboyd
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
