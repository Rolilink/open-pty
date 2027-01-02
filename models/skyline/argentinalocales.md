# El Cangrejo · Más frentes de Vía Argentina

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](argentinalocales.blend) · [GLB](argentinalocales.glb) · [Generator](argentinalocales.py) · [Plan](argentinalocales.plan.json) · [Sources](argentinalocales.sources.json)

See eight more fronts near Vía Argentina: P.H. Macabi over its yellow terrace, P.H. Elizabeth, the black two-storey front with a red door, the arcade with ochre columns, the tiled restaurant and the car ramp under grey offices.

No photo shows w1348142753, so it has plain walls. One distant photo shows the school w1348742307, so its long fronts are estimates. A white house between w382551098 and w382551099 is missing from the map and is not modeled. Vehicles and people seen in the photos are left out. Signs are blank panels. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](argentinalocales.sources.json) lists 8 OpenStreetMap features and 19 Mapillary photos with dates, creators, links, terms and what each one shows. Outlines are mapped. Heights carry about 0.4 m near the street and 0.8 m above the fourth floor. The photos informed original geometry. The export contains no source photos.

Local origin is -600 m east, -2050 m south in project coordinates. Its vertical offset is 16.578 m. The highest vertex is 43.53 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-argentinalocales), [the yellow terrace](https://rolilink.github.io/open-pty/map/#street-centro-argentinalocales), [the ochre columns](https://rolilink.github.io/open-pty/map/#street-centro-argentinalocales-detail).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_lugares_plan.py --write
.venv-blender/bin/python -B models/skyline/argentinalocales.py
.venv-blender/bin/python -B scripts/check_blender.py argentinalocales
.venv-blender/bin/python -B scripts/native_lod.py --only argentinalocales
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
