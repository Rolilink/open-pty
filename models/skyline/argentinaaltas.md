# El Cangrejo · Torres de Avenida Argentina

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](argentinaaltas.blend) · [GLB](argentinaaltas.glb) · [Generator](argentinaaltas.py) · [Plan](argentinaaltas.plan.json) · [Sources](argentinaaltas.sources.json)

Start below Edificio Vía Argentina and look up its deep balconies to the rooftop pergola. At Calle 49B Oeste, see the corner balconies of Edificio 71 and the glass-cornered tower behind it. Then see the concave balconies of Dali beside Atrium, and the blue glass bays of Vita Bella.

No photo shows the east sides of Dali and Vita Bella, most of the south side of Dali, the back of Edificio Vía Argentina or the south and east sides of Edificio 71. Those parts are plain. The base of Vita Bella is an estimate. The north wall of Dali reads 18.2 m wide in photos and 15.7 m in the map data, and the model follows the map. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](argentinaaltas.sources.json) lists 6 OpenStreetMap features and 29 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from camera fits of street photos, with an error of about 2 m, and 0.5 m for Edificio 71. The photos informed original geometry. The export contains no source photos.

Local origin is -1130 m east, -2010 m south in project coordinates. Its vertical offset is 25.924 m. The highest vertex is 69.08 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-argentinaaltas), [Edificio Vía Argentina](https://rolilink.github.io/open-pty/map/#street-centro-argentinaaltas), [Edificio 71 and the glass-cornered tower](https://rolilink.github.io/open-pty/map/#street-centro-argentinaaltas-detail), [Dali and Atrium](https://rolilink.github.io/open-pty/map/#street-centro-argentinaaltasdali), [Vita Bella](https://rolilink.github.io/open-pty/map/#street-centro-argentinaaltasvita), [Atrium from the south](https://rolilink.github.io/open-pty/map/#street-centro-argentinaaltasatrium).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/argentinaaltas.py
.venv-blender/bin/python -B scripts/check_blender.py argentinaaltas
.venv-blender/bin/python -B scripts/native_lod.py --only argentinaaltas
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
