# Bayfront and Grandbay on Avenida Balboa

Follow the [approach to Grandbay](https://rolilink.github.io/open-pty/map/#street-centro-grandbay) from the east. The nearer tower has a compact dark opening. Farther west, [Bayfront](https://rolilink.github.io/open-pty/map/#C1-bayfront) has a wider yellow court. In the street sequence, each opening moves relative to a different group of lower roofs. The aerial panorama helps place those roofs in order.

| Site | Source footprint | Modeled tiers and height | Editable scene | Reference photos and record |
| --- | --- | --- | --- | --- |
| Bayfront Tower | [w105559827 v8](https://www.openstreetmap.org/way/105559827/history/8) | 27 · 91.44 m | [Blender](bayfront.blend) · [GLB](bayfront.glb) · [Plan](bayfront.plan.json) | [8 views](https://rolilink.github.io/open-pty/contributors/#scene/bayfront) · [Sources](bayfront.sources.json) |
| Grandbay Tower | [w146656965 v7](https://www.openstreetmap.org/way/146656965/history/7) | 35 · 121.88 m | [Blender](grandbay.blend) · [GLB](grandbay.glb) · [Plan](grandbay.plan.json) | [6 views](https://rolilink.github.io/open-pty/contributors/#scene/grandbay) · [Sources](grandbay.sources.json) |

**Both heights and tier counts are estimates.** OSM supplies the two separate outlines and names. The pinned ways lack both `building:levels` and `height`. Both stay in the [unknown-count group](../../STREETS.md). The precision in metres comes from assembling estimated pitches, slabs and roof screens. The assignment of the visible courts, their depth and their far sides are inferences. The road screen obscures much of each entrance. Canopies, door locations and roof equipment remain provisional.

## How to check a revision

1. Compare the approach, the view across the court and the view past it. Trace the same podium and neighboring roofs before changing the footprint assignment. Check the [shops along the same stretch](../../evidence/streets/marbella.json).
2. Rebuild the affected site with its `bayfront.py` or `grandbay.py` entry point in the project's Blender environment. [Shared generator](marbella_courts.py) and plan profiles control the cut, turn of the slab edges, crown and colors. Rebuild both if you change shared geometry.
3. Inspect [Bayfront's returns](https://rolilink.github.io/open-pty/map/#street-centro-bayfront-detail) and [Grandbay's staggered decks](https://rolilink.github.io/open-pty/map/#street-centro-grandbay-detail). Run `node --test scripts/marbella_courts.test.js` to check that the openings survive close, middle and distant exports. Update the [contribution record](../../credits/) with the evidence and agents used.

## Sources

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The plans include the pinned extract hash, projected outlines, feature versions and perimeters sampled on the [project terrain](../../TERRAIN.md). Mapillary sequence by edward and *Panama Low* by Omar David Sandoval Sida via Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The two source lists share one photograph. Each links to the exact file revision and identifies what was observed. No photograph or logo is embedded in the geometry.
