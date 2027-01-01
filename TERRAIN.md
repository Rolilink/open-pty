# Elevation map and terrain checks · 16

The complete 70 × 54 km base map is available in [grid.json](public/relief/grid.json)
and [heights.bin](public/relief/heights.bin). OpenStreetMap supplies feature
locations. A separate surface model supplies elevation. Building heights
are relative to each site's base unless a source specifies otherwise.

## Read the map

From the repository root with the [pipeline dependencies](GUIDE.md),
export a GIS raster offline. This only needs the published grid and the
Python environment. It does not download imagery or change viewer assets.

```sh
.cache/venv/bin/python -B scripts/terrain.py --geotiff
```

The ignored output `.cache/open-pty-estimated-ground-50m.tif` has one float32 band
in metres, WGS 84 + EGM2008 height (EPSG:9518). Pixel centres are the
original grid nodes. The exporter checks the binary digest, CRS, opposite
corner centres and all 1,514,481 decimetre values after reopening. The map
precedes road cuts, platforms, decks and lock geometry. Zero is valid.
It carries source URLs, hashes, credits, licence and processing metadata.

To reproduce the published grid from both pinned source cells, run
`.cache/venv/bin/python -B scripts/terrain.py` without the flag.
The 16 rebuild reproduced SHA-256
`5f90b64baddbd9aaa1abb8e2cce21f91092c22d3f0b7d96c83f9ce3bff14377e`.
The peak rounded estimate is 986 m.

* [Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
  is a digital surface model (DSM). N09 W080 and N08 W080 have a
  one arc-second point spacing here, roughly 31 m. Their horizontal CRS
  is WGS 84 (EPSG:4326). Heights are orthometric metres relative to the
  EGM2008 geoid (EPSG:3855). This is distinct from a tide gauge or local
  engineering datum. The reader checks registration on both sides of 9° N.
* The local approximation uses X east = (longitude + 79.52) × 109967
  and Z south = (8.97 − latitude) × 110601. From X −24000 and Z −42000
  there are 1401 columns east and 1081 rows south at 50 m spacing.
  Read unsigned little-endian 16-bit decimetres, row by row.
* Each node takes the fifth lowest of 25 DSM samples around the nearest
  source point. Smooth the result with separable 1:2:1 weights on the
  grid. Where the source neighbourhood spans less than 0.2 m or the
  centre is zero, keep the centre. Clamp negatives to zero and round.
  This reduces roof and canopy returns but can lower genuine ridges,
  blur banks and retain some structures. Decimetres describe storage
  precision. There is no claim of decimetre accuracy or bare-earth survey.
  Future DTM candidates need verified open terms, ground classification,
  coverage, epoch and a documented transformation into the same datum.

## Viewer checks

Run `npm test` and follow the [inspection instructions](GUIDE.md#terrain-and-canal-crossings).
Use the same model pads, bridge ends, water anchors and ordered corridors
as [main.js](src/main.js) with [makeTerrain](src/relief.js) and
[cutTerrain](src/centenario.js). Fine 5 m cells interpolate edited ground.
They add no new measured detail. The following are checkpoint measurements.

* Compare every emitted terrain vertex with its elevation query. On 768
  tiles, all 1,922,205 vertices including repeats agreed within 0.01 mm.
  The earlier Balboa–Sur cut left 18 disagreements of up to 3.18 m near
  X 450, Z −1040 to −955. The fine cells now cover both urban blend areas.
* Compare edge heights by linear interpolation from both adjoining meshes
  every 5 m. The 1,465 shared edges gave 587,465 comparisons within
  0.01 mm. Another 43,010 checks on internal fine-to-coarse transitions
  agreed within the same tolerance. This measures consistency alone.
* These hill samples use the final viewer elevation at the centre and
  every 50 m on a square extending 500 m each way. All values are metres.

| Area | X, Z | Centre | Range |
| --- | --- | ---: | ---: |
| Samaria, San Miguelito | 2827, −8969 | 60.32 | 25.96–72.53 |
| Panamá Norte | −334, −13327 | 65.09 | 63.63–113.82 |
| Caimitillo | −3071, −21302 | 110.47 | 105.69–121.26 |
| Cerro Azul foothills | 13771, −18722 | 325.93 | 235.42–430.60 |
| Cerro Azul | 12322, −23644 | 705.13 | 581.34–734.22 |
| Altos de Cerro Azul | 13036, −27683 | 768.00 | 744.46–843.44 |

### Coast and Canal

Sample land edges every 15 m, skip tile boundaries and keep unique
nearest grid nodes within 800 m per window. Windows can overlap and
include armoured shores. The median filtered height was zero in each.
These maxima are separate statistics for each surface, in metres.

| Shore | X, Z | Nodes | DSM maximum | Base map maximum |
| --- | --- | ---: | ---: | ---: |
| Balboa | −670, −99 | 84 | 7.00 | 2.9 |
| Casco | −1650, 1960 | 109 | 13.17 | 5.5 |
| Paitilla | 254, −110 | 61 | 15.65 | 5.1 |
| Costa del Este | 6010, −4260 | 48 | 11.37 | 2.0 |

As of checkpoint 20, viewer grading raised four Balboa, three Casco
and seven Paitilla nodes more than
1 cm above the filtered base. Keep checking pad and road extents at
the coast. Do not use building tops to raise waterfront ground.

Interior grid samples in the clipped OSM Gatún polygon r1410768 include
canal reaches toward the Pacific. Its 2,152 points range from 7 to 28.8 m
with median 25 m. A single forced lake level would erase the descent.
Lago Miraflores r2314152 has median 15.5 m across 352 points. Alajuela
r1236001 has median 72.5 m across 9,826. At the two Río Chagres crossings
the 25.68 and 26.17 m base samples become 26 m in the viewer.

In the historical Miraflores model the two lanes each use five illustrative water surfaces.
From a 5.769 m anchor they descend from 16.82 to 6.40 m with different
intermediate offsets. Across 37,620 probes the smallest separation from
the edited terrain was 0.701 m. This check detects ground breaking through
the water. It gives no operating stages, water depth or freeboard.

### Crossings from Arraiján

The checks below describe the **historical structural meshes**. Their
widths, clearances and ground adjustments do not apply to the simplified
[road continuations in the current viewer](#checkpoint-28).

* **Américas** · `#Z2-west`, `#Z2-east`, `#Z2-channel`. Terrain at the
  west and east joins plus a 0.515 m road lift meets the estimated 36 and
  29 m deck ends within 1 mm. Adjacent ways 863696428 and 82106837
  reached sampled grades of 9.89% and 11.03%. These remain schematic.
  Downward rays at five positions across the 14.9 m pavement, within
  1 mm of each edge and at intervals up to 1 m along each segment,
  hit all 1,595 times with at least 0.33 m above edited ground.
  At X −4939.12, Z 2960.62 the modeled central soffit is 63.20 m above
  nominal zero and pavement 67 m. The visual ocean offset of −1.4 m
  leaves a 64.6 m display gap.
* **Centenario** · `#Z4-west`, `#Z4-east`, `#Z4-channel`. Four ties reach
  104 m exactly. On 147612759, 160390032, 147613374 and 147613375 sample
  five lateral positions edge to edge at intervals up to 1 m per segment.
  All 6,395 probes kept the road at least 0.76 m above edited ground.
  Maximum modeled segment grade was 6.52% rounded upward. At the midpoint
  of the first carriageway endpoint chord the model has a 106.49 m
  soffit and 110.49 m pavement. This gives 80.49 m above the assumed
  design water reference of 26 m. Water shading follows the 25.04 m
  terrain at this sample, giving a different visual gap of 81.45 m.

The following ground heights in metres show how much the filtering and
the viewer model differ. The base column already includes DSM filtering.
Bridge deck elevations remain independent of the terrain underneath.

| Join | Filtered base | Edited ground | Pavement |
| --- | ---: | ---: | ---: |
| Américas west | 17.57 | 35.485 | 36 |
| Américas east | 12.20 | 28.485 | 29 |
| Centenario west pair | 98.57 / 97.85 | 102.70 / 102.63 | 104 |
| Centenario east pair | 83.96 / 87.29 | 102.74 / 102.49 | 104 |

These are checks of a visualization. Neither crossing has surveyed
clearance or tide information for navigation.

## Validation record

The production build, 245 JavaScript tests, 13 geographic pipeline tests
and seven offline reference tests passed. Inspection covered 24 cameras
on desktop and in phone emulation. Single-frame timings cannot establish
a performance trend. Recheck the Américas bank objects and tidal flats
against open feature geometry before changing the shoreline.

## Credits

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
[Product licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)
and [source register](SOURCES.md). Feature geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0 via the 2026-12-26 Geofabrik Panama extract.

## 18 · Local foundations

The base raster and GIS export remain unchanged. The viewer fits a
5 m mesh locally at two sites. This is added geometry, with no additional
measured elevations. Refer to [native.json](models/native.json) for WGS84
origins, translations and exports. The positive Y axis is up.

* [San Francisco de Asís](models/casco/francisco.md) sits at
  (−1403.745, 4, 1861.059) m. The 4 m grade follows the mapped footprint
  through its long wing. A narrow transition leaves the centre of Teatro
  Nacional outside the adjustment. The east wall comes within about
  0.82 m of the tiled coastline. A plain vertical face closes the exposed
  terrain edge down to the ocean. Its material and depth are illustrative.
* [Pedro Miguel](models/skyline/pedro.md) sits at (−10173, 15, −5178) m.
  The 15 m foundation under the chambers is a modeling datum. Separate
  surfaces meet the two ends at 26 and 16.82 m. The side banks blend
  over 45 m and the ends over 55 m into the filtered grid. Generic rails
  are clipped at the model and the five through alignments resume on
  the approaches. A sixth track meets the northeast side. Dimensions
  and intermediate stages are estimates. Water shading beyond these
  transitions follows the existing relief. No operating levels, channel
  depths or access rights can be inferred.

[Foundations](src/foundations.js) and [banks](src/banks.js) use the same
local rotation as the lock model. Check the two chamber paths at lateral
offsets ±17, ±25 and ±33 m every 2 m from −194 to +218 m along the axis.
Across 1,242 interior rays and 24 sill probes no terrain or duplicate rail
obstruction was found. Minimum separation from the synthetic bed was
1.82 m. Twenty rail-top probes 8 cm outside the two ends were within
2 mm of the modeled tie heights. All 1,465 shared tile edges and 43,648
internal transition probes agreed within 0.01 mm. These are consistency
checks. They do not establish field accuracy.

Reopen the authored scenes and check the GLBs with the standard Blender
environment. To regenerate from scratch run the two model generators
documented in their folders first, preserving any manual edits.

```sh
.venv-blender/bin/python -B scripts/check_blender.py francisco pedro
.venv-blender/bin/python -B scripts/native_lod.py
node scripts/check_sources.mjs
npm test
npm run build
```

With the production preview serving port 4178, run
`node scripts/inspect.mjs H2-francisco H2-wing Z3-pedro Z3-gates Z3-upper`.

The final Blender checks matched both GLBs with zero vertex and area
deltas. The viewer passed 14 click or tap checks and eight simulated
load-failure selections, plus six repeat picks after the final mooring
post adjustment. The 245 JavaScript tests passed. On the upper and
Pacific-end cameras, initial desktop CPU submission samples reached
41.5 ms. Across 12 alternating warm zoom steps per camera and viewport,
median CPU submission was 0.7–1.1 ms. Median animation frame intervals
were still about 50 ms on desktop and 133 ms on the phone viewport in
headless Chrome. These are local emulation results. Smooth performance
on physical phones remains unverified.

## 20 · Lago Miraflores

The water texture used to follow the terrain. At the original 50 m
grid nodes inside the lake, modeled ground ranged from 8.2 to 21.4 m.
We now use a **static illustrative 16.82 m stage** between the modeled
sills. This is neither a measured lake elevation nor an operating level.
The two chamber groups retain their independent stages. The mapped
shoreline and two island holes are from
[OSM relation 2314152 v12](https://www.openstreetmap.org/relation/2314152/history/12).
See the [credits and database terms](SOURCES.md#checkpoint-20).

The original Copernicus GLO-30 DSM and the derived 50 m grid are
unchanged. Their vertical reference is EGM2008 (EPSG:3855), in metres.
The viewer estimates ground from that grid. No OSM `ele` points were
used. Without `ele:datum`, their vertical reference is unresolved.

The new mask sets vertices on a 10 m lattice to the model stage within
15 m of the lake, then blends over 30 m on land. The extra margin
covers intersecting triangles. This smooths small banks and islands.
The flat interior retains 50 m cells. Existing 5 m refinements stay
in use at the locks and the new visitor foundation. The Pedro Miguel
water strips meet the lake over a recessed bed. Two short surfaces
meet the Miraflores gate ends. Their small offsets suppress flicker.
The visitor pad follows the eight-corner footprint with an 8 m margin
and a further 13 m blend. The site elevation, gallery levels and
estimated 32 m height are independent quantities.

| Local verification | Result |
| --- | --- |
| Open lake, 5 m samples inside the relation | 56,496 at the model stage. Excluded 355 near the lock interfaces. |
| Six transects per approach, every 0.5 m | 1,836 samples within 1.6 cm of the stage |
| Miraflores chamber surfaces | All ten stages unchanged. Minimum gap to ground 0.70 m over 37,620 probes. This is visual clearance only. |
| Pedro Miguel | 1,266 checks and 20 tow rail ties within 2 mm |
| Terrain | 768 tiles, 1,465 shared edges and 47,542 refinement edge probes including endpoints passed. Another 2,255 local checks cover transitions between 5, 10 and 50 m spacing. |
| Roads | 169,380 samples on 38 ways, minimum clearance 6.9 cm. Service way w1113747655 uses bank grade across its owner tile boundary. The eastern bend w85687069 uses shorter segments and 8 cm extra rendering lift. |

The existing shore, bridge, Chagres, northern and eastern hill controls
were rechecked. No service way was promoted to public access. Off-site
steps remain separate and the chamber structures still require a new
independent source review.

From the project root with the pinned PBF and the documented Python
and Blender 5.3.1 environments, reproduce the changes with

```sh
.cache/venv/bin/python -B scripts/lake.py
.venv-blender/bin/python -B models/casco/mirador.py
.venv-blender/bin/python -B scripts/check_blender.py mirador
.venv-blender/bin/python -B scripts/native_lod.py
node scripts/check_sources.mjs
npm test
npm run build
npm run preview -- --port 4178
```

In a second terminal run
`node scripts/inspect.mjs Z3-lake Z3-inlet Z3-outlet Z3-visitor Z3-gallery Z3-lock Z3-gates`.
The new [editable visitor centre](models/casco/mirador.md) replaces
only w388289618. Its 6,892 triangles matched the reopened Blender
source with zero measured vertex or area difference. The older visitor
record remains in the frozen collection but cannot render or claim
the footprint. The active count stays at 61.

The 245 existing tests, eight desktop and phone picks and four forced
fallback picks passed. The final lake overview submitted 532,550
triangles in 56 calls on desktop and 460,114 in 46 calls in the phone
viewport. The latter rose by 6,164 triangles after the two road fixes.
The largest single CPU submission sample in the final captures was
13.6 ms on desktop. These captures use Chrome emulation and do not
measure sustained frame rate or physical phone performance.

### 24 · Avenida Perú

The two footprints share a local correction to the processed Copernicus
surface model. The unadjusted archive centroid was 17.70 m EGM2008 and
the Lotería centroid 13.89 m. Applying those values to both full blocks
would leave an implausible bank across the road. The estimated levels are
15.0 m at the archive and 14.8 m at the Lotería. There is no surveyed
ground control for either site. Both estimates refer to terrain. Building
heights are measured from each local base.

The archive fence and the Lotería parent outline are separated by at
least 28 m. Each outline keeps an 8 m apron. A 72 m smooth transition
combines the two grades with the original terrain. The fine mesh stops
on 50 m grid edges, within X −2100 to −1750 and Z 0 to 350. The grid
file is unchanged. [Tests](scripts/calidonia.test.js) sample the outer
edges and both building perimeters. Every metre along both segments of
Avenida Perú, the model checks the slope along and across the road.
We also sample Calle 31 and Calle 32 inside the fine grid. The table
shows the steepest absolute changes in the model at one-metre intervals,
including the edges of the road. The first segment of Avenida Perú has
a separate 3% regression limit for rise along the road.

| Road inside the fine grid | Maximum across | Maximum along |
| --- | ---: | ---: |
| Avenida Perú, segment 1 | 3.00% | 1.31% |
| Avenida Perú, segment 2 | 3.88% | 8.66% |
| Calle 31 Este | 7.71% | 13.90% |
| Calle 32 Este | 3.03% | 13.30% |

These are visual regression checks. They do not describe current road
conditions.

### 25 · Cinta Costera park in Calidonia

Ten [local grade controls](models/skyline/cinta.grades.json) sit in
tiles `-1_-1` and `-1_0`. Estimated ground levels range from 1.82 to
3.78 m EGM2008. The source remains the processed Copernicus WorldDEM-30
surface at the horizontal and vertical references above. Individual
court and pavilion aprons taper into the existing surface. The fine
grid has 5 m spacing. The 50 m height file and the coastline are
unchanged.

The pre-change suite passed 258 tests. To isolate the foundation change,
we compared the previous and current terrain functions at the same grid
coordinates using the same height file and native pads, with no extra
road cuts. The reference commit was `3a8004b`. Across 1,514,481 samples
at 50 m spacing, 34 heights changed by more than 0.00000001 m and 71
cells switched to finer spacing. The largest change was 2.333 m or less.
The canal, both canal bridge approaches, the lock steps, Gatún, Río
Chagres, Cerro Azul, Panamá Norte and San Miguelito lie outside the
changed controls. Heights and spacing outside those controls were
identical at every regional sample.

We also checked the two affected tiles and a 100 m margin on all sides
at 5 m spacing. Of 370,881 heights, 3,266 differed by more than the
same threshold, all inside the controls. At 2,805 positions spaced 5 m
apart along the shared seam and outer tile edges, each pair of samples
0.1 mm either side of the edge differed by less than 0.014 mm. This
tests numerical continuity, not physical survey accuracy.

[Export checks](scripts/east.test.js) limit the submerged breakwater to
a narrow strip beside w834011716. Only that apron may extend to −1.58 m,
0.18 m below the illustrated ocean level. [Path and bridge checks](scripts/cinta.test.js)
use the edited terrain. The [scene guide](models/skyline/cinta.md) records
the four crossing heights, ramp grades and minimum clearance above the
modeled pavement and markings.

## Avenida Balboa frontage · checkpoint 26

The northern Calidonia buildings keep the park's established grades.
The estimated Yacht Club datum of 6.03 m agrees with the unadjusted
ground sample of 6.0333 m at the projected centroid. The existing
88 m flat radius and 130 m blend limit remain, centred on the current
OSM projection. The office next door, Sky Residences and Balboa Point
meet the same datum. La Ensenada uses its lower local ground estimate
of 5.75 m. These are estimates on EGM2008, separate from building height.

[Local foundations](src/foundations.js) use each mapped perimeter
with 8 m of level margin and a 17 m taper, or 21 m at La Ensenada.
The profile uses the existing 5 m triangulation inside the selected
50 m cells. The source DSM, samples, coast and bridge geometry remain
unchanged. [Continuity tests](scripts/balboa.test.js) check each plot,
the 50 m boundaries on and around the block, street slopes and all
three park-side landing seams. [The GLB checks](scripts/east.test.js)
limit below-grade sidewalk returns to 0.63 m. The independent pavement
model uses the same sampler as the five adjacent park sections.

## Avenida Ecuador and southern Calidonia · checkpoint 27

The four new buildings share the neighbouring Rivage model grade of
6.08 m on EGM2008. [The foundation sampler](src/foundations.js) measures
distance to the four actual perimeters. It keeps 8 m of level margin
and blends back to the surrounding ground over another 22 m. The
refined area uses 5 m triangles within 50 m cells in X −1650 to −1350
and Z 150 to 450. It retains the earlier Rivage control. These are local
engineering estimates on the processed Copernicus surface.

The two landscape generators use [the same grid](scripts/cinta_ground.mjs).
The viewer samples each Ecuador carriageway at intervals up to 3 m.
Lane centrelines, source elevations, the coastline, channel and bridge
grades are unchanged. The [block tests](scripts/sur.test.js) check
parcel boundaries, changes across cell edges, road clearance and the
surfaces beneath pedestrians. The Blender crossing meets the first
ramp and both mapped crossing nodes, then tapers to the retained park
path. The road markings and island profile are illustrative. Building heights remain separate from
elevation. Street mesh spans include grade changes and buried edges.

## Checkpoint 28

The public viewer uses [13 ordinary crossing continuations](public/decks.json).
The [offline builder](scripts/verified_decks.py) checks the source PBF
and grid hashes before sampling the centre lines. The deck renderer and
the driving view share display profiles. All heights are model estimates
in metres in the local Y-up frame. The filtered 50 m surface uses EGM2008.
The illustrative sea is fixed at −1.4 m in the web and Godot samples.

- Puente de las Américas joins the west at 36 m, crests at 67 m and
  meets the east at 29 m. Two mapped walkways follow the profile.
  The east abutment uses a local transition out to 240 m. The western
  fill adjusts individual grid nodes to preserve the lower Vía Veracruz
  corridor. A circular fill there would cover the lower road.
- Puente Centenario joins the two approaches at 104 m. A shared
  110.5 m crest uses opposite station order on its two carriageways.
  Both sections meet the existing Vía Centenario driving route.
- The other continuations match their approach elevations and use
  small estimated crowns. The mapped endpoints take precedence over
  nominal widths or uniform lifts.

The fixed water, smoothed surface, roadway profile and clearance checks
support visual inspection only. Cables, trusses and structural surveys
are outside the scope of these meshes. See [source records](SOURCES.md#checkpoint-28).

## Checkpoint 29

Calidonia Oeste keeps the existing EGM2008 relief and all surrounding
road, bridge and water profiles. The filtered Copernicus GLO-30 surface
is an estimate of local ground. The [street plan](models/skyline/balboaoeste.plan.json)
includes source raster hashes, grid hash, full notices and the sampling
method. Heights below use metres and the same vertical datum throughout.

| Site | Ground range | Model base | Plinth top | Estimated height above base |
| --- | ---: | ---: | ---: | ---: |
| Balboa Office Center | 3.275–4.038 | 3.27 | 4.13 | 128 |
| The Sands | 4.450–4.807 | 4.44 | 4.95 | 121.6 |

The foundations absorb these small slopes. The [tests](scripts/oeste.test.js)
check outline vertices, internal grid nodes and intersections with the
50 m grid edges and diagonals. Horizontal rays check wall contact near
grade at intervals of at most one metre for all three detail levels.

The pavement follows the existing surface. Its 3.15734 m placement
is the lowest mesh elevation. The 5.92098 m vertical span includes
changes in grade, buried edges and lamp tops. The two short connections
ease into the model landings. Their lengths and elevations are [design
estimates](models/skyline/balboaoeste.md). Neither the terrain nor
these paths are surveyed.

## Checkpoint 30

The [Marañón plan](models/skyline/zonapaga.plan.json) records the two
Copernicus GLO-30 rasters, source and grid hashes, reference systems,
licence and notices. The filtered 50 m display grid uses estimated
local elevations in metres relative to EGM2008. This pass preserves
the surface, coastline, water and all road elevations.

| Site | Estimated ground range (filtered DSM) | Lowest model vertex | Highest model vertex (estimated) |
| --- | ---: | ---: | ---: |
| Bay View | 4.735–6.065 | 4.730 | 97.530 |
| Plaza del Pacífico | 4.478–5.057 | 4.470 | 20.470 |
| Zona Paga del Marañón | 6.380–6.916 | 6.348 | 9.812 |

The building plinths follow the lower end of each range. Their stone
landings meet different approach grades by using individual steps.
[Ray tests](scripts/maranon.test.js) check walls, treads and landings at
three levels of detail. The shelter's tagged 3 m is a height above
grade. Its total mesh span of 3.46352 m includes the change in grade
and buried edge. The waiting areas and clearances are illustrative.

The four Godot context blocks meet at X = −2000 and Z = 0. The exporter
cuts special road centre lines to those bounds, interpolating heights
at crossings. The [export check](scripts/check_exports.mjs) verifies
full terrain extents and permits verge width at a cut edge.

## Checkpoint 31

The [southern sports grounds](models/skyline/cintasur.md) use the same
5 m display mesh and local grade controls as checkpoint 25. The
Copernicus surface, interpolator, land boundary and water are unchanged.
Heights in metres below are illustrative EGM2008 model coordinates.

| Location | Estimated model ground | Surface or detail |
| --- | ---: | --- |
| Gazebo 1 centre | 3.100 | Floor 3.290, cap 9.910 |
| Atheyna Bylon footprint, highest corner | 1.820 | Landing 2.090, ridge cap 13.510 |
| Junction of w695054647 and w695054648 | 1.804 | Footway 2.149 |
| Deck viewpoint at X −1712.273, Z 826.110 | 3.888 | Grass 3.990, deck 10.589, eye 12.279 |

The training centre door is about 14.4 m from the path centreline.
The flared approach runs to just inside the existing paving edge.
The separate walk goes from the level landing to the local ground
plus 0.318 m. The junction path stands 0.345 m above local ground.
[Tests](scripts/cinta.test.js) sample the join at intervals up to
0.14 m in each of the three meshes. The deck viewpoint sits partway
along the first segment. Its height differs from the [midspan value](models/skyline/cinta.md#ground-and-bridge-checks).
Neither the crossing dimensions nor the resulting clearances are surveyed.

## Checkpoint 32

The [Calle 30–31 Este block](models/skyline/treinta.md) uses the same
Copernicus surface and local interpolation. No new building pads, terrain
adjustments or shoreline changes were made. The [tests](scripts/treinta.test.js)
sample vertices and grid crossings along each parcel and include the
interior nodes of the 50 m triangular relief mesh. These are estimated
metres in the local EGM2008 model.

| Building | Ground range | Model base | Foundation allowance | Entrance sill |
| --- | ---: | ---: | ---: | ---: |
| H2O | 4.804–6.087 | 4.800 | 1.30 | 5.64 |
| Daniela | 5.729–6.581 | 5.720 | 0.88 | 6.76 |

The [pavement generator](models/skyline/paseotreinta.py) interpolates
the road-side profile around a shared corner. The modelled slab starts
about 0.15 m below ground and eases towards each sill. Samples at the
outer lip of each doorway in the full mesh differ from the estimated
sill by less than 0.01 m. The [section notes](models/skyline/paseotreinta.md#the-narrow-point-at-daniela)
describe the clearance over the existing shoulder. Heights and kerb
dimensions are illustrative.

## Checkpoint 33

The [Calle 32 street model](models/skyline/paseo32.md) follows the
existing Copernicus-derived relief. It adds no terrain pads or edits.
Sampling the three outlines at the 50 m triangular grid boundaries and
interior grid nodes gives the following ranges in project metres above
EGM2008. Rounding is for verification and carries no survey precision.

| Footprint | Terrain range | Base | Maximum allowed burial | Estimated sill |
| --- | ---: | ---: | ---: | ---: |
| Balboa 32 · w1093272143 | 6.080–6.094 | 6.08 | 0.02 | 6.57 |
| Two levels · w1093272141 | 6.082–6.147 | 6.08 | 0.08 | 6.57 |
| One level · w1093272142 | 6.081–6.147 | 6.08 | 0.08 | 6.57 |

The sidewalk rises from local terrain at both ends to the estimated door
levels. Its lowest point is 5.93 m. The underside extends about 0.15 m
below the ground. Its steepest end taper is about 6.73%. The fitted
course closes the spaces between entrances. The [regression tests](scripts/calle32.test.js)
probe each opening and both sides of the paving joint at every detail level.
These model checks do not establish accessibility or drainage in the field.

The service drive keeps its centreline and 0.38 m display lift. A local
2.8 m display width prevents the 4 m service default cutting through the
building. No width or physical setback was surveyed.

## Checkpoint 34

The [Calidonia crossing and parking edge](models/skyline/balboa-access.md)
use the existing Copernicus-derived ground grid, with no new pads.
Every stored parking grid height and all nine crossing waypoints match
the published ground surface before viewer pads and cuts. The smoothed
DSM may retain effects of trees or elevated structures.
The service strip sits about 0.38 m above that ground in the renderer.
The parking surface follows it from below and meets the old path cap
at about 2.308 m above model datum. The bend 182.6 m along the park
walk is at 4.732 m. The branch follows a separate grade down to each
road surface. These are model heights and rendering clearances.
No gradient, kerb or accessibility measurement was available.

Run `node --test scripts/balboa_access.test.js` to check the joins
in the native GLBs and both lightweight representations.

## Checkpoint 35

[Parque Porras and La Exposición](models/skyline/exposicion.md) span
the seam at Z = 0 in the unchanged grid. Over the park the estimated
ground ranges from 15.029 to 18.783 m in EGM2008. It comes from the
Copernicus surface model and can include residual tree or roof effects.
The scene clips its surfaces to the ground triangles. Edited grades
of +0.39 m for paving and +0.32 m for lawn are display offsets.
No kerb height or wheelchair route is inferred.

| Footprint | Estimated grade range (m) | Model base (m) | Maximum depth rounded up (m) |
| --- | ---: | ---: | ---: |
| Palacio de España | 16.772–18.296 | 16.73 | 1.57 |
| Palacio Dr. Belisario Porras | 17.339–18.122 | 17.30 | 0.83 |
| Antiguo Palacio de Arte | 16.049–16.643 | 16.01 | 0.64 |
| Circular building | 16.932–17.129 | 16.89 | 0.24 |

Each plinth extends a few centimetres below the terrain minimum to
avoid a visible gap. The two steps inside the España threshold and
its 18.083 m landing are estimates. The end of the path tucks beneath
the landing. The [tests](scripts/exposicion.test.js) check the depth
on every footprint and the path surface at each detail level. No
height samples, water levels, terrain pads or bridge decks changed.

## Checkpoint 36

The [three Calle 42 buildings](models/skyline/calle42.md) use the
unchanged Copernicus-derived 50 m grid. Heights below are metres
relative to EGM2008. The ranges are estimates over the full rings
including terrain triangle intersections. This surface can retain
effects from structures and vegetation.

| Building | Before pads | Displayed ground | Base | Maximum embedment rounded up |
| --- | ---: | ---: | ---: | ---: |
| Marina Terraces | 7.167–7.426 | 6.750–6.754 | 6.71 | 0.05 |
| Nuovo | 7.567–8.443 | 6.750–8.403 | 6.71 | 1.70 |
| Aquazul | 7.985–8.899 | 7.985–8.899 | 7.94 | 0.96 |

The existing White Tower plateau targets 6.75 m within 82 m of its
origin and blends to the grid by 110 m. It influences Marina Terraces
and the eastern part of Nuovo. The [grade checks](scripts/calle42.test.js)
compare the underlying and displayed surfaces. All three bases extend
a few centimetres below their respective minima. No terrain samples,
pads or bridge levels changed. The estimated threshold levels and
street rendering offsets are separate from the terrain.

## Checkpoint 37

The [four apartment towers](models/skyline/vista.md) use the same
50 m grid of processed Copernicus surface heights. The ranges are
in metres relative to EGM2008. They include intersections between
the outlines and the triangles in the displayed terrain. The surface
can still contain effects from roofs and vegetation.

| Tower | Before pads | Displayed ground | Model base | Maximum embedment rounded up |
| --- | ---: | ---: | ---: | ---: |
| Vista Balboa | 7.173–7.530 | 6.030–6.532 | 5.99 | 0.55 |
| South Beach | 6.168–6.931 | 6.180–6.578 | 6.13 | 0.45 |
| Balboa Bay | 7.655–7.795 | 7.655–7.795 | 7.61 | 0.19 |
| Alexa | 7.791–7.884 | 7.791–7.884 | 7.75 | 0.14 |

The existing Yacht Club pad targets 6.03 m out to 88 m and blends
to the grid by 130 m. It affects Vista Balboa and South Beach. The
[tests](scripts/vista.test.js) compare both surfaces and sample the
entrance ramps inside each building. All ground and landing elevations
are estimates. No pad, raw terrain sample or crossing grade changed.

## Checkpoint 38

The [Calle 41 and Avenida Cuba scenes](models/skyline/bonanza.md)
use the existing processed Copernicus surface at 50 m spacing.
The range includes intersections of each outline with the terrain
triangles. All elevations below are metres relative to EGM2008.

| Site | Surface range | Model base | Maximum embedment rounded up | Estimated landing |
| --- | ---: | ---: | ---: | ---: |
| Bonanza Plaza | 10.243–12.577 | 10.20 | 2.38 | 12.10 |
| Torre Habana | 14.486–16.971 | 14.44 | 2.54 | 14.86 |
| Tarraco | 14.688–16.952 | 14.64 | 2.32 | 15.57 |
| Escuela Americana | 9.526–10.910 | 9.48 | 1.43 | 10.91 |

No pad changes these four ranges. Each level base extends down
to 4–5 cm below the sampled minimum. The uphill walls meet the
slope at different heights. The [tests](scripts/bonanza.test.js)
compare the ungraded and displayed ranges, the landing surfaces
and the three levels of model detail. Roofs and vegetation can
affect the elevation grid. These numbers describe the model only.

## Checkpoint 39

The [Hatillo block](models/skyline/hatillo.md) uses the existing
processed Copernicus elevation grid at 50 m spacing. For the three
sites, the outer rings and their intersections with the terrain
triangles give the following elevations in metres relative to
EGM2008. The existing site pads leave the ranges unchanged.

| Building | Surface range | Model base | Maximum embedment rounded up | Estimated landing |
| --- | ---: | ---: | ---: | ---: |
| P.H. Hatillo | 11.303–15.064 | 11.26 | 3.81 | 14.51 |
| Gorgas faculty building | 12.046–13.518 | 12.00 | 1.52 | 12.39 |
| Hotel Latino | 12.866–14.080 | 12.82 | 1.27 | 14.09 |

The municipal courtyard lies inside the range of the outer shell.
The slope spans 3.76 m across the site. The base extends into the
ground, including uphill, without flattening the block. The
[model tests](scripts/hatillo.test.js) check heights and the
[shared probes](scripts/block_checks.mjs) trace each threshold.
These estimates inherit surface effects from roofs and vegetation.

## Checkpoint 40

The [Cristo Rey block](models/skyline/cristorey.md) uses the same
50 m grid processed from the Copernicus surface model. Elevations
below are in metres relative to EGM2008. Each range includes
intersections with the edges of the terrain triangles. Existing
site pads have no effect on these four ranges.

| Building | Surface range | Model base | Maximum embedment rounded up | Estimated landing |
| --- | ---: | ---: | ---: | ---: |
| Iglesia Cristo Rey | 8.966–10.198 | 8.92 | 1.28 | 9.81 |
| Escuela Latinoamericana | 9.797–10.464 | 9.75 | 0.72 | 10.47 |
| Laboratorio Central | 10.084–10.788 | 10.04 | 0.75 | 10.55 |
| Corner building | 9.776–10.532 | 9.73 | 0.81 | 10.40 |

No ground was flattened. Each plinth extends into the slope. The
[threshold tests](scripts/cristorey.test.js) sample all four approaches
to the door plane at all three detail levels. Building and vegetation
returns in the source grid may bias street elevations. The smooth
entrance ramps are model choices and do not establish accessibility.

## Checkpoint 41

The [three towers](models/skyline/mundial.md) sit on the existing 50 m
terrain triangles. Heights are metres relative to EGM2008. Compare the
raw Copernicus surface with the displayed ground, which already blends
nearby site pads. No new leveling was applied. The model base is just
below the lowest displayed surface under the footprint.

| Building | Raw grid range | Displayed range | Base | Max embedment rounded up | Estimated landing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Torre Mundial | 5.714–6.781 | 6.214–6.740 | 6.17 | 0.57 | 6.74 |
| Supreme Storage | 7.158–7.361 | 6.255–6.692 | 6.21 | 0.49 | 6.70 |
| Anayansi | 6.048–6.488 | 6.086–6.437 | 6.04 | 0.40 | 6.44 |

Using the raw grid for the Supreme Storage entry would put it above
the displayed street. The [checks](scripts/mundial.test.js) sample the
ground at outline vertices and triangle boundaries, then follow the
approach from the entrance line to the door in each detail level.
The grid can include vegetation and roofs. The ramps and displayed
grades are estimates and do not establish accessibility.

## Checkpoint 42

The [Perejil buildings](models/skyline/bellavista.md) stand on existing
50 m terrain triangles. Heights in metres refer to EGM2008. The raw
grid and displayed ranges agree on these three sites. No new pads
were added. Each model starts about 4 cm below the lowest sampled
ground within its footprint.

| Building | Ground range | Base | Max embedment rounded up | Estimated landing |
| --- | ---: | ---: | ---: | ---: |
| P.H. Bella Vista | 22.671–24.138 | 22.63 | 1.51 | 23.73 |
| Condominio Carmana | 25.043–27.806 | 25.00 | 2.81 | 25.63 |
| P.H. Connie | 24.261–25.718 | 24.22 | 1.50 | 24.97 |

Carmana has 2.76 m of relief across its footprint. Its estimated
entrance follows the lower side. The [checks](scripts/perejil.test.js)
evaluate vertices and crossings of triangle boundaries, then follow
each ramp from the street-facing wall to its doorway at all three
detail levels. The surface may contain vegetation and roofs.
It cannot verify the grade or accessibility of an entrance.

## Checkpoint 43

All three [medical buildings](models/skyline/nacional.md) use existing
terrain triangles. The raw 50 m grid and displayed ground ranges agree
over these footprints. Heights in metres refer to EGM2008.

| Building | Ground range | Model base | Max embedment rounded up | Estimated landing |
| --- | ---: | ---: | ---: | ---: |
| Clínica Bella Vista | 18.053–20.378 | 18.01 | 2.37 | 18.60 |
| Centro Médico Integral | 8.333–9.513 | 8.29 | 1.23 | 8.67 |
| Hospital Nacional | 9.041–12.259 | 9.00 | 3.26 | 12.26 |

The ground under Hospital Nacional rises 3.22 m across the footprint.
The model follows the higher ground at its assumed entrance. More
of the plinth shows on the opposite side. The [checks](scripts/hospital.test.js)
follow the ramp to the door after each reduction in detail. Copernicus
is a surface model that can include roofs and trees. The estimated
entrance, slope and landing give no guidance about real access.

## Checkpoint 44

The [four buildings](models/skyline/nino.md) use the displayed terrain
in tile `-1_0`. All figures are metres. Elevations use EGM2008.
The foundation depth rounds the difference between the highest
displayed ground and the model base up to the next centimetre.

| Building | Raw grid range | Displayed range | Base | Depth | Estimated landing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hospital Maternidad | 6.662–7.362 | 6.662–7.362 | 6.62 | 0.75 | 7.37 |
| Hospital del Niño | 6.231–6.632 | 6.156–6.632 | 6.11 | 0.53 | 6.64 |
| Escuela Panamá | 6.049–7.138 | 6.076–6.115 | 6.03 | 0.09 | 6.20 |
| Hotel Innfiniti | 7.843–8.053 | 6.683–8.012 | 6.64 | 1.38 | 7.75 |

The school and hotel are close to existing terrain adjustments. Using
the raw 50 m surface model would put the low end of the hotel more
than a metre above the displayed ground. The [checks](scripts/calle34.test.js)
sample the actual ground triangles and the approach to every door in
each detail tier. The existing grid, terrain adjustments and credit
are unchanged. Heights and access features are estimates.

## Checkpoint 45

The [three residences](models/skyline/ecuadoroeste.md) use the displayed
surface in `-1_0`. All values are metres. Elevations use EGM2008. Depth
includes the buried portion of the foundation at the high end.

| Building | Raw grid range | Displayed range | Base | Depth | Estimated landing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Las Dunas | 7.803–8.090 | 7.338–8.068 | 7.29 | 0.78 | 8.07 |
| Turístico Cancún | 7.999–8.207 | 7.897–8.207 | 7.85 | 0.36 | 8.25 |
| Residencial México | 7.843–8.325 | 7.843–8.325 | 7.80 | 0.53 | 8.33 |

The [Ecuador median](models/skyline/ecuadoroeste.py) uses a local base
of 6.88 m. Raised turf sits about 0.54 m above displayed ground and the
pavement about 0.425 m above it. The generator intersects the top and
bottom faces with the terrain triangles to verify contact. The lowest
palm foliage clears the highest nominal pavement in this plot by more
than 7.36 m in all three meshes. These model estimates cannot establish
clearance for travel. The DEM and grade adjustments are unchanged.

## Checkpoint 46

The [Don Bosco block](models/skyline/basilica.md) crosses the western
edge of `-1_-1` into `-2_-1`. The displayed ground equals the raw grid
on these four outlines. Values use metres relative to EGM2008. The
depth column bounds the buried foundation at the high point.

| Site | Terrain range | Base | Depth | Estimated landing |
| --- | ---: | ---: | ---: | ---: |
| Basílica Don Bosco | 16.669–20.276 | 16.62 | 3.66 | 20.22 |
| Edificio Central | 20.611–20.907 | 20.57 | 0.34 | 20.91 |
| La Granja | 16.648–20.383 | 16.60 | 3.79 | 20.39 |
| Saloon | 20.029–20.585 | 19.98 | 0.61 | 20.59 |

The [bell tower](https://www.openstreetmap.org/way/1490874655/history/3)
stands on a patch between 19.394 and 19.704 m. Its mapped 30 m height
above an estimated local grade of 19.55 m places the cornice at
49.55 m EGM2008. The model measures 32.93 m above its lower base.
A 30 m extrusion of the entire church would misplace the tower top
and all seven surrounding roofs. No terrain samples were edited.

## Avenida Balboa and Calle 43 · checkpoint 47

The [six plans](AVENIDAS.md#avenida-balboa-and-calles-4243--checkpoint-47)
sample the existing adjusted Copernicus grid at the corners and at
intervals of at most 25 cm along each mapped outline. The recorded
extrema are samples. Each flat underside starts at least 11 cm below
the lowest perimeter sample, with an allowance at the high side.
The BAC approach connects the estimated bank threshold to the driveway
surface. No grid, datum, pad or water treatment changed.

## Eastern Avenida Balboa · checkpoint 48

The [twelve buildings](AVENIDAS.md#eastern-avenida-balboa--checkpoint-48)
use perimeter samples on the existing adjusted Copernicus grid at
intervals of at most 25 cm. No terrain pads were added. BICSA has a
3.44 m range along its perimeter. Both Los Delfines scenes stay in their
original western tile, with continuous terrain underneath their east
corners. The height basis in each plan is separate from the surface model.

## San Miguelito and Panamá Norte

The original 50 m surface uses broad local filtering. It loses narrow ridges in the northern hills. The district layer reuses the pinned Copernicus GLO-30 tile N09 and the same EGM2008 vertical datum. It blends the smaller neighbourhood estimate toward the existing surface near the outer boundary. It limits the effect of rooftops near mapped housing. All three axes use metres at the same scale.

The original sample spacing is one arc second, about 31 m here. The 25 m display grid stores signed decimetre differences from the original triangles. It adds no independent measurements. Airborne surface heights can include trees or roofs. A wall, retaining step or kerb often falls between samples. The model cannot establish surveyed access grades or flood levels.

The viewer adds these differences before station pads, reservoir levels and the road and stream cuts. The Blender sampler uses the same code. Godot receives the resulting terrain triangles. Adjacent cells use a common diagonal. The new layer tapers out at the edge of the study area.

| San Miguelito check | OSM elevation | Previous ground | Updated ground |
| --- | ---: | ---: | ---: |
| [Ventana](https://www.openstreetmap.org/node/7804855345) | 261 m | 227.9 m | 261.7 m |
| [Sonsonate](https://www.openstreetmap.org/node/13227444412) | 222 m | 203.1 m | 217.4 m |
| [Oscuro](https://www.openstreetmap.org/node/14454381453) | 232 m | 199.5 m | 222.1 m |
| [Yanaso](https://www.openstreetmap.org/node/14454381454) | 209 m | 158.4 m | 211.5 m |
| [La Santa Cruz Los Andes](https://www.openstreetmap.org/node/13206468871) | 111 m | 107.5 m | 135.0 m |

The four summit tags give a mean absolute difference of 4.4 m, previously 33.8 m. None was used to fit the model. The cross is a separate structure tag. Its 24 m difference remains unresolved. None of these checks establishes absolute accuracy in Panamá Norte.

With the pinned local files and geospatial dependencies available, run `python scripts/district_terrain.py` to verify the bytes and metadata. Use `--write` only when rebuilding. Then regenerate affected building grades and recheck station contacts, stair treads and horizons with `node --test scripts/district_relief.test.js scripts/district_streets.test.js scripts/metro.test.js`.

The [district manifest](public/relief/districts.json) includes the raw input record, hashes, source terms, credit and disclaimer. The [land-cover source](NORTH.md) is ESA WorldCover 2021 v200. A 20 m class cell colors the ground and can seed a representative crown in wooded areas. A class cell cannot locate an individual house or tree.
