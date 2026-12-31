# Paseo del Mar at Río Matías Hernández

[Blender scene](paseomar.blend) · [Portable GLB](paseomar.glb) · [OSM plan](paseomar.plan.json) · [Photo and data credits](paseomar.sources.json) · [Cameras](../../zones/panama-este/E1/README.md#paseo-del-mar)

## Walking the bridge

Follow the avenue from the planted median to the two separate concrete decks. There is a sidewalk beyond each outside barrier. The seaside walk has an opening in the balustrade where the coastal path joins it. At the east bank, two walking paths turn toward Paseo del Río and share a short connection near the park loop. The model ends at the existing paths. It only includes the park entrance nearest the bridge.

The two road axes measure 154 m and 152 m. The three footway segments on the bridge total 303 m, counting both sides. The four road approaches total 2.03 km and the nine pedestrian links add 916 m. These are lengths of mapped lines, so opposite directions count separately.

## Evidence and limits

The [inventory](../../scripts/paseomar_plan.py) selects 40 features from the 26 December 2026 Panama extract. It checks the shared ends and matches all 18 replaced ways to tile `2_-3`. Six street tree points are mapped. Species, other planting, lights and curb colors follow the approach views. Individual stems, planting density and fixtures are approximate.

The 25 Mapillary images from 7–8 January 2024 include forward, side and panoramic views. Compare the solid center barriers, narrower slots between broad balusters, stripes, yellow ends, planted island and twin-arm lights. The views do not establish the actual undersides, pier count or structural dimensions. The support layout and vertical profile are illustrative. A fitted crossing profile keeps the decks above the processed Copernicus terrain. The model is unsuitable for navigation and clearance measurements.

## Rebuild

Use the project's pinned OSM environment for the plan and Blender 5.3.1 for the geometry. Run from the repository root.

```sh
python scripts/paseomar_plan.py --pbf .cache/panama-latest.osm.pbf
python models/skyline/paseomar.py
python scripts/native_lod.py --only paseomar
python scripts/check_blender.py paseomar
node --test scripts/paseomar.test.js scripts/east.test.js
```

Compare the printed placement with [the scene register](../native.json). The [geometry checks](../../scripts/paseomar.test.js) sample three parallel lines on every road and walk at all three distances. Eleven separate junction checks compare surface levels on both sides. Inspect the corner of the park walk from eye level as well.

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. See [source notices](../../SOURCES.md#paseo-del-mar) for the reference licenses and elevation data.
