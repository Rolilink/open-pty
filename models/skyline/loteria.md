# Edificio de la Lotería Nacional de Beneficencia

Calidonia, Panamá Centro · C1 · Avenida Perú and Calle 31 Este

## Placement and dimensions

[Parent w157402109 v8](https://www.openstreetmap.org/way/157402109/history/8)
sets the name, envelope and origin. Its projected area centroid is
X −1895.719891, Z 178.988615 m. Blender uses east, north, up in metres.
The GLB uses east, up, south, with the base at local Y = 0.
Use an estimated ground level of 14.8 m EGM2008 in the viewer.
The cross-street grade is a local model correction to the surface data.

| OSM part | Mapped facts | Model interpretation |
| --- | --- | --- |
| [w894389291 v3](https://www.openstreetmap.org/way/894389291/history/3) | Octagon, 90 m, 25 levels, flat roof, #9d3300 | The shade edges follow all eight plan vertices. The blue crown encloses the rust-red deck at 90 m. |
| [w1568313840 v1](https://www.openstreetmap.org/way/1568313840/history/1) | Irregular footprint, two levels | A separate wrap with an estimated 8.2 m deck and 8.86 m parapet. |

The millimetre-rounded projected rings partition the parent without overlap.
The tower centroid is 20.668 m east and 26.290 m south of the origin.
The tower's first two levels align with the podium. The 23 upper storeys
run to the crown at 86.4 m. Only the two aerial assemblies extend above
the 90 m roof. Their **estimated tips are 93.45 and 94.6 m** above grade.
Use 94.6 m for full mesh bounds. There are no independent published
dimensions or surveyed elevations in this work.

## Photographic observations

- [EdificioLoteriaPanama.JPG](https://commons.wikimedia.org/w/index.php?title=File:EdificioLoteriaPanama.JPG&oldid=1223640548)
  © Ayaita, 17 June 2012, Wikimedia Commons. Deep blue chamfers and
  crown, paired aerials, recessed dark window ribbons with blue mullions
  and thin projecting shades wrapping the corners, roughly three per two levels.
- [Edificio la Loteria Panamá 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:Edificio_la_Loteria_Panam%C3%A1_2.jpg&oldid=1282761714)
  © ADelBarrioB, 22 July 2012, Wikimedia Commons. Blue two-level base,
  white railings, retail awnings, broad pale perpendicular louvers
  and an inward-sloping cap with a marine blue edge.

Both photographs are own work under [CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/).
The original image files match the hashes in the register.
No tracing, photographic changes, image data or textures. Retain credit,
notices, source and licence links, mark changes and share adaptations
of either photograph under the same or permitted compatible terms.
The [register](loteria.sources.json) records original digests and revisions.

The 2012 views show at least one continuous marine-blue corner panel
from the two-level base to the crown. The choice of two opposite panels
on the southwest and northeast chamfers along Calle 31 Este is an estimate.
The white shades wrap the other two chamfers and end with closed returns
beside each panel. Recessed blue ribs sit behind the horizontal edges.

The 34 shade rows, fin spacing, glass recesses, colour choices beyond the
roof tag, awning pattern, entrances, shop bays, lights, vents and roof
monitors are design estimates. The three long glazed strips on the podium
roof represent skylights with raised vents. Their location and appearance
are illustrative. The photographic observations describe 2012 conditions.

## Rebuild and checks

From the repository root with Blender 5.3.1, run
`.venv-blender/bin/python -B models/skyline/loteria.py` and
`node scripts/check_sources.mjs`. The generator uses the project's
`point.py` mesh and export utilities. It reopens the scene, checks the
three detail levels and compares oriented faces, colours and finishes
after GLB reimport. The scene has 97 named meshes in seven collections.
The self-contained GLB has 10,268 triangles and four indexed primitives.

Plans © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama, 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Keep attribution on produced works. Offer publicly used derivative
databases or qualifying changes under ODbL. See [source clearance](../../SOURCES.md).
