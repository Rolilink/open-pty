# Calidonia · Asamblea Nacional y frentes de la plaza

[Issue #1603](https://github.com/Rolilink/open-pty/issues/1603) · [C1 walk](../../zones/panama-centro/C1/) · [Editable Blender scene](cincodemayofrentes.blend) · [GLB](cincodemayofrentes.glb) · [Generator](cincodemayofrentes.py) · [Plan](cincodemayofrentes.plan.json) · [Sources](cincodemayofrentes.sources.json)

See the National Assembly with its tower, session hall and annex, the Gandhi building, the round bank, the finned block and the Metro pavilion around Plaza 5 de Mayo.

The south, west and east faces of the main wing and its inner courts are plain because no photo shows them. The kiosk appears in one partly hidden photo. Roof equipment is modeled only where a photo shows it. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1603](https://github.com/Rolilink/open-pty/issues/1603).

## Evidence and placement

The [register](cincodemayofrentes.sources.json) lists 11 OpenStreetMap features and 43 Mapillary photos with dates, creators, links, terms and what each one shows. Part heights of the Assembly are mapped. Annex and Gandhi heights were solved from several photos and are good to about 0.4 m. The photos informed original geometry. The export contains no source photos.

Local origin is -2300 m east, 850 m south in project coordinates. Its vertical offset is 6.779 m. The highest vertex is 50.74 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C1-cincodemayofrentes), [the Assembly tower](https://rolilink.github.io/open-pty/map/#street-centro-cincodemayofrentes), [the Gandhi building](https://rolilink.github.io/open-pty/map/#street-centro-cincodemayofrentes-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/cincodemayofrentes.py
.venv-blender/bin/python -B scripts/check_blender.py cincodemayofrentes
.venv-blender/bin/python -B scripts/native_lod.py --only cincodemayofrentes
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
