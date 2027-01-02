# El Cangrejo · Torres del oeste

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](cangrejooeste.blend) · [GLB](cangrejooeste.glb) · [Generator](cangrejooeste.py) · [Plan](cangrejooeste.plan.json) · [Sources](cangrejooeste.sources.json)

Start on Vía Argentina below Van Gogh and its louvred parking decks. Then see Miró and Vitro Loft together, the curved podium of Del Caribe, the brown and grey corner of San Marino, and Solaris with its ochre stripe.

Backs and sides that face other buildings appear in no photo and are plain, as is the podium of Velure. Miró looks about 25 m wide in a photo and 36 m in the map data, Velure 27 and 35 m, and Solaris 27 and 31.5 m. The models follow the map, and these widths need a check. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](cangrejooeste.sources.json) lists 8 OpenStreetMap features and 28 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from storey counts and sight lines in street photos. The soffit of San Marino has an error of about 1 m. The photos informed original geometry. The export contains no source photos.

Local origin is -1060 m east, -1710 m south in project coordinates. Its vertical offset is 24.322 m. The highest vertex is 110.58 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-cangrejooeste), [Van Gogh](https://rolilink.github.io/open-pty/map/#street-centro-cangrejooeste), [Miró and Vitro Loft](https://rolilink.github.io/open-pty/map/#street-centro-cangrejooeste-detail), [Del Caribe](https://rolilink.github.io/open-pty/map/#street-centro-cangrejooestecaribe), [Solaris](https://rolilink.github.io/open-pty/map/#street-centro-cangrejooestesolaris).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/cangrejooeste.py
.venv-blender/bin/python -B scripts/check_blender.py cangrejooeste
.venv-blender/bin/python -B scripts/native_lod.py --only cangrejooeste
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
