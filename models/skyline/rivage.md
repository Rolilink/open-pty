# P.H. Rivage · Avenida Balboa

[Editable Blender scene](rivage.blend) · [Generator](rivage.py) ·
[Self-contained GLB](rivage.glb) · [Source register](rivage.sources.json)

## Placement and ownership

| Field | Value |
| --- | --- |
| ID and origin | `rivage` · 8.96730275, −79.53373880 · X −1510.815, Z 298.319 · tile `-1_0` |
| Host grade | 6.08 m estimated, level within 102 m, taper to 130 m |
| Height above grade | 233 m tagged on parent and tower part |
| Replace | [w146809911 v5](https://www.openstreetmap.org/way/146809911/history/5) only. Suppress the two part meshes with their parent. |
| Tower | [w1571457449 v1](https://www.openstreetmap.org/way/1571457449/history/1), 70 levels, approximately 30.9 × 25.9 m |
| Rear podium | [w1571457448 v2](https://www.openstreetmap.org/way/1571457448/history/2), eight levels, approximately 49.6 × 25.9 m |
| Keep | Both adjoining properties w1572489197 and w1572489199, all roads and the other Balboa towers |

The asset origin is the centre of the parent bounds at grade. The shaft
is offset toward the waterfront. Aim at X −1489.25, Z 310.56 for the
tower. Blender uses metres with X east, Y north, Z up. The GLB uses X
east, Y up, Z south. Translate it once at unit scale. The host supplies
the ground. No roads or terrain are included.

## Identification and limits

Two independently checked frames by the same photographer show a tall
white-framed tower between P.H. Element to the southwest and Destiny
Tower to the northeast. The identification uses the skyline sequence,
relative heights, and the repeated combination of a pale spine, two
changes of section, dark upper glazing and an open trussed crown.
The photographs have generic titles. As a cross-check, approximate
bearings from the first photograph's published position to the three
OSM parent centres are −3.95°, −1.34° and +2.18° east of north.
From the second position they are −2.73°, +1.26° and +6.53°.
These bearings are for identification only.

The tower and podium share the projected edge in the source plan.
The model places the podium terrace at 26.88 m and interprets the
70 levels as eight base levels plus 62 residential intervals of
3.12 m. The transition frames begin at 132.96 and 192.24 m.
Nine upper intervals end at 220.32 m. An open roof frame and service
blade complete the silhouette at 233 m. **Only the overall height and
level counts are tagged.** Intermediate elevations, framing sections,
loggia depths, mirrored returns, materials and colours are estimates.

The photos leave the street base partly hidden. The recessed entrance,
canopy, vents, landscaping, rooftop equipment and inland treatment are
schematic. The model includes no interior circulation. For review,
compare the southern skyline first, then check the Balboa frontage from
the southeast and the podium along Calle 33. Check the small west gap
from above.

## Sources and obligations

The [register](rivage.sources.json) supplies exact versions, original
byte hashes, creator and licence checks, changes and credits. Only the
OSM data supplied plan geometry. Photos were reduced and cropped for
inspection in memory. No photos were traced, saved or embedded.

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via
  [Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
  The cached extract matched the registered SHA-256. Selected ways were
  projected, rotated, rounded and simplified. Retain produced-work credit
  and share publicly used derivative databases under ODbL with source
  or qualifying changes.
- Guillaume Baviere, [2017-03-19, Flickr 33861734570](https://www.flickr.com/photos/84554176@N00/33861734570/),
  [Commons revision 1195159055](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_(33861734570).jpg&oldid=1195159055),
  [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
  Wide view of the towers and the bay.
- Guillaume Baviere, [2017-03-19, Flickr 34226616836](https://www.flickr.com/photos/84554176@N00/34226616836/),
  [Commons revision 932743802](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_(34226616836).jpg&oldid=932743802),
  [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
  Closer oblique view of the balconies, stepped frame and roof.
  FlickreviewR 2 confirmed the terms of both originals on 2018-10-02.
- ProtoplasmaKid, [Avenida Balboa y Cinta Costera.jpg](https://commons.wikimedia.org/w/index.php?title=File:Avenida_Balboa_y_Cinta_Costera.jpg&oldid=808999916),
  2018-10-23, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Screened and excluded from modelling because Rivage could not be
  identified in this frame.

Retain creator, title, source and licence links when redistributing
photographs. Identify changes and share photographic adaptations under
the applicable BY-SA terms. The scene contains original geometry and
opaque vertex colours.

## Reproduction and validation

Run at the project root with Python 3.13 and headless Blender Foundation
bpy 5.3.1.

```sh
.venv-blender/bin/python -B models/skyline/rivage.py
.venv-blender/bin/python -B scripts/check_blender.py rivage
node scripts/check_sources.mjs
```

The generator reopens 45 named meshes in seven collections with 26
materials, verifies the Principled settings against the diffuse palette
and exports a 629,628-byte GLB. One mesh contains four indexed finish
groups for Paint, Glass, Concrete and Metal. The reimport matched
oriented triangles, finish groups and colours. The host verifier measured
zero vertex and area deltas.

| Selection | Triangles | Maximum height | Roof coverage |
| --- | ---: | ---: | ---: |
| Far, unprefixed | 738 | 233 m | 100% |
| Mid, adding `Mid ` | 4,052 | 233 m | 100% |
| Near, adding `Near ` | 8,768 | 233 m | 100% |

Roof coverage samples upward faces at or above 220.32 m on a 0.5 m
grid. Local in-memory checks covered 159 recessed balcony bays, the
entrance, canopy, roof steps, finite attributes and triangle areas.
Six projected deck corners matched rounded tile and part controls within
9 mm. The horizontal mesh hull clears the nearest mapped neighbour by
0.19 m and the nominal Calle 33 edge by 7.68 m. Isolated visual checks
covered all three detail levels, the roof and the entrance. Integrated
street and bay views remain with the host.
