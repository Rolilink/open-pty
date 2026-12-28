# 14 · High-rise districts

Choose **City tour & districts → High-rise districts**. The overview
and street pairs use the six suffixes listed in [QUEUE](QUEUE.md).
For example, open [Santa María](http://127.0.0.1:4178/#sky-santa)
or [its podium](http://127.0.0.1:4178/#street-santa). Street cameras
start 4 m above the estimated local terrain. They are inspection views,
not calibrated photography. Select a façade for the source of its height.

## Four native Blender sites

[The assembly ledger](models/native.json) gives WGS84 anchors, projected
XYZ in metres, ground estimates, pad radii, replacements and links.
Each site has an editable Blender source with named parts, materials
and collections. No export-only mesh is saved in these scenes. Translate
once with no additional rotation. Blender uses X east, Y north and Z up.
Exports use X east, Y up and Z south. These are original models. No image
textures or third-party meshes were imported.

| Site and evidence | XYZ ground | Above ground | Far / middle / full triangles |
| --- | --- | --- | --- |
| [YOO Panamá](models/casco/yoo.md) · [credits](models/casco/yoo.sources.json) | −385.406, 5.10, −715.897 | OSM 247 m, 78 levels | 708 / 4,612 / 13,940 |
| [Torre Global Bank](models/skyline/globalbank.md) · [credits](models/skyline/globalbank.sources.json) | 380.960, 8.41, −1526.435 | OSM 176 m, garage and floor distribution estimated | 733 / 4,477 / 9,463 |
| [Condominio Punta Roca](models/casco/roca.md) · [credits](models/casco/roca.sources.json) | 271.674, 0, −130.702 | Published 138 m tip, 129 m roof, 46 floors vs 44 OSM levels | 632 / 2,892 / 12,660 |
| [P.H. Vitri](models/skyline/vitri.md) · [credits](models/skyline/vitri.sources.json) | 6187.194, 6.59, −4510.790 | OSM 280.7 m, 74 levels, nine-level base part | 670 / 5,402 / 11,126 |

Ground pads extend beyond the site to level the 50 m terrain samples
under all corners. They can also affect the neighboring street grade.
Glazing, setbacks, balconies and crown details are interpretations.
Photographs often predate completion. Vitri's construction photograph
does not establish its finished crown. Its current Commons file page
offers CC BY-SA 4.0 even though the image dates from 2010. The YOO
photographer's displayed name is Panamá, account Stefanlop. The file date
is 2015 despite the title. Every register separates the date from the
licence checked on the file page. See [terms and holds](SOURCES.md).
No imagery from Mapillary or closed providers was used for these changes.

## Building parts

Run from the root on the pinned [Geofabrik input](SOURCES.md) after
generating the regional tiles. Use the same Python environment as
[city.py](scripts/city.py). The Blender commands use Python 3.13 and
Blender Foundation bpy 5.3.1. Regenerate a scene only after preserving
any hand edits. To check existing sources skip the first four commands.

```sh
.venv-blender/bin/python -B models/casco/yoo.py
.venv-blender/bin/python -B models/casco/roca.py
.venv-blender/bin/python -B models/skyline/vitri.py
.venv-blender/bin/python -B models/skyline/globalbank.py
.venv-blender/bin/python -B scripts/check_blender.py yoo roca vitri globalbank
.venv-blender/bin/python -B scripts/native_lod.py
.cache/venv/bin/python -B scripts/skyline.py
node scripts/check_sources.mjs
npm test
npm run build
```

With the preview serving port 4178, reproduce the visual checks using

```sh
node scripts/inspect.mjs sky-balboa street-balboa sky-calle50 street-calle50 sky-coco street-coco sky-paitilla street-paitilla sky-costa street-costa sky-santa street-santa
```

[The compiler](scripts/skyline.py) checks the PBF digest and uses the
same projection as the tile generator. It reads both way and relation
parts, retaining interior holes. It only refines single rendered parents
in the six windows with a child at least 32 m tall (68 m in 14 and 15), excluding reserved
landmarks and ambiguous ownership. A candidate needs its interior point
and 99.99% of its area within the outline. Lower child peaks, missing
heights or levels, and unsupported vertical gaps stay out. Coverage is
partial. This audit cannot find missing buildings absent from OSM.

The compiler nodes boundaries on a centimetre grid, divides each plan into
faces and compares vertical intervals on either side of every edge. A
full-width podium under a tower contributes only visible walls and roof.
An offset from min_height or building:min_level sets the lower bound.
A low uncovered remainder can retain the parent fallback. For Plaza Banco
General's w336197244 remainder this is a type estimate of 12 m. Only
w1363457686 rises to its tagged 122 m. Both towers at Paseo del Mar
have 45 levels over five-level podiums. The union of r17591042 and
r17591043 coincides with w1333282769, so the two additional full-height
outlines are suppressed. Vitri takes ownership through w482165280. Its
parts are absent as standalone buildings. The whole-site guard prevents
their separate expansion.

[The generated table](models/parts.json) maps a parent to rows of part
ID, top, basis, minimum, roof polygons and exposed walls. Wall entries
are two XZ endpoints and lower and upper heights. Only the parent tile
emits this geometry. Multiple hit ranges retain child provenance in the
existing building mesh. Stock floor bands are illustrative. No photo
match or measured floor spacing is claimed for these generic structures.
The table is derived from © OpenStreetMap contributors, ODbL 1.0.
The exact source, licence and attribution are in [SOURCES](SOURCES.md).

## Comparison on the Mac mini

The baseline used b625756 city data and landmark assets with the same
new cameras and no part refinements. The final view used 57 landmarks.
Both had 12 inspections each in Chrome at 1280 × 800 and emulated
390 × 844. Mean draw calls rose from 52.3 to 58.2 on desktop and
27.9 to 31.4 on phone. Mean triangles rose from 797,196 to 818,282
and from 408,102 to 422,097 respectively. Peak sampled phone triangles
rose from 575,094 to 607,525. The standalone part table is 191,048
bytes, about 39 kB gzip. These are single-run samples. They do not
measure physical device frame rates or complete network transfer.
Peak sampled CPU submission was 23.8 ms on desktop at the Vitri street
view and 15.8 ms on phone at Coco del Mar. The detail controller retains
the existing distance and swap limits. The final comparison includes
the revised Calle 50 bearing and the 50 mm clearance correction between
Vitri's garage screens and piers.

At checkpoint 14 local checks compared all 109 roof unions with the rounded input
polygons and found no area differences, 2,408 non-empty exposed wall
intervals and no duplicated roof area. Twelve selections across the
two viewport sizes reached the four Blender towers, Le Mare's 19.2 m
estimated podium and Santa María's tagged 186 m part. All four Blender
scenes reopened, rendered and matched GLB reimports in geometry and
area within the verifier tolerance. These checks cover the four sites
and sampled views only. Screenshots and local assertions stay out of Git.

The detail test exercised near, middle and far for every site on both
viewport sizes. In a second run, blocking all GLBs left each site
selectable at middle detail. Blocking middle geometry as well kept the
far silhouette selectable. All 16 fallback selections returned the
expected footprint ID. These were local browser checks. No simulated
failure, diagnostic screenshot or individual test fixture ships.

## 15 · Wider coverage

The same rebuild command now checks a wider window after the six
district samples. It admits only additional parents whose tallest
eligible part reaches at least 68 m and exceeds the previous generic
height by at least 20 m. Fourteen more parents passed the geometric
checks. The 24 tall sections and 17 lower sections use levels × 3.2 m.
None has photo confirmation or a metric survey in this pass. Seven
bookmarks shorten OSM parent names. North · paired blocks is a
descriptive label for two unnamed mapped outlines.
The uncovered remainder of w1318234252 retains a 15 m building-type
estimate. No metric tags were inferred. Source and terms remain the
same [pinned Panama PBF](SOURCES.md), © OpenStreetMap contributors,
ODbL 1.0. No other database or imagery was used to generate these parts.

The combined table contains 123 parents and 293 selectable sections.
Recompilation produced identical bytes. The earlier 109 records did
not change. New roof unions deviated by at most 0.028 m² per parent
after centimetre rounding. No other emitted building overlapped a
new parent by more than 0.5 m² in the original unsimplified plans.
A near-collinear Condado Gardens roof triangle reversed when converted
to GPU precision. Triangulating at float32 precision corrected it. All
10,790 resulting triangles have positive area, with upward roof faces.

Compare the additional views against e654392 with identical cameras.
With a local preview on port 4178, run

```sh
node scripts/inspect.mjs sky-century sky-hills sky-condado sky-north sky-lefevre sky-alba sky-vivendi sky-sabana
```

The eight stops averaged 44 desktop and 27 phone draw calls both
before and after. Mean triangles rose from 1,024,038 to 1,026,145 on
desktop and 723,116 to 724,608 on emulated phone. Peak sampled mobile
geometry was 827,816 triangles. The table now takes 246,636 bytes,
about 50 kB gzip. Six additional part selections passed on each
viewport along with the earlier six. Street-level and skyline
comparisons for checkpoint 14 were revisited. The new sites have
overview checks only. No physical phone or field verification.

## 17 · Balboa and nearby blocks

| Site | Assembly XYZ in metres | Height | Footprint owner |
| --- | --- | --- | --- |
| [P.H. Rivage](models/skyline/rivage.md) · [register](models/skyline/rivage.sources.json) | −1510.815, 6.08, 298.319 | 233 m tagged, 70 levels | w146809911 |
| [White Tower](models/casco/white.md) · [register](models/casco/white.sources.json) | −1043.778, 6.75, −371.069 | 218 m tagged, 62 levels | w146655142 |

Rivage takes over the previously generated sections w1571457448 and
w1571457449. White Tower uses the existing 14-corner part w1568657957
and the nine-level w1568657958. Its assigned shaft height follows the
parent. Both models use original editable Blender geometry. Treat pool
placement, trim, balcony spacing and entries as estimates.

For Rivage, two 2017 photographs by Guillaume Baviere support the
skyline interpretation. [View one](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_%2833861734570%29.jpg&oldid=1195159055)
and [view two](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_%2834226616836%29.jpg&oldid=932743802)
are [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
White Tower uses mapped plans and [published factual context](https://en.wikipedia.org/w/index.php?title=White_Tower_%28Panama_City%29&oldid=1371303602)
from English Wikipedia contributors. Only metadata and checksums were
checked for [123Hollic's White Tower file](https://commons.wikimedia.org/wiki/File:White_Tower_Panam%C3%A1_2017.jpg).
Both are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
No photo pixels are included. Credit creators and source versions,
identify changes and apply the relevant share-alike terms to adaptations.
For full notices and individual uses see the two registers. OSM parts
retain the [existing ODbL credit and terms](SOURCES.md).

The six district windows now admit stepped outlines with a tallest
eligible part of at least 32 m. The wider screen still requires 68 m
and at least 20 m of additional height. Of 50 new outlines, 44 retain
their previous peaks with a smaller upper footprint or distinct lower
sections. Six gain a taller part. These use levels × 3.2 m throughout.

| Parent | Previous generic peak | Part | New estimated peak |
| --- | ---: | --- | ---: |
| w237881174 | 16 m | w1243313750 | 60.8 m |
| w605386930 | 6 m | w1311096298 | 38.4 m |
| w382561036 | 6 m | w1347462750 | 51.2 m |
| w383842675 | 6 m | w1349622509 | 32 m |
| w907778683 | 6 m | w1348153452 | 44.8 m |
| w1230797454 | 9.6 m | w1230797455 | 57.6 m |

Generic façades now classify walls in the original model coordinates.
The previous view-space normal could erase floor bands on steep
overviews and apply glazing to horizontal roofs. The material still
uses illustrative colours and band spacing. No extra draw per building.

Use the same environment and regeneration precautions as above.

```sh
.venv-blender/bin/python -B models/skyline/rivage.py
.venv-blender/bin/python -B models/casco/white.py
.venv-blender/bin/python -B scripts/check_blender.py rivage white
.venv-blender/bin/python -B scripts/native_lod.py
.cache/venv/bin/python -B scripts/skyline.py
node scripts/check_sources.mjs
npm test
npm run build
```

With the production preview at port 4178, repeat the six original
comparisons and these additional cameras.

```sh
node scripts/inspect.mjs sky-rivage street-rivage sky-white street-white sky-steps sky-terraces sky-coco-block sky-costa-block
```

### Validation and cost

Both bpy 5.3.1 scenes reopened and reimported with matching oriented
triangles, colours and zero vertex and area deltas. The three detail
levels retain 233 and 218 m respectively. Rivage uses 738 / 4,052 /
8,768 triangles and White Tower uses 496 / 4,460 / 13,052. Each GLB
has four finish groups. All 12 detail transitions or selections and
eight fallback picks passed across the two viewports, including failed
GLB loads and failed middle levels.

The PBF rebuild reproduced the part table byte for byte. The table now
contains 172 parent sites and 410 selectable sections. Of the previous
123 sites, 122 remain identical. All 119 added sections use level
estimates. Each new roof union matches its centimetre-rounded parent
plan. No other emitted outline intersected any new plan by more than
0.5 m² in the unsimplified source. All 14,092 triangles in the combined
part layer have positive area. The table takes 323,543 bytes, about
66 kB gzip, up from about 50 kB gzip.

| 20 matching cameras on each viewport | Baseline 8da8030 | Checkpoint 17 |
| --- | ---: | ---: |
| Desktop mean draw calls | 49.5 | 51.3 |
| Desktop mean triangles | 767,209 | 774,450 |
| Phone mean draw calls | 28.1 | 29.35 |
| Phone mean triangles | 448,038 | 454,116 |
| Phone peak triangles | 705,390 | 721,866 |

The comparison used 1280 × 800 and emulated 390 × 844 in local Chrome.
The earlier geometry used the same cameras, including the eight new
ones. All 28 desktop and phone pick checks returned the expected site
or part. Mean sampled CPU submission rose from 1.76 to 2.52 ms on
desktop and 2.21 to 2.46 ms in phone emulation. These are single-run
frame samples, not a hardware benchmark or sustained frame rate.

The published DSM-derived grid digest is unchanged. Viewer pads taper
from 102 to 130 m radius at Rivage and 82 to 110 m at White Tower.
Across 400 and 700 perimeter probes the largest changes were 0.714 and
0.655 m. All 400 Yacht Club perimeter samples and 302 shore samples
stayed unchanged. The [terrain checks](TERRAIN.md) still passed for
all 1,465 shared tile edges and 43,010 internal transition samples.

## 19 · Mapped levels and the cathedral lookout

The [dated source register](SOURCES.md#checkpoint-19) lists each file
and feature version. In Santa María east the 186 m shaft and the 15 m
podium already existed in the viewer. Their tags specify 53 and four
levels respectively. The podium has a hole for the shaft. Above the
terrace the rendering distributes 49 bands across 171 m. Window spacing,
colours and the assumption of common lower floors are illustrative.
Use #sky-santa and #sky-podium to pick the two records separately.
Keep the site unnamed pending confirmation.

The same compiler check retains independent metric and level tags on
four more parts. Ways 894389291, 894389294, 1363457686 and 1568321467
have 25, 50, 32 and 32 levels respectively. The shader interpolates
courses only where both tags exist. It adds a second float to the
existing base attribute in affected building batches. Other tiles keep
their scalar attribute and default spacing. A comparison against
7e621c5 found identical surface and omission arrays, 172 sites, 410
selectable sections, 14,092 nondegenerate triangles and 480 wall
vertices with the added course data.

At Panamá Viejo the [new editable tower](models/casco/viejotorre.md)
takes over w669457331 at X 3820.739, Y 7.32, Z −4059.175 m. The
[registry](models/native.json) contains the WGS84 origin and paths.
The frozen legacy collection still constructs its old record at startup.
It loses its footprint claim and is filtered before placement, picking
and rendering. All detail levels use the new Blender geometry, including
when downloads fail. Five procedural neighbours remain under review.

The 30 m summit is an estimate above the modeled foot. A 13 m level
radius blends back over 7 m inside two refined grid cells. The
50 m EGM2008 DSM-derived raster stays unchanged. Across 768 tiles
there were no mismatches over 1 mm on 1,465 shared edges or 43,714
fine/coarse probes including endpoints. All 43,496 vertex projections
across the three tower meshes met the pad within 1 mm. At each detail
level, cast at 25.5 m above grade along the wall normals, at lateral
offsets 0 and ±1.61 m for the openings and ±0.805 m for the separating
piers. All 60 checks passed. Repeating the three-opening motif on
every face is an interpretation.

### Reproduction

Use the pinned PBF, project Python environments and Blender Foundation
bpy 5.3.1 from the repository root.

```sh
.cache/venv/bin/python -B scripts/skyline.py
.venv-blender/bin/python -B models/casco/viejotorre.py
.venv-blender/bin/python -B scripts/check_blender.py viejotorre
.venv-blender/bin/python -B scripts/native_lod.py
node scripts/check_sources.mjs
npm test
npm run build
npm run preview -- --port 4178
```

In a second terminal use the existing Chrome inspection harness.

```sh
node scripts/inspect.mjs sky-santa sky-podium street-santa C4-torre C4-arcos
```

Blender reopened the source and reimported 14,548 triangles with zero
measured vertex and area difference. The source gate checked 95 records
and retained 13 earlier native holds. All 245 existing tests passed.
Additional local checks compared five views before and after at
1280 × 800 and 390 × 844 in Chrome. The eight tower and podium picks
and four forced fallback picks returned their expected IDs.

The three Santa María views had unchanged triangle and draw counts.
In both close lookout views the new geometry and terrain added 19,104
submitted triangles and six calls per capture. The phone simulation
peaked at 346,176 triangles there. Desktop #C4-arcos reached 716,007
triangles and a 44.1 ms CPU submission sample, up from 22.1 ms in the
baseline capture. Timing varies with load. These isolated samples
cannot establish sustained frame rates or physical phone performance.

## 21 · The Point

[The Point](models/skyline/point.md) replaces one procedural site in
Punta Paitilla. Select **High-rise districts** in the viewer or open
[the bay view](http://127.0.0.1:4178/#sky-point),
[the crown](http://127.0.0.1:4178/#sky-point-top),
[the approach](http://127.0.0.1:4178/#street-point) or
[the pair with Punta Roca](http://127.0.0.1:4178/#sky-paitilla).

The pinned OSM extract contains one 12-corner, 2,818.38 m² apartment
outline with the name PH The Point, 67 levels and a height of 266 m.
There is no separate mapped shaft or podium in this lot. The
[photo and map register](SOURCES.md#checkpoint-21) distinguishes
observed form from estimated architectural detail.

The [assembly record](models/native.json) places the origin at city
XYZ (238, 0, −126) m, 0.67 m from the projected lot
centroid. It reuses the existing Punta Roca grade. The zero is a
model placement estimate. The elevation grid and shoreline stay
unchanged. The original JS collection still builds its historical
record, which is filtered before placement and has no footprint claim.

With Blender Foundation bpy 5.3.1 installed in the project environment,
rebuild and verify from the repository root with

```sh
.venv-blender/bin/python -B models/skyline/point.py
.venv-blender/bin/python -B scripts/check_blender.py point
.venv-blender/bin/python -B scripts/native_lod.py
node scripts/check_sources.mjs
npm test
npm run build
npm run preview -- --port 4178
```

In a second terminal capture the four views with
`node scripts/inspect.mjs sky-point sky-point-top street-point sky-paitilla`.

Blender 5.3.1 reopened 21 editable mesh parts in seven collections.
The 819,432-byte GLB reimported with 11,348 matching triangles, four
finish groups and zero measured vertex or area difference. The mid and
far silhouettes use 6,572 and 364 triangles respectively. All three
reach 266 m and fit the existing grade within 0.1 mm. The retired tower
has no footprint claim. The scene still has 61 active landmarks.

In plan the near model covers 96.01% of the lot and stays inside it.
All nine pairings of The Point and Punta Roca at three detail levels
gave at least 1.33 m separation. At the two road ends, standard pavement
overhangs had crossed the low podium projection by 4.30 m² in total.
The adjusted end edges keep the centerline tips. Along the first three
segments of Calle Roberto Lewis a narrower estimated curb also clears
w336197257. Projecting all model triangles with a vertex below 5.5 m
onto both road meshes gave no overlap. All 546 Lewis and 990 Boyd
centerline ray checks hit pavement at quarter-metre intervals.

The 245 existing tests and the 103-record source gate passed. The gate
retains 13 earlier native holds. Local Chrome checks covered four picks
per viewport at 1280 × 800 and 390 × 844. The phone overview starts
at medium detail to keep the crown clear of the controls. Use the
crown view to request near detail. With GLBs blocked, both viewports
kept a selectable medium model. Blocking its download too left the
selectable far silhouette.

At the unchanged #sky-paitilla viewpoint, desktop submissions rose
from 883,869 to 900,785 triangles and phone submissions from 510,209
to 517,573. A single desktop CPU submission took 29.9 ms. These are
Chrome viewport samples. Physical phone performance remains untested.

## 22 · Ocean Two

[Ocean Two](models/skyline/ocean.md) is a new Blender scene beside Vitri.
Use `/#sky-ocean` for the waterfront pair, `/#sky-ocean-top` for the
setbacks and `/#street-ocean` for the estimated entrance. The original
245.7 m procedural model retires along with its part claims. The new
record owns the single emitted parent w386075633 and lists its two
mapped parts separately. The site count stays at 61.

The near model projects onto 97.28% of the lot and stays inside it.
Across all nine model-detail pairings the smallest gap to Vitri is
0.91 m. Murano's generic outline stays 0.44 m clear. The low mass
clears the nominal buffered w1259176240 by 7.52 m or more. These are
model-space checks. Small real-world gaps remain uncertain.

The native source reopened and matched all 10,812 triangles with zero
vertex and area delta. The 757,028-byte GLB takes four draws and the
two lower levels take one each. The 245 tests and 108-record source
gate passed. Thirteen inherited evidence holds remain. Chrome at
1280 × 800 and 390 × 844 passed eight picks including #sky-costa.
Both viewport sizes retained a selectable fallback when blocking the
GLB and again when blocking the medium download too. Overview draws
totalled 61 and 28 respectively. Phone checks used viewport emulation.
