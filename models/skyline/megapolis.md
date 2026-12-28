# Megapolis Hotel Panama

## Placement

The hotel sits at **8.9774464, −79.51775005** on Boulevard El Hayek.
The origin is the centre of the mapped bounds at grade. The viewer places the
asset at city XYZ (247.420, 6.95, −823.579) m using the host ground datum.
The native axes are X east, Y north and Z up. The GLB uses X east, Y up
and Z south. The 0.00393 radian turn of the long wall towards the northeast
is baked into the mesh. Use unit scale without another rotation.

Replace **w366748212 only**. Leave Hospital Paitilla w146689569, Decapolis
w366748213, Megapolis Outlets w146640746, the connecting footbridge
w661612253 and all road geometry in the host. The inset south threshold
faces the bridge. The model stops inside the mapped hotel boundary.

## Evidence

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
  snapshot of 26 December 2026 at 21:21:21 UTC. The local PBF SHA-256 is
  `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
  [The hotel way](https://www.openstreetmap.org/way/366748212) gives
  **230 m** and **63 levels** directly. Its plan spans approximately
  100.45 × 29.52 m along the building axes. The test retains the original
  ring and uses 109967 m per longitude degree and 110601 m per latitude
  degree. The [bridge](https://www.openstreetmap.org/way/661612253)
  meets the south wall about 13 m west of centre.
- LittleT889, [Megapolis Tower 1](https://commons.wikimedia.org/wiki/File:Megapolis_Tower_1.jpg),
  17 April 2022, and [Megapolis Tower 1 2](https://commons.wikimedia.org/wiki/File:Megapolis_Tower_1_2.jpg),
  18 April 2022, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The southeast view shows the projecting grille, stacked podium windows,
  balcony recess and narrow end windows. The northwest view shows dark blue
  glazing between pale ribs, stepped shoulders and a faceted glazed crown.
- [kaartcam for Kaart on Mapillary](https://www.mapillary.com/app/?pKey=928258411282821),
  15 November 2015, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The project lead observed large silver cylindrical columns, recessed
  dark blue glass, beige posts and a glazed terrace rail on the western
  part of the south frontage.

The geometry is an original interpretation. No image was traced, retained or
used as a texture. Historical brand signs are omitted. The level distribution
is an estimate of ten podium levels to 39 m, 51 guest levels to 214 m and
two upper levels with screens reaching 230 m. Individual setbacks, bay
counts, balcony depths, portal heights, colours and crown details are visual
estimates. The model does not include interiors.

## Reproduce and verify

Run in the standalone repository root with Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode.

```sh
.venv-blender/bin/python -B models/skyline/megapolis.py
.venv-blender/bin/python -B scripts/check_blender.py megapolis
node --test models/skyline/megapolis.test.js
```

The native file contains 22 editable mesh objects in seven collections with
16 materials. Each material's diffuse colour matches its Principled base
colour. Detail names apply to both objects and meshes. The generator reopens
the native file and batches the full mesh into four indexed vertex-coloured
GLB primitives for paint, glass, concrete and metal. Glazing is opaque for
stable depth sorting. The export is self-contained and 651,940 bytes.

| View | Native objects kept | Triangles | Height | Crown plan retained |
| --- | --- | ---: | ---: | ---: |
| Far | Unprefixed | 556 | 230 m | 100% |
| Mid | Unprefixed and `Mid ` | 3,240 | 230 m | 100% |
| Near | All, including `Near ` | 9,406 | 230 m | 100% |

Crown coverage counts half-metre grid cells beneath upward faces at or above
214 m relative to the full model. The reimport check compares oriented
triangles at millimetre precision, finish groups and sRGB colours. The host
verifier measured zero vertex and surface area deltas. Five Three.js tests
cover privacy, geometry, materials, the mapped perimeter, roof steps, balcony
and entry details. Isolated visual checks covered the northwest and southeast
elevations, the south entrance and the far silhouette.
