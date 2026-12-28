# Carretera Transístmica over Río Chagres

[Editable Blender model](transistmica.blend) · [Generator](transistmica.py) ·
[Viewer GLB](transistmica.glb) · [Three.js tests](transistmica.test.js)

## Host placement

Replace only road **177689218** in tile `-6_-13`. The span stops at both
tile points. The host supplies the approaches, river, banks, end supports
and landscape. Use the fixed 25 m ASL datum without terrain flattening.

The origin is at **9.20437224799, −79.62636440932**, midway between the two
tile points. In city metres translate the GLB to **(−11696.575, 25, −25921.805)**.
The model already carries its rotation. Native axes are X east, Y north,
Z up. The GLB has X east, Y up, Z south. Every pier foot is at local zero.
Estimated water level is 26 m ASL, one metre above the feet.

| Point | City X | City Z | Road top ASL | Local road height |
| --- | ---: | ---: | ---: | ---: |
| North, [n1881117774](https://www.openstreetmap.org/node/1881117774) | −11689.16 | −26016.76 | 33.50 m | 8.50 m |
| Midpoint | −11696.575 | −25921.805 | 34.00 m | 9.00 m |
| South, [n1881117771](https://www.openstreetmap.org/node/1881117771) | −11703.99 | −25826.85 | 33.00 m | 8.00 m |

The projected length is **190.488154 m**. Outer width is **11.00 m**,
with **10.40 m** between the barriers. The rail tops reach **10.10 m**
above the base at the crown. For each half, let t increase from zero at
the midpoint to one at the end. Subtract (3t² − 2t³) times 0.50 m north
or 1.00 m south from the 34 m crest. The road mesh linearly interpolates
12 intervals per half. Paint stands 9 mm above the asphalt and the
expansion joint at the crest adds 7 mm locally.

## Sources and estimates

- Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, via the local [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html)
  dated 26 December 2026. [Way 177689218, version 6](https://www.openstreetmap.org/way/177689218)
  dated 15 October 2025 records two asphalt lanes, route 3 and a bridge
  on layer 1. Its source tag credits KG Ground Survey 2015. The projected
  nodes differ from the rounded city tile endpoints by under 5 mm.
  The tile supplies the model width. The PBF contains no measured heights.
- Pty-lead’s observation of [kaart_4 on Mapillary, 8 January 2024](https://www.mapillary.com/app/?pKey=1533081397557066)
  informed the double yellow centre lines, white edge stripes, west
  shoulder hatching and narrow concrete barriers with a slotted upper
  band. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Only the supplied notes were used. No images were retrieved or embedded.
- Heights, the water datum and vertical profile are project estimates.
  The six equal spans, five twin-column bents, five longitudinal girders,
  flared heads, diaphragms, steel bearings, seams, drainage recesses,
  paint spacing, slot count and finishes are original visual estimates.
  The underside and foundations have no surveyed engineering dimensions.

## Reproduction and validation

Tested with Python 3.13 and Blender Foundation bpy 5.3.1 in background
mode from the project root. The generator replaces both model files.

```sh
.venv-blender/bin/python -B models/casco/transistmica.py
node --test models/casco/transistmica.test.js
```

The native file contains five collections, 46 mesh objects and 14 named
finishes. The generator disables backups, reopens the scene, checks
manifold edges and synchronized Principled and diffuse colours, and
exports a separate batched copy. The self-contained uncompressed GLB
has four vertex-coloured primitives for asphalt, concrete, metal and
paint. Blender reimport matched every world triangle at 0.1 mm precision,
surface area, bounds and palette. Both files passed workstation path checks.

| Level | Selection | Triangles |
| --- | --- | ---: |
| Far | Omit `Mid ` and `Near ` parts | 976 |
| Mid | Omit `Near ` parts | 5,748 |
| Near | All parts | 8,880 |

All three retain the full traffic deck, all ten shafts and five crossheads,
the outer girders, the 9 m local road crest and the 10.10 m rail crown.
Centimetre rounding of the native vertices preserves both deck end
midpoints. The tests check the actual tile, PBF node positions, road
profile, widths, pier feet, underdeck beams, open rail slots and west-only
hatching. Offline visual inspection covered the full span, both driving
directions, side details and the underside. Host approach integration
is separate. No inspection images were saved.
