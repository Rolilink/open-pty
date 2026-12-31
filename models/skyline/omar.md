# Parque Recreativo y Cultural Omar

Start at the [southern entrance](https://rolilink.github.io/open-pty/map/#street-centro-omar-apron), step beneath the [vault](https://rolilink.github.io/open-pty/map/#street-centro-omar-pista-detail) or follow the [eastern curve](https://rolilink.github.io/open-pty/map/#street-centro-omar-detail). The circuit measures 3.29 km in the project coordinates. Forty-seven connecting footways bring the total to 7.58 km before the three sets of steps.

| Part | Source and export | Evidence |
| --- | --- | --- |
| Circuit, footways and furniture | [Blender](omar.blend) · [GLB](omar.glb) | [Paths and amenities](omar.sources.json) |
| [Fields and pools](omardeportes.md) | [Blender](omardeportes.blend) · [GLB](omardeportes.glb) | [Court and pool records](omardeportes.sources.json) |
| [Play areas and entrance](omarjuegos.md) | [Blender](omarjuegos.blend) · [GLB](omarjuegos.glb) | [Walls and play references](omarjuegos.sources.json) |
| [Slopes and tree cover](omarbosque.md) | [Blender](omarbosque.blend) · [GLB](omarbosque.glb) | [Tree records and pictures](omarbosque.sources.json) |
| Skate pavilion | [Blender](../studies/omarskate.blend) · [GLB](../studies/omarskate.glb) | [Eight entrance views and plan](../studies/omarskate.sources.json) |

## What the sources support

The [plan](omar.plan.json) contains 198 features selected from the pinned 26 December 2026 snapshot, including 50 building outlines used for clearances. The entry pavilion belongs to the San Francisco district mesh. Its study file is a separate editable copy. Keep the original owner when importing the four park scenes. Nine neighboring building foundations also follow the revised grades.

OSM way 48298501 is a lit asphalt footway open to bicycles. Its two-way markings, 78 lamp positions, width, edge bands and stair profiles are estimates. The 11 benches, three picnic tables, three bins and three water points come from mapped nodes. The 48 footways replace their flat road ribbons. Motor lanes, other buildings and mapped access tags remain in place. The simulated surface offsets keep coplanar faces apart. They cannot establish accessible grades or real clearances.

The source files link to 30 distinct Mapillary photos by kaartcam, kaart_2 and kaart5 from 2015 and 2024 and [one Commons photograph](https://commons.wikimedia.org/wiki/File:Parque-recreativo-omar.jpg) by DereckBarroso from 2017. All are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Each reference includes the author, date, link, digest and use. The modeled details are original geometry. No photograph is embedded in a mesh or texture.

The plan is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Ground elevations use the processed Copernicus GLO-30 grid. See [data credits and reuse terms](../../SOURCES.md) and the [project guide](../../GUIDE.md#coverage-and-attribution).

## Rebuild and review

Use the [district build environment](../../BLOCKS.md). From the repository root, run the plan script with the pinned PBF in the inventory environment. Its default outputs go to the ignored cache for comparison. Add `--write` only to update the tracked plan and grade inputs.

```sh
python scripts/omar_plan.py --pbf .cache/panama-latest.osm.pbf
```

In the Blender 5.3.1 Python environment with Shapely, rebuild all four scenes if the terrain changes. The district rebuild regenerates the dependent foundations and pavilion in place.

```sh
python scripts/blocks_blender.py francisco --write --save
python models/studies/omarskate.py
for scene in omar omardeportes omarjuegos omarbosque
do
  python "models/skyline/$scene.py"
done
python scripts/native_lod.py --only omar omardeportes omarjuegos omarbosque
python scripts/check_blender.py omar omardeportes omarjuegos omarbosque
node --test scripts/omar.test.js scripts/east.test.js
```

Compare each printed placement with [native metadata](../native.json). Tests probe the exported walking lines at intervals of at most 40 cm at all three distances. They also check the gates, apron, ten playing surfaces, seven clearings and 11 recorded trees. Keep the opening where a cross path meets the stair landing. Use the district and zone checks before recording credits for any changes.
