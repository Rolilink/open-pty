# Pacora and Cerro Azul · checkpoint 11

Under **City tour & districts**, select **Pacora and Cerro Azul**.
The E4 Pacora center remains [n931383178](https://www.openstreetmap.org/node/931383178).
The crossings and foothills are separate inspection windows. Their names
describe the locations sampled, without defining administrative boundaries.

| Stops | What to inspect |
| --- | --- |
| `#E4-pacora`, `#E4-west`, `#E4-east`, `#E4-path` | Two one-way bridges and the adjacent footway, including both sidewalk joins |
| `#E4-senora`, `#E4-asphalt` | Two-way bridge over Río Señora east of Las Garzas |
| `#E4-cabobre` | Calle San Martín over Río Cabobre downstream from the Río Utivé junction |
| `#E4-garzas`, `#E4-foot`, `#E4-azul`, `#E4-altos` | Las Garzas and three distinct highland samples |
| `#E4`, `#E4-1`, `#E4-2` | Existing Pacora overview and two streets |

## Original Blender sources

Both scenes are editable local meshes in metres. X is east, Y north,
Z up. Translate the Blender source by [X, −Z, Y] using the viewer
coordinates below. The self-contained GLBs have X east, Y up, Z south.
Use translation only. Both source scenes omit export-only objects.
See [the common ledger](models/native.json) for latitude, longitude,
ownership and source links. No level pad is applied beneath either river.

| Source and construction notes | Viewer XYZ in m | Estimated top ASL | Named meshes | Far / mid / near triangles | GLB bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| [Pacora](models/skyline/pacora.blend) · [notes](models/skyline/pacora.md) | 26678.165, 6, −14568.735 | 14.40 m | 39 | 845 / 3915 / 6683 | 471928 |
| [Señora](models/casco/senora.blend) · [notes](models/casco/senora.md) | 32262.25, 18, −16965.875 | 26.15 m | 44 | 468 / 2784 / 4824 | 330620 |

Blender 5.3.1 reopened both native files. GLB reimports matched triangle
counts, area and positions at verifier precision. Each export uses four
named material groups with vertex colors. The host draws the Cabobre
crossing as a generic road span. Deck grades, vertical datums, widths,
railings, spans, columns, paint and finishes are estimates. No navigation,
engineering clearance or downstream engine compatibility is claimed.

## Plan data and direction

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via
[Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
on 2026-12-26. [The generator](scripts/pacora.py) checks direction,
general motor access, mapped turn restrictions and barriers using the
cached PBF. These are short traces through the adjacent junctions.
They do not establish end-to-end connectivity through the province.

| Crossing | OSM way | Checked direction | Trace in projected metres |
| --- | --- | --- | ---: |
| Río Pacora | [173470530](https://www.openstreetmap.org/way/173470530) | east | 585.49 |
| Río Pacora | [473924313](https://www.openstreetmap.org/way/473924313) | west | 1010.72 |
| Río Señora | [603137820](https://www.openstreetmap.org/way/603137820) | each direction | 761.56 |
| Río Cabobre | [147076695](https://www.openstreetmap.org/way/147076695) | each direction | 365.28 |

The two 9.2 m Pacora carriageways meet their west and east approaches at
12 and 13 m ASL. The [south walkway](https://www.openstreetmap.org/way/1454375273)
sits 14 cm higher. Its skewed concrete ends connect to w1454375274
and w1454375272. These OSM footway axes continue into the road. The
raised concrete ends at the shoulder, 3.89 m from the road axis. The
shared pavement carries the remainder. The full-link test checks both
surfaces at 211 sections with 19 lateral samples per path. The 10 m Señora road meets both approaches at 25 m.
Twelve approach ways use estimated profiles over up to 540 m from
each deck. Longer continuations retain their IDs in 54 streamed pieces.

The Pacora surface is locally set to 7 m on mapped water. The two
line-only samples use the mapped [Río Señora](https://www.openstreetmap.org/way/603137813)
and [Río Cabobre](https://www.openstreetmap.org/way/831070967) axes over
700 and 440 m, respectively. Widths of 10 and 15 m, banks, a 0.3%
descent, and water levels of 19 and 37 m near the crossings are estimates.
These reaches end at their sampling limits. Sidewall tones, approach
markings and abrupt roadside slopes remain schematic. The Pacora path
landings broaden at the staggered deck ends.

## Relief and cover

The [50 m Copernicus grid](README.md#rebuild-the-geography) is coarse in
the hills. Within 480 m of four sample points the viewer subdivides the
pavement on 80 pieces of 79 intersecting ways. The generator fits 64 shared terrain
vertices to reduce excessive apparent grades, limiting each correction
to 8 m. The original DEM stays unchanged. The soft target is 20%.
The following peak absolute grades use relief along mapped centerlines
at intervals no greater than 2 m within 350 m of each point. Real grades
are unknown. The outer 350–500 m band is checked separately.

| OSM sample | Length tested | Raw peak | Adjusted peak |
| --- | ---: | ---: | ---: |
| [Las Garzas](https://www.openstreetmap.org/node/7779694072) | 4435 m | 13.2% | 13.2% |
| [Cerro Azul foothills](https://www.openstreetmap.org/node/7781618131) | 831 m | 29.5% | 20.0% |
| [Cerro Azul highlands](https://www.openstreetmap.org/node/7781607367) | 2133 m | 47.8% | 30.1% |
| [Altos de Cerro Azul](https://www.openstreetmap.org/node/7781660230) | 2434 m | 20.4% | 19.9% |

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
Zanaga et al., [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [reader](scripts/worldcover.py)
uses the same single classification raster as [checkpoint 10](NORTH.md).
Seven windows combine class 10 with OSM woods, excluding mapped development,
pavement, buildings and water. The 20,901 generated trees occupy 14 files.
2,227 centers lie in OSM woodland and 20,892 in class 10, with overlap.
Crown dimensions and positions are estimates. Coverage ends abruptly.
Mapped housing is sparse in Las Garzas and the highlands.

Public Mapillary observations under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
are limited to the following checks in the public viewer.

- [kaart_1, 2024-01-08](https://www.mapillary.com/app/?pKey=998453264954477)
  shows concrete barriers, a metal top rail, faded lane paint and utility
  wires at Pacora.
- [victorjr30, 2020-12-16](https://www.mapillary.com/app/?pKey=845165569691620)
  shows a low concrete edge, worn asphalt, roadside trees and poles at
  Río Señora. Utility lines remain unmodeled at both sites.

The nearby 100 m metadata samples for the two bridges found 241 and 13
image IDs. Las Garzas, Cabobre and the supplemental mountain queries
were inconclusive. Missing layers cannot establish absence. No images
or coverage tiles are distributed.

## Rebuild and verify

After the [base setup](README.md#rebuild-the-geography) and
[Blender setup](EAST.md#rebuild-and-verify), run from the repository root.

```sh
.cache/venv/bin/python -B scripts/worldcover.py
.cache/venv/bin/python -B scripts/pacora.py
.cache/venv/bin/python -B scripts/test_pacora.py
.venv-blender/bin/python -B models/skyline/pacora.py
.venv-blender/bin/python -B models/casco/senora.py
.venv-blender/bin/python -B scripts/check_blender.py
.venv-blender/bin/python -B scripts/native_lod.py
PTY_DENSE_CHECK=1 npm test
npm run build
npm run preview -- --port 4178
```

In a second terminal with Chrome installed run

```sh
node scripts/inspect.mjs E4-pacora E4-path E4-west E4-east E4-senora E4-asphalt \
  E4-garzas E4-cabobre E4-foot E4-azul E4-altos E4 E4-1 E4-2
node scripts/detail.mjs
```

## Release checks

All 224 Node tests and 17 Python tests passed. The regional audit
covered 768 source tiles. The production Chrome inspection covered 14
stops at 1280 × 800 and 390 × 844, including both bridge selections at
each size. The 14 settled views peaked at 53 calls and 419,993 triangles
on desktop and 38 calls and 331,191 triangles on the emulated phone.
Maximum sampled CPU submission times were 9.8 and 3.7 ms respectively.

The separate distance test exercised six native sites at three levels on
both layouts. The 24 de Diciembre trial includes failed requests and a
fallback silhouette. In its 50 desktop and 42 phone frames the p95 CPU
submission times were 16.6 and 21.6 ms, with peaks of 36.3 and 41.1 ms.
These are development-machine measurements. Physical phone frame rates
and GPU cost remain unknown. Vite warns about the large entry chunk.
The eleven far models total about 359 kB before compression.
