# Los Andes, Villa Lucre and Samaria · checkpoint 09

In **City tour & districts**, choose **San Miguelito and hillsides**.
Click a station roof for its height basis, stable ID and source links.

| Area | Views | Evidence and limits |
| --- | --- | --- |
| S3 | `#S3-andes`, `#S3-bus`, `#S3-avenue` | Los Andes, two Zona Paga shelters, the Transístmica lanes and three commercial frontages. The storefront divisions and colors are illustrative. |
| S4 | `#S4-lucre`, `#S4-entry`, `#S4-avenue` | Villa Lucre, the street stair and Domingo Díaz. The station is 1.25 km southeast of the residential work point, which stays at OSM n4701742032. |
| S2 | `#S2-ridge`, `#S2-climb`, `#S2-path` | Samaria stair network, w584345403 and w559221077. Housing footprints are sparse. |
| Rechecks | `#S1-transfer`, `#S1-viaduct`, `#N1-station`, `#S3-line`, `#C3-line` | Existing San Miguelito, Villa Zaita, Los Andes and 12 de Octubre views. |

## Native scenes

The [asset ledger](models/native.json) is the common placement source.
Both sites are original Blender builds. Open the editable scene in metres
with X east, Y north and Z up. Use [X, −Z, Y] from the viewer translation
below for a Blender city with the same origin. The GLBs already use X east,
Y up, Z south. Apply the listed translation once and keep unit scale.
The native files contain no export-only meshes. The two generators bake
four indexed, vertex-colored finish groups per GLB. Legacy JS stations
remain in the gradual rework queue.

| Scene and evidence | Viewer translation in m | Estimated height | Objects | Far / mid / near triangles | Raw GLB bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| [Los Andes](models/skyline/andes.md) · [source](models/skyline/andes.blend) | 1268.442, 57.50, −8758.676 | 22.65 m | 46 | 996 / 6708 / 20552 | 1469460 |
| [Villa Lucre](models/casco/lucre.md) · [source](models/casco/lucre.blend) | 4245.20, 12.94, −7425.79 | 23.20 m | 80 | 980 / 4356 / 15252 | 1180508 |

Both station heights, roof curves, trusses, colors, landings, stair counts,
gates and shelter bays are estimates. The rail level is a shared model
datum. The pale vault, roof lights and screens at Villa Lucre use José
Chuito’s [Line 2 platform photo, 19 February 2026](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_24_de_Diciembre_L2_-_2026_%28Andenes%29.jpg)
at 24 de Diciembre as an analogue. His [Los Andes façade](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025.jpg),
[entrance](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025_%282%29.jpg)
and [platforms](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Los_Andes_L1_-_2025_%28Andenes%29.jpg)
are dated 24 June 2025. These Commons references are
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The individual street-view credits below link to public Mapillary
observations under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Los Andes is leveled within 190 m of the anchor with a blend to 285 m.
Villa Lucre uses radii of 145 m and 235 m. Raw elevations at the anchors
were 57.499 m and 12.935 m before rounding to the ledger values.

The source notes include the WGS84 centers, geometric approximations,
dated references, creator credits and reconstruction tests. Blender 5.3.1
reopened both native files and reimported the GLBs with matching face
counts and zero measured vertex and area difference at verifier precision.
Both keep their roof heights at all three distances. Raw sizes are for
the standalone viewer. No downstream conversion or physical device test
is claimed for these assets.

## Geometry and street checks

Plan geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under ODbL 1.0 via [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html),
snapshot 2026-12-26. The 50 m surface follows the [base terrain credits](README.md).
The study areas are work packages. They do not assert district boundaries.

- [Los Andes w533186421](https://www.openstreetmap.org/way/533186421)
  replaces five building records including both shelters. Keep the east
  arcade w533186431 and elevated gallery w533186433 open under their
  roofs. The estimated 8 and 9.6 m carriageways use the local two and
  three lane tags on w1317721362 and w1317721365. With the generic 11 m
  width the drawn edges reached low station braces. [kaart_2, 2024-01-05](https://www.mapillary.com/app/?pKey=3738961409758684)
  shows paired round piers, a planted median, horizontal screening and
  a stair over the shelter. [macarrizo05, 2025-02-19](https://www.mapillary.com/app/?pKey=1995184360890598)
  shows the curving guideway and wooded roadside farther south. Vegetation
  there remains incomplete.
- [Villa Lucre w684868252](https://www.openstreetmap.org/way/684868252)
  replaces four buildings. The elevated crossing owns w1324872927 and
  its two stairs. The base extractor already omits stair ways. Ground
  paths w1324872926 and w1324872929 taper into the new sidewalk and
  southeast apron. The separate footbridge w1262271864 remains schematic.
  [kaart_1, 2024-01-07](https://www.mapillary.com/app/?pKey=1908406926288894)
  shows the red covered access and sidewalk. [kaart_2, 2024-01-05](https://www.mapillary.com/app/?pKey=733491965407450)
  shows the columns and an offset elevated structure. [kaart_4, 2024-01-07](https://www.mapillary.com/app/?pKey=1505838066636923)
  shows the roadway under the station. The separate [spur w684868251](https://www.openstreetmap.org/way/684868251)
  ends at n13181481649. Its last pier and end cap are estimates. These views cannot resolve the
  roof above the tracks. See the station notes for the Line 2 analogue.
- In Samaria, [the extractor](scripts/hills.py) retains whole eligible
  stair ways intersecting an 850 m circle around 9.051094, −79.494288.
  It checks way and node restrictions. Each of the 49 ways belongs to
  one tile and keeps all mapped bends. Total projected length is 2927.51 m.
  None has a step count. The renderer uses a 1.54 m indicative width,
  terrain-based subdivision and 2117 illustrative treads and landings.
  Nearly level stretches may appear as landings up to 4 m long. Paths
  can overlap the ends at junctions. It shades the slopes from the same elevation samples on both tile
  edges. [kaart_2, 2024-01-05](https://www.mapillary.com/app/?pKey=1765792780577649)
  shows low roadside frontage 83 m from the sample. Neither stair was
  identified in that frame. Inconclusive nearby image queries do not
  establish absence. Short branch w559221096 ends at n5394094231 in
  the extract, so there is no inferred continuation. No house was added from an image alone.
- At S1 two [west](https://www.mapillary.com/app/?pKey=3628054230766549)
  and [east](https://www.mapillary.com/app/?pKey=301211205883002) views
  by kaart_2 on 2024-01-05 face roadside properties. They cannot confirm
  interchange heights. At N1 [edward, 2026-05-27](https://www.mapillary.com/app/?pKey=1026141433307126)
  shows stairs, elevated crossing and round piers, consistent with the
  existing Villa Zaita station. Only viewer links are shared.

## Rebuild and audit

Use the [regional base](README.md#rebuild-the-geography) and
[Blender setup](EAST.md#rebuild-and-verify). Run from the project root.

```sh
.cache/venv/bin/python -B scripts/hills.py
.venv-blender/bin/python -B models/skyline/andes.py
.venv-blender/bin/python -B models/casco/lucre.py
.venv-blender/bin/python -B scripts/check_blender.py
.venv-blender/bin/python -B scripts/native_lod.py
PTY_DENSE_CHECK=1 npm test
.cache/venv/bin/python -B scripts/check.py
npm run build
npm run preview -- --port 4178
```

Run the browser checks in a second terminal with local Chrome.

```sh
node scripts/inspect.mjs S3-andes S4-lucre S3-bus S3-avenue S4-entry S4-avenue \
  S2-ridge S2-climb S2-path S1-transfer S1-viaduct N1-station S3-line C3-line
node scripts/detail.mjs
```

The dense check probes road centers, intermediate offsets and both edges
5 cm inside the rendered width every 60 cm on the selected roads near
the stations. From the estimated road surface, 2529 overhead hits at Los
Andes and 2276 at Villa Lucre gave minimum modeled gaps of 4.85 m and
5.54 m rounded down. Separate probes check the two path approaches within
25 mm of their landings. The train tests check both platforms at +12 m,
3.35 m slabs and at least 5.3 m above rail. These are model checks only.
Do not use them for navigation, accessibility or vehicle clearance.

Horizontal rays also check 43 lateral positions at three heights through
each Domingo Díaz carriageway. The branch endpoint, final support and
generic road separation have independent assertions.

The nine new views in production Chrome at 1280 × 800 and 390 × 844
reached 859912 and 448245 triangles respectively in the second settled
sample. Maximum sampled CPU submission times were 6.2 and 5.0 ms.
The wider recheck includes 831342 triangles for the phone C3 view.
The browser tests also visit both new stations at all three levels and
exercise failures at 24 de Diciembre. Missing GLB and mid-detail requests
retained the baked silhouettes and selectable fallback.

| Chrome run | Desktop frames | Desktop p95 submit | Emulated phone frames | Phone p95 submit |
| --- | ---: | ---: | ---: | ---: |
| Initial distance and failure exercise | 45 | 17.2 ms | 45 | 13.3 ms |
| Repeat with station checks before the trial | 49 | 21.2 ms | 44 | 22.8 ms |

These CPU times exclude GPU completion. They vary with cache state and
machine load. The second run exceeds a 16.7 ms frame budget at p95 on
both profiles. Keep upload cost, the 284 kB raw far-level JSON and the
C3 view in the loading pilot before broadening the asset index.
