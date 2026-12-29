# Torre Global Bank · Calle 50

[Editable scene](globalbank.blend) · [Generator](globalbank.py) ·
[Runtime GLB](globalbank.glb) · [Source register](globalbank.sources.json)

## Placement

| Field | Value |
| --- | --- |
| ID and name | `globalbank` · Torre Global Bank |
| Origin | 8.9838012804, −79.5165356881 · X 380.960, Z −1526.435 · tile `0_-1` |
| Host pad | 8.41 m above datum, inner radius 119 m tapering to 158 m. |
| Tagged height | 176 m above local grade on [w894389293 v1](https://www.openstreetmap.org/way/894389293/history/1) |
| Replaces | `w894389293` and [`w385324956` v4](https://www.openstreetmap.org/way/385324956/history/4) |
| Keep | Calle 50 w660840510, Calle 58 Este w700960672, east parking w1466778051, Biensa and Cubikos |

The two bank ways overlap. The named tower gives the shaft plan and height.
The bank footprint supplies the rear extension, including the rounded garage.
The city tile assigns that second way a 6 m type default. Neither way supplies
a level count or independent podium height. The model combines the two once.
The ground origin lies halfway along the combined site. The tower centre
is farther north at X 363.518, Z −1554.884. Blender uses metres, X east,
Y north, Z up. The exported asset uses X east, Y up, Z south. Translate
once, with no further rotation or scale.

For integrated review, aim at the tower from east-southeast to see the
garage, offsets and crown together. Follow Calle 50 from the Calle 58
Este junction near X 325.88, Z −1561.59 and look back from the opposite
approach. The host controls street grading and the adjoining district.

## Evidence and interpretation

The 17-point tower outline is preserved at the first office plate. At its
closest point the mapped outline comes within 3.95 m of the Calle 50 axis.
The lobby recedes behind the host's 10 m road ribbon. The full plan begins
7.4 m above grade. The rear structure follows 24 points including the two
contact points. No adjoining street, road surface or neighbouring building
is part of the asset.

The 2009 photograph shows a dark glazed office mass, broad steps below a
narrower upper section, light end strips, a pale sign fascia above a warmer
screen and a pale parking structure with horizontal openings. The 2017
detail shows reflective glazing, thin vertical joints and paired rails
along the spandrels. These observations inform the original mesh. No
photographic reflection, emblem, font or texture was imported. The plain
name uses hand-specified geometric strokes.

Only the overall 176 m is tagged. Estimated dimensions include 37 facade
intervals of 4 m, shoulder levels at 103.4 and 127.4 m, mechanical screens
from 155.4 m, the fascia roof at 172.5 m and a small mast reaching 176 m.
The allocation of the tagged height to the mast is a modelling choice.
The ten garage intervals and 33.76 m deck, plant equipment, upper plan
reductions, colours, glazing pattern, porticos, landscaping, vehicle opening
and sign placement are estimates. The garage openings use recessed shadow
surfaces. Interiors and parking circulation are schematic.

## Open evidence

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via
  [Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
  The local file matched the SHA-256 in the project register. Ways were
  selected, projected, rotated, rounded and combined. Retain attribution
  for produced works and make publicly used derivative databases available
  under ODbL with source or qualifying alterations.
- [Global bank Panamá.jpg, originally Picture 017](https://commons.wikimedia.org/w/index.php?title=File:Global_bank_Panam%C3%A1.jpg&oldid=1204738593),
  [Eylon Israely (eylon)](https://www.flickr.com/photos/eyloni/3335682148/),
  2009-02-28, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
  Commons uploader 123Hollic. ZooFari confirmed the Flickr licence on
  2010-02-14. Inspected reduced and cropped views in memory only.
- [F&F Tower and Soho Mall reflected from the Global Bank windows.jpg](https://commons.wikimedia.org/w/index.php?title=File:F%26F_Tower_and_Soho_Mall_reflected_from_the_Global_Bank_windows.jpg&oldid=1238330073),
  Ángel López, 2017-02-01, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Own work by Angelslopezl. The Canon EOS REBEL SL1 metadata matches the
  stated date. Reduced in memory for facade inspection.
- [Edificios-Calle50Panamá.jpg](https://commons.wikimedia.org/w/index.php?title=File:Edificios-Calle50Panam%C3%A1.jpg&oldid=1108013394),
  123Hollic, 2008-12-14, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
  selected from the available licences. Screened at reduced size in memory
  and excluded from the design because the bank was not clearly identifiable.

The source register pins file versions, page revisions and original byte
hashes. Each SHA-1 matched the Commons file record before inspection.
Retain titles, creator credits, source and licence links and identify
changes when sharing photographic material. Share adaptations of BY-SA
photographs under the same or a compatible licence. No photos were
traced, retained or distributed. No historical model references were used.

## Validation

Run from the standalone root with Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode.

```sh
.venv-blender/bin/python -B models/skyline/globalbank.py
node scripts/check_sources.mjs
```

The reopened native file contains 36 named meshes in seven collections
and 26 materials with matching diffuse and Principled values. The
694,216-byte GLB contains one indexed mesh with four vertex-coloured
groups for Concrete, Glass, Metal and Paint. Glass is opaque. The generator
compares oriented triangles, colours and finishes after reimport.
The independent host verifier measured zero vertex and surface-area delta.

| Selection | Triangles | Height | Sampled roof retained |
| --- | ---: | ---: | ---: |
| Far, unprefixed | 733 | 176 m | 100% |
| Mid, plus `Mid ` | 4,477 | 176 m | 100% |
| Near, plus `Near ` | 9,463 | 176 m | 100% |

Roof coverage uses a 0.5 m grid at or above 172.5 m. Local in-memory
Three.js tests checked all 41 plan controls against the rounded city tile
(maximum difference 0.011 m), four finishes, finite nondegenerate
triangles, height, both shoulders, entry and ten parking apertures.
Below the first office plate the geometry clears the nominal Calle 50
edge by 0.76 m or more and Calle 58 Este by 4.23 m or more. Inspected
the native meshes at all three detail levels from both sides, above the
garage and at the lobby. The integrated production preview passed desktop
and emulated phone selection at `#sky-calle50`. Both viewport sizes
were also inspected at `#street-calle50`.
