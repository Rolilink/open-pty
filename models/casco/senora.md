# Carretera Panamericana · Río Señora

[Editable Blender scene](senora.blend) · [Generator](senora.py) ·
[Viewer GLB](senora.glb) · [Tests](senora.test.js)

## Placement and road ties

Replace only **603137820** in city tile `16_-9`. Use **9.123397121183354,
−79.22661880382296** at fixed grade 18 m ASL, without flattening. The
origin lies midway between the tile points. Translate the GLB to city XYZ
**(32262.25, 18, −16965.875)**. Rotation is already baked. Blender uses
metres with X east, Y north and Z up. The GLB uses X east, Y up and Z south.

| Position | City X | City Z | Asphalt ASL | Local height |
| --- | ---: | ---: | ---: | ---: |
| [West node 5726675222](https://www.openstreetmap.org/node/5726675222) | 32234.11 | −16955.31 | 25.00 m | 7.00 m |
| Centre | 32262.25 | −16965.875 | 25.30 m | 7.30 m |
| [East node 5726675223](https://www.openstreetmap.org/node/5726675223) | 32290.39 | −16976.44 | 25.00 m | 7.00 m |

The projected length is **60.115849 m**. The two-way deck is **10.00 m**
wide including barriers and **9.36 m** clear between their feet. The
host specification overrides the tile’s generic 13 m trunk width.
The two 10 m approaches in `public/pacora.json`, west 621605151 and
east 52459652, meet the axis exactly. Their terminal cross-section
corners differ from the bridge by 0.3 mm west and 4.8 mm east due to
slightly different bearings. The host owns the approaches, terrain,
stream, vegetation and utility infrastructure.

## Evidence and estimates

- Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0. The local [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html)
  of 26 December 2026 contains [way 603137820](https://www.openstreetmap.org/way/603137820)
  version 4, dated 2 October 2024. It maps a two-lane asphalt bridge
  on route 1 with two axis nodes. The projected nodes are within 6 mm
  of the tile endpoints. The way provides no surveyed elevations.
- Pty-lead’s public viewer observation of
  [victorjr30, Mapillary, 16 December 2020](https://www.mapillary.com/app/?pKey=845165569691620)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/))
  informed the low pale concrete rail, surface wear and faded paint.
  Both sides use the same solid rail treatment inferred from the visible
  right side. The double centre lines and edge offsets follow the local
  host approaches. No external images were fetched, traced or embedded.
- The host supplied estimated pier feet at 18 m ASL, river at 19 m ASL
  and road ends at 25 m ASL. The model adds an estimated 0.30 m rise,
  with six linear intervals per half sampling 3t² − 2t³ from each end
  to the midpoint. The 0.85 m parapets give **8.15 m** total height above
  the base. The three spans, two paired bents, four straight girders,
  joints, repairs, runoff marks and paint wear are illustrative estimates.

## Reproduction and validation

Tested from the repository root with Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode. Regeneration overwrites both model files.

```sh
.venv-blender/bin/python -B models/casco/senora.py
node --test models/casco/senora.test.js
```

The scene has 44 named mesh objects in five collections and 17 finishes.
The generator disables backups and reopens the native file to check
manifold edges, metric bounds and matching diffuse and Principled colours.
It batches a separate viewer copy into four vertex-coloured primitives
for asphalt, paint, concrete and metal. Reimport of the self-contained
uncompressed GLB matched every world triangle at 0.1 mm precision, the
bounds, area and palette. The files passed workstation metadata checks.

| Level | Selection | Triangles |
| --- | --- | ---: |
| Far | Omit `Near ` and `Mid ` | 468 |
| Mid | Omit `Near ` | 2,784 |
| Near | All | 4,824 |

All levels retain the deck, two continuous concrete barriers, both pier
pairs and crossheads, the outer beams and the crown. Tests cover the
actual tile endpoints, PBF alignment, full width, road profile, clear
lanes, solid rails, pier feet at the base datum and paint height. Offline
inspection covered both driving directions and the underside. The local
viewer views `#E4-senora` and `#E4-asphalt` were checked for placement,
followed by a final GLB road-level check of the adjusted paint. No test
images were retained.
