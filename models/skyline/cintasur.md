# Cinta Costera · Southern sports grounds

Start at `/#C1-cintasur` in the Three.js map. The [Godot sample](../../examples/godot/README.md)
uses the same detailed GLB in tile `-1_0`. Stops 19–24 follow the
numbering below. Street positions and dimensions are illustrative.

| Godot | Web view | What to look for |
| ---: | --- | --- |
| — | `/#C1-cinta-atheyna` | The training centre beside the two through paths |
| 19 | `/#C1-cinta-gazebo` | Four hips on the mapped five-point slab |
| 20 | `/#street-cinta-gazebo` | Two open passages between benches and under the rafters |
| 21 | `/#street-cinta-atheyna` | The estimated entrance seen from the footway junction |
| 22 | `/#C1-cinta-puente-sur` | Both approaches to the span over the avenue |
| 23 | `/#street-cinta-puente-sur` | Park and courts from 1.69 m above the model deck |
| 24 | `/#street-cinta-bajo-sur` | Street, piers and girders from the walk below |

## What is known

The [park plan](cinta.plan.json) locates the Centro de Entrenamiento
Atheyna Bylon on w300746718 v6. Its use, ten corners and two levels
are mapped. The raised roof pitches, recessed glazing, shades and
ventilation grilles are estimates. A single south entrance faces the
junction of w695054647 v1 and w695054648 v3. That junction is mapped,
while the entrance, short connecting walk and canopy are inferred.
A current open view of this façade would help verify the design.

Gazebo 1 on w695054643 v2 has one mapped level. An extra map
vertex lies on a nearly straight side. We retain it in the outline
and use the other four corners for the roof. The raised vent, braces,
12 posts, slatted benches and roof colour are estimates. The park also
has two tennis courts, one basketball court and a play area.

The span w300746756 v1 joins w300746723 v2 and w300746759 v4.
The ramps, rail profile, piers, crossmembers and heights are
illustrative. The final five metres of the approaches use shallow
girder seats. The shoulder on w1422723374 narrows beside the approach.
The [grade checks](../../TERRAIN.md#checkpoint-31) include the street
beneath the span. The two promenade routes remain separate.

Of 65 tree placements, 11 are mapped and 54 are estimates. The
[visual references](../../SOURCES.md#checkpoint-31) support general
planting forms and the general pavilion roof type. No photograph is embedded.

## Western path audit

West of the courts, the 26 December 2026 extract has 17 mapped ways
for walking or cycling with 1,085.34 m of centreline inside the window.
We clipped lines to −1810 ≤ X ≤ −1665 and 905 ≤ Z ≤ 1085 in the
[park coordinate system](cinta.md#geometry-and-placement). The query
covered footways, cycleways, paths, steps, pedestrian streets,
bridleways and living streets. Every result was a footway or cycleway.
No matching line is missing from the plan in this window. The
[tests](../../scripts/cinta.test.js) check these assignments and the
shared crossing points. Pavement widths and physical access remain
unverified.

| Layer | OpenStreetMap ways |
| --- | --- |
| Through routes | w147097595, w499546982 |
| Southern grounds | w300746759, w487823855, w487823860, w695502390, w700153266, w700153267, w700153268, w1588373272 |
| Mirador | w314352673, w487823850, w583575374, w695054637, w695054638, w695054639, w695054640 |

The southern span is farther north. It crosses Cinta Costera
[w1422723375](https://www.openstreetmap.org/way/1422723375/history/1)
and a restricted [service road](https://www.openstreetmap.org/way/1429060366/history/1).
Its inland approach w300746723 ends at the edge of
[a parking area](https://www.openstreetmap.org/way/146988970/history/4).
A walk through that parking area remains unverified. Another
[branch to Avenida Balboa](balboa-access.md) leaves w300746723 at
n3048489172, 182.6 m along the path from the parking endpoint.

On the park side, w300746759 meets the footway w147097595 at
n3048488926. The connector w695502390 starts at that node, reaches
cycleway w499546982 at n9684589122, then joins w487823855. The
two through routes also meet at n6528785764 farther southwest.
Keep their distinct alignments on the approach.

[Editable Blender scene](cintasur.blend) · [GLB](cintasur.glb) ·
[Generator](cintasur.py) · [Source register](cintasur.sources.json)

See [the park guide](cinta.md) for placement, triangle counts and
build commands. Use `cintasur` alone to rebuild this section.
The [geometry tests](../../scripts/cinta.test.js) check the approaches,
gazebo passages, canopy, bridge and dated map entries.
