# P.H. Yacht Club · Avenida Balboa

Place [yacht.glb](yacht.glb) at **8.97175045, −79.53035495**, city
XYZ **(−1138.703, 6.03, −193.602) m**. The origin is the centre of the
mapped podium bounds at grade. [The Blender scene](yacht.blend) uses
metres, X east, Y north and Z up. The GLB uses X east, Y up and Z south.
Apply translation only. The angle of the building is already in the mesh.

Replace **w146641906** only. The two mapped building parts are internal
to the parent outline and have no separate building records in
[the city tile](../../public/city/-1_-1.json). Preserve w386567271
Edificio Torre Miramar on the shared southwest edge, its parts
w1573432470 and w1573432471, and all nearby streets. No road suppression
is needed. The host pad has an 88 m level radius and tapers to 130 m.
The 6.03 m ground estimate comes from interpolation of the local
[50 m relief grid and its Copernicus credit](../../public/relief/grid.json).
It is not a surveyed entrance elevation.

## Survey and references

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, from [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
  dated 26 December 2026 at 21:21:21 UTC. Local PBF SHA-256
  `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
  [P.H. Yacht Club](https://www.openstreetmap.org/way/146641906) and
  [the residential tower](https://www.openstreetmap.org/way/1573432472)
  give 196 m and 57 levels. The [podium](https://www.openstreetmap.org/way/1573432473)
  has seven levels. The tower's fifteen plan vertices define the asymmetric
  balcony perimeter and its point facing the bay. The projection uses
  109967 m per longitude degree and 110601 m per latitude degree.
  The plan in [yacht.py](yacht.py) uses a local X axis 0.506654 radians
  south of east and local Y towards Calle 40 Este.
- David Quiñones, [Yacht Club Tower 001](https://commons.wikimedia.org/wiki/File:Yacht_Club_Tower_001.jpg),
  24 October 2011, and DQ16, [Yct (rear)](https://commons.wikimedia.org/wiki/File:Yct%28rear%29.JPG),
  23 June 2012, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The first view shows the curved horizontal bands and sloping crown.
  The rear view shows projecting pale floors, a blue vertical glass
  strip, white service walls and a stepped roof enclosure.
- [Spanish Wikipedia contributors, 16 January 2024](https://es.wikipedia.org/w/index.php?title=Yacht_Club_Tower&oldid=157287434),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The article identifies Mallol & Mallol, describes the sea-facing
  design and distinguishes a 185.8 m roof from the 196 m maximum.
  [English Wikipedia contributors, 25 August 2026](https://en.wikipedia.org/w/index.php?title=Yacht_Club_Tower&oldid=1371303014)
  also describe the glass point and lower-level swimming facilities.
- [macarrizo05 on Mapillary](https://www.mapillary.com/app/?pKey=719827640391587),
  6 May 2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The project lead observed the frontage facing southwest. The white
  bands, navy glazing, slim pale mullions, planters, paving and green
  verge informed street-level details only.

The massing is original Blender geometry. No reference imagery was traced,
saved or used as a texture. The model divides the 57 levels into a seven-level
base and 50 residential levels. The podium terrace at 25.8 m, 3.2 m floor
spacing, top-floor setbacks, glazing depths, balcony rails, roof equipment,
pool position, entry lettering and landscaping are interpretations.
The 185.8 m main roof is a secondary-source figure. The **196 m** maximum
comes directly from both OSM height tags. The pavement continues around
the corner onto Calle 40 Este, outside the building outline and clear of
the mapped streets.

## Reproduction and checks

Run from the independent repository root with Python 3.13 and Blender
Foundation bpy 5.3.1 in background mode. Regeneration overwrites both
the editable scene and runtime export.

```sh
.venv-blender/bin/python -B models/skyline/yacht.py
.venv-blender/bin/python -B scripts/check_blender.py yacht
node --test models/skyline/yacht.test.js
```

The native file contains 49 named mesh objects in seven collections with
25 named materials. Balcony assemblies are grouped in ten-storey ranges.
Diffuse colours and Principled shader inputs agree. The 954,000-byte
self-contained GLB has a single mesh with four indexed, vertex-coloured
primitives for concrete, metal, glass and paint. The glass is opaque.

| Distance | Retained objects | Triangles | Maximum height |
| --- | --- | ---: | ---: |
| Far | Unprefixed | 746 | 196 m |
| Mid | Unprefixed and `Mid ` | 6,576 | 196 m |
| Near | All including `Near ` | 13,954 | 196 m |

All three retain the full roof projection sampled on a half-metre grid
at or above 185.8 m. The far version keeps representative complete
balcony slabs and the crown. The other levels restore every floor.
The generator reopens the native file, exports, reimports and compares
oriented triangles at millimetre precision, sRGB colours and material
groups. The host verifier measured zero vertex and surface-area delta.

All six Three.js tests passed. They cover metadata, mesh integrity, the
fifteen surveyed tower corners, 50 residential plates, roof heights,
Miramar and roadway clearance, the entrance, podium bands and terrace.
Isolated visual inspection included the sea-facing point, rear facade,
roof, entry and reduced silhouettes.
