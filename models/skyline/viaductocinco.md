# Calidonia · Viaducto sobre Plaza 5 de Mayo

[Issue #1603](https://github.com/Rolilink/open-pty/issues/1603) · [C1 walk](../../zones/panama-centro/C1/) · [Editable Blender scene](viaductocinco.blend) · [GLB](viaductocinco.glb) · [Generator](viaductocinco.py) · [Plan](viaductocinco.plan.json) · [Sources](viaductocinco.sources.json)

Walk under the viaduct at Plaza 5 de Mayo. Look for the two parallel decks, the beams and piers on the west side, the gap of light between the roadways, and the ramps that come down toward Avenida de los Mártires and Avenida Balboa.

Deck heights are estimates fitted to photos. Pier spacing away from the plaza is partly an estimate. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#1603](https://github.com/Rolilink/open-pty/issues/1603).

## Evidence and placement

The [register](viaductocinco.sources.json) lists 18 OpenStreetMap features and 30 Mapillary photos with dates, creators, links, terms and what each one shows. Deck outlines are mapped. Girders, piers, barriers, drains and lamps are read from street photos above and below the deck. Deck heights were checked against the Assembly annex. The photos informed original geometry. The export contains no source photos.

Local origin is -2290 m east, 860 m south in project coordinates. Its vertical offset is 1.543 m. The highest vertex is 30.89 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C1-viaductocinco), [the two decks](https://rolilink.github.io/open-pty/map/#street-centro-viaductocinco), [the beams and piers](https://rolilink.github.io/open-pty/map/#street-centro-viaductocinco-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py), [street_flora.py](../../scripts/street_flora.py), [street_furniture.py](../../scripts/street_furniture.py) and [street_section.py](../../scripts/street_section.py). Floor joints, grain, leaves and bark come from [street_finish.js](../../src/street_finish.js) in metres, without image textures. From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/viaductocinco.py
.venv-blender/bin/python -B scripts/check_blender.py viaductocinco
.venv-blender/bin/python -B scripts/native_lod.py --only viaductocinco
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
