# Obarrio · Avenida Samuel Lewis, lado norte

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](samuelnorte.blend) · [GLB](samuelnorte.glb) · [Generator](samuelnorte.py) · [Plan](samuelnorte.plan.json) · [Sources](samuelnorte.sources.json)

Start below the Banco Aliado tower and look up at its mirror centre, the dark ladder strips and the crown that leans in to its peaks. Then see the stepped glass bays of Plaza 54, the folded glass front of Plaza Obarrio, the balconies of the cream Tesoros de Panamá block over its pub, the curved roof of Plaza Isora, and the striped columns of Joyería Mercurio.

Several fronts stand behind the mapped edge in the photos: the tower by 9 to 10 m, the cream block by 6 to 9 m and Cable & Wireless by about 2 m. The models follow the photos there. Floristería is mapped smaller than it looks and keeps the map size. Notaría Cuarta has one clear view. The storeys of the pale block behind Cable & Wireless cannot be counted. No photo shows most rear faces, so they are plain. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](samuelnorte.sources.json) lists 13 OpenStreetMap features and 37 Mapillary photos with dates, creators, links, terms and what each one shows. Heights come from street photos with solved cameras. The Banco Aliado tower is 126 m high with an error of 4 m, and the lower buildings have an error of about 1 to 1.6 m. The photos informed original geometry. The export contains no source photos.

Local origin is -240 m east, -1700 m south in project coordinates. Its vertical offset is 12.325 m. The highest vertex is 135.02 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-samuelnorte), [the Banco Aliado tower](https://rolilink.github.io/open-pty/map/#street-centro-samuelnorte), [Plaza 54](https://rolilink.github.io/open-pty/map/#street-centro-samuelnorte-detail), [Plaza Obarrio](https://rolilink.github.io/open-pty/map/#street-centro-samuelnorteobarrio), [Tesoros de Panamá](https://rolilink.github.io/open-pty/map/#street-centro-samuelnortetesoros), [the base of the tower](https://rolilink.github.io/open-pty/map/#street-centro-samuelnortebase), [Plaza Isora](https://rolilink.github.io/open-pty/map/#street-centro-samuelnorteisora), [Tempo Design](https://rolilink.github.io/open-pty/map/#street-centro-samuelnortetempo), [Joyería Mercurio](https://rolilink.github.io/open-pty/map/#street-centro-samuelnortemercurio).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_torres_plan.py --write
.venv-blender/bin/python -B models/skyline/samuelnorte.py
.venv-blender/bin/python -B scripts/check_blender.py samuelnorte
.venv-blender/bin/python -B scripts/native_lod.py --only samuelnorte
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
