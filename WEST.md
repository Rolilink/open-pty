# Paitilla and El Dorado · checkpoint 08

Open **City tour & districts → Paitilla and El Dorado**. Each fragment
also works as a direct link on the local preview.

| Views | Scope |
| --- | --- |
| `#C2-cut`, `#C2-west`, `#C2-tube`, `#C2-east` | Paitilla cut, both entrances and the interior looking east |
| `#C2-israel`, `#C2-balboa` | Streets over the tunnel roof and the western viaducts |
| `#C2-megapolis`, `#C2-grid`, `#C2-link` | Tower, crown and elevated walkway from the hotel block |
| `#C3-amistad`, `#C3-under`, `#C3-toll` | El Dorado ramps, the boulevard below Norte and two open toll roofs |
| `#C3-dorado`, `#C3-entry`, `#C3-west` | Retail hall with both garage wings, east entrance and west arcade |

## Road evidence and limits

The [generator](scripts/west.py) walks the dated PBF with the same access,
barrier, one-way and turn checks as the Canal routes. The [layer](public/west.json)
includes 33 complete ways. Its eight traces have 265 directed edge visits.
The four remaining feeder ways are context. The previous full motorway
traces remain in [corredores.json](corredores.json). The two sets overlap
and their lengths should not be added. Distances below use local horizontal metres.

| Trace | Start → end OSM nodes | Length m |
| --- | --- | ---: |
| Sur outbound | 290300933 → 290301215 | 799.43 |
| Sur return | 290303141 → 5393062376 | 827.54 |
| Norte outbound | 324232919 → 324229968 | 4322.71 |
| Norte return | 324229862 → 324234435 | 5623.40 |
| Brostella | 1650120067 → 7372843405 | 336.44 |
| La Amistad | 634563304 → 5950116404 | 223.37 |
| Southbound exit | 957233583 → 634563520 | 325.85 |
| Southbound entry | 10280878636 → 634563257 | 204.64 |

The [outbound tube](https://www.openstreetmap.org/way/26488072) measures
219.02 m, the [return tube](https://www.openstreetmap.org/way/386415590)
225.76 m. Both have layer −1. Each follows its own curved axis, with
a shared estimated floor elevation of 6.55 m, 8.2 m pavement and a nominal
5.5 m opening. The model samples a 6.5% maximum grade along the approaches.
Calle Moisés Levy and Avenida Israel remain above the cut. The crossing
at La Amistad uses an estimated lower surface at 31.35 m and deck
at 40.5 m. Two OSM toll roofs, [west](https://www.openstreetmap.org/way/179183849)
and [east](https://www.openstreetmap.org/way/360123295), have open spans.
The hotel [footbridge](https://www.openstreetmap.org/way/661612253) uses
its 4 m minimum and 7 m top tags relative to the pad.

Road widths, grading, soil cover, canopy columns, retaining faces, lane paint,
lighting, shopfront bays on nine surrounding blocks, curbs, paved verges
and tree locations are illustrative.
Portal chevrons, wing walls, ceiling beam spacing, the olive roof finish,
pier geometry and embankments are model estimates. At Megapolis the
floor distribution, ribs, bays, colours and crown are estimates. El Dorado
uses 10 m satellite pixels for broad roof colours, with schematic seams
and door bays. Neither building reproduces brand signs or tenant logos.
Intermediate viaduct supports, detailed toll equipment, signs, drainage
and tunnel ventilation remain incomplete. Surface connections outside
the traces use generic roads. Some ramps and sidewalks have abrupt
transitions. These model checks cannot establish real-world clearance,
permitted travel, toll conditions or safe routes.

Geography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0 via the [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
dated 2026-12-26. [Terrain attribution](README.md) applies. The 1,015
generated crowns are within nine OSM wood or forest outlines near La
Amistad. Tests check roads, rail, buildings, water and exclusion polygons.

I visually compared these [Mapillary](MAPILLARY.md) frames in the public
viewer. Capture dates below follow the displayed dates. The images remain
with their contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
No images or textures were copied.

- [kaart_4, 2024-01-07](https://www.mapillary.com/app/?pKey=439977868665280)
  shows ceiling beams, concrete wall joints, a dashed divider and wall lighting.
  GPS places this interior view west of the OSM portal. It informed finishes only.
- [kaart_2, 2024-01-05](https://www.mapillary.com/app/?pKey=846978437229539)
  shows a concrete lintel and two rows of lights from the eastern approach.
- [jorge12, 2019-05-29](https://www.mapillary.com/app/?pKey=244792677420889)
  shows a divided roadway and dense roadside trees near the Norte crossing.
  The image alone does not establish present lane widths or deck grade.
- [kaartcam for Kaart, 2015-11-15](https://www.mapillary.com/app/?pKey=928258411282821)
  shows cylindrical columns and glazing at Megapolis. At El Dorado, [kaart_1,
  2024-01-07](https://www.mapillary.com/app/?pKey=1298855031074514)
  shows the entrance glazing and canopy. [kaart_2, 2024-01-06](https://www.mapillary.com/app/?pKey=689027206747472)
  shows the west street with blue-grey horizontal bands and red trim.

## Native assets

Both are original Blender 5.3.1 scenes. See [the common placement ledger](models/native.json)
and the [assembly conventions](EAST.md#native-scene-assembly). No export-only
objects are in either source. Each uncompressed GLB has four vertex-coloured
groups named for concrete, paint, glass and metal. The same local origins,
WGS84 projection and scale apply to all levels of detail.

| Scene | Ground m | Height above pad | Far / mid / near triangles | Raw GLB bytes |
| --- | ---: | --- | ---: | ---: |
| [Megapolis](models/skyline/megapolis.md) | 6.95 | 230 m OSM tag | 556 / 3240 / 9406 | 651940 |
| [El Dorado](models/casco/dorado.md) | 45.34 | 15.6 m estimate | 764 / 2548 / 9940 | 763932 |

The two new scenes use mesh names beginning with `Near ` for fine detail
and `Mid ` for intermediate detail. Other meshes persist at all levels.
The viewer keeps a loaded level through a small outward reversal, up to 8%
past the incoming distance. Failed requests retain a selectable lower level.

## Reproduce

Follow [the base build](README.md#rebuild-the-geography) and [Blender setup](EAST.md#rebuild-and-verify).
From the project root run

```sh
.cache/venv/bin/python -B scripts/west.py
.cache/venv/bin/python -B scripts/test_corredores.py
.venv-blender/bin/python -B models/skyline/megapolis.py
.venv-blender/bin/python -B models/casco/dorado.py
.venv-blender/bin/python -B scripts/check_blender.py
.venv-blender/bin/python -B scripts/native_lod.py
npm test
npm run build
npm run preview -- --port 4178
```

Use a second terminal for desktop and phone emulation in Chrome.

```sh
node scripts/inspect.mjs C2-cut C2-west C2-east C2-tube C2-israel C2-balboa \
  C3-amistad C3-under C3-toll C2-megapolis C3-dorado C2-grid C2-link C3-entry C3-west
node scripts/detail.mjs
```

The production viewer test covers all 15 stops in both viewports, including
click and tap cards for the two Blender sites. The road test samples 164,754
pavement points against terrain, both lanes through both bores and 12 lower
road crossings. Reopening and reimporting the five Blender assets gave equal
triangle counts and vertex deltas below 1 mm. The measured detail test on
the eastern Metro and airport circuit recorded 52 desktop frames and 48 phone frames.
CPU work through render submission at p95 was 18.6 ms desktop and 25 ms
emulated phone. Updates alone were 0.7 and 0.8 ms. These samples exclude
network time, async parsing and GPU completion. No physical phone or
cross-engine performance claim is made.


The two merge tests add 1,296 pavement rays across the full usable width
at n290301420 and n633472165. On screens below 720 px, the renderer now
hides distant street and building batches beyond 1,600 m at close zoom
using each mesh's full bounds. Visibility expands as the view zooms out.
Tiles stay cached and the default bay view retains its original distance.
The three heaviest initial mobile stops changed as follows.

| Emulated phone stop | Triangles before | Triangles after |
| --- | ---: | ---: |
| La Amistad underpass | 989176 | 781215 |
| El Dorado west | 950436 | 591728 |
| Megapolis tower | 820712 | 597428 |

These are submission counts for the sampled views. Distant objects may
appear as the camera crosses the visibility boundary. The app still
loads the same 2 km source tiles. The central mall roof is bright in
direct light and small surface seams remain near Avenida Israel.

One desktop walkway sample reached 237.7 ms during the release run.
Three repeat visits measured 6.6, 0.5 and 0.5 ms with fewer cached tiles.
That spike remains unexplained. In this view the connection to the
shopping centre is hard to distinguish and some paths look raised.
The west arcade also has a small hatched seam at the driveway.
