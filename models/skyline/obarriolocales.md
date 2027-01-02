# Obarrio · Soho Mall y Calle 50

[Issue #1604](https://github.com/Rolilink/open-pty/issues/1604) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](obarriolocales.blend) · [GLB](obarriolocales.glb) · [Generator](obarriolocales.py) · [Plan](obarriolocales.plan.json) · [Sources](obarriolocales.sources.json)

Start at the main entrance of the Soho mall: three flights of stairs, a broad dark canopy, a pergola and the brown woven wall. Look right for the long planted slab on slanted legs, and left for the bank corner with its painted glass. Walk around to Calle 54 Este for the violet glass corner. On Calle 50, look for the blue office block, the showroom and the long shop with a glass entrance.

Tower tops are estimates: 225 m for the bank tower, give or take 15 m, and 155 m and 125 m for the two others, give or take 12 m. The map has no shaft outlines, so all three shafts are fitted from photos. The roof step between the two halves of the mall is known to about 3 m. The east side has the weakest match. The terrain falls about 2.5 m along the north sidewalk, where photos show it level. Roofs and walls that no photo shows are estimates. Vehicles, people and seasonal decoration are left out. Signs are blank panels. Report corrections in [#1604](https://github.com/Rolilink/open-pty/issues/1604).

## Evidence and placement

The [register](obarriolocales.sources.json) lists 6 OpenStreetMap features and 78 Mapillary photos with dates, creators, links, terms and what each one shows. The mapped mall outline stops about 15 m short of Calle 54 Este. Photos from more than ten positions show one continuous wall, so the north-west corner stands at the photographed place, give or take 2 m. F&F Tower, mapped at 243 m, served as the ruler for the bank tower. Three Wikimedia Commons photos show the tower sides and crown. The photos informed original geometry. The export contains no source photos.

Local origin is -120 m east, -1290 m south in project coordinates. Its vertical offset is 9.305 m. The highest vertex is 227.22 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the blue block](https://rolilink.github.io/open-pty/map/#street-centro-obarriolocalescalle), [the overview](https://rolilink.github.io/open-pty/map/#C2-obarriolocales), [the main entrance](https://rolilink.github.io/open-pty/map/#street-centro-obarriolocales), [the terraces](https://rolilink.github.io/open-pty/map/#street-centro-obarriolocales-detail), [the bank corner](https://rolilink.github.io/open-pty/map/#street-centro-obarriolocalesbanco), [the violet corner](https://rolilink.github.io/open-pty/map/#street-centro-obarriolocalesesquina).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/obarriolocales.py
.venv-blender/bin/python -B scripts/check_blender.py obarriolocales
.venv-blender/bin/python -B scripts/native_lod.py --only obarriolocales
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
