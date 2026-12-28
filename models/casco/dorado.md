# Supercentro El Dorado · C3

[Editable Blender scene](dorado.blend) · [Viewer GLB](dorado.glb) ·
[Generator](dorado.py) · [Tests](dorado.test.js)

## Placement

Set the origin at grade at **9.008839839, −79.535471187**. It is the centre of
the enclosing circle of the original retail building, before adding the two
garage wings. City coordinates are **X −1701.32, Z −4295.725 m**. The ground
pad and all roads belong to the viewer. The assembled model extends 191.81 m
from the origin, within the 246 m terrain anchor (includes grid interpolation margin). The Blender scene uses metres with
X east, Y north, Z up. The GLB uses X east, Y up, Z south. Both include the
13.853° plan rotation. No additional yaw or scale is needed.

Replace three buildings in tile `-1_-3`. All are from the local 26 December
2026 [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

| OSM outline | Mapped use | Levels | Approximate plan area |
| --- | --- | ---: | ---: |
| [w152179816](https://www.openstreetmap.org/way/152179816) | Retail hall | 2 | 37,990 m² |
| [w1280672116](https://www.openstreetmap.org/way/1280672116) | North parking | 3 | 5,078 m² |
| [w1280672120](https://www.openstreetmap.org/way/1280672120) | South parking | 3 | 5,528 m² |

The garage wings share walls with the mall. The separate
[P.H. Dorado Mall](https://www.openstreetmap.org/way/1280672108) remains in
the city layer. The main door is recessed behind the
[east entrance node](https://www.openstreetmap.org/node/12195578380),
aligned with the [mapped pedestrian crossing](https://www.openstreetmap.org/way/1317706391).
The model leaves the [north access](https://www.openstreetmap.org/way/1266232709),
[south access](https://www.openstreetmap.org/way/1280672119) and
[loading court](https://www.openstreetmap.org/way/1349355180) open at grade.
The ground floor steps back along the [west alley](https://www.openstreetmap.org/way/152179557).

## Evidence and interpretation

**15.60 m is a model estimate.** None of the three outlines has a metric
height tag. The two retail levels use approximately 4.8 m each, with higher
roof spans and a 12.61 m street fascia. The three garage levels use
approximately 3.4 m each plus roof and parapet, reaching 11.42 m. The
entrance has an estimated raised parapet above the adjoining shops.
The roof pitches, seam pattern, bay spacing, door count, portal depths and
service details are schematic. The model omits tenant names, logos and interiors.

- The lead's observation of the [east entrance, 7 January 2024](https://www.mapillary.com/app/?pKey=1298855031074514)
  by [kaart_1](https://www.mapillary.com/app/user/kaart_1) informed the
  glazed atrium, silver uprights, shallow dark canopy, blue storefront
  glazing, tan piers, dark louvres, red fascia and blank banner panel.
- The lead's observation of the [west street, 6 January 2024](https://www.mapillary.com/app/?pKey=689027206747472)
  by [kaart_2](https://www.mapillary.com/app/user/kaart_2) informed the
  horizontal blue-grey bands, red trims and green glazing. Both observations
  refer to [Mapillary CC BY-SA imagery](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data).
- BaironTPRG, [third-floor parking entrance detail, 30 June 2024](https://commons.wikimedia.org/wiki/File:Logotipo_de_Cin%C3%A9polis_en_entrada_de_estacionamiento.png),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This close view
  supports light panel cladding and horizontal reveals. It does not establish
  the overall elevation.
- Contains modified Copernicus Sentinel data 2026. True-colour samples from
  Sentinel-2 Collection 1 L2A tile 17PPK on
  [14 March](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2C_T17PPK_20260314T154854_L2A)
  and [3 April](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2C_T17PPK_20260403T154811_L2A)
  informed the broad pale central spans and reddish end zones. At 10 m per
  pixel these samples cannot establish individual roof features. Accessed
  28 December 2026 via [Sentinel-2 Cloud-Optimized GeoTIFFs on AWS](https://registry.opendata.aws/sentinel-2-l2a-cogs/).
  No imagery was traced, saved or embedded.

## Authoring and validation

Run from the repository root with the existing Python 3.13 environment and
Blender Foundation bpy 5.3.1. Regeneration replaces both authored assets.

```sh
.venv-blender/bin/python -B models/casco/dorado.py
node --test models/casco/dorado.test.js
```

The native scene contains 117 named mesh parts in five collections with
24 finishes. Diffuse colours match the unlinked Principled base colours.
The generator creates direct geometry without live modifiers. It disables
backups and previews, reopens the native file, verifies manifold edges and
exports four vertex-coloured batches for concrete, glass, metal and paint.
Glass uses an opaque tint. Re-importing the self-contained GLB gave matching
triangles at 0.1 mm rounding, bounds, area and palette. Both files passed
the workstation path and account-name checks.

| Viewer level | Native parts retained | Triangles | Peak |
| --- | --- | ---: | ---: |
| Far | Unprefixed parts | 764 | 15.60 m |
| Mid | Unprefixed and `Mid ` | 2,548 | 15.60 m |
| Near | All, including `Near ` | 9,940 | 15.60 m |

A separate union of projected mesh triangles gave **98.86% intersection
over union** against the three PBF outlines. Projecting triangles with
all three vertices at least 9 m high gave 99.74% coverage of the near
roof by the far model. The Three.js tests check the exported triangles,
material groups, metric axes, PBF control points, clear approaches, canopy
and door alignment. The integrated `#C3-dorado` and `#C3-entry` views were
inspected on desktop and at 390 × 844 with no saved captures.
