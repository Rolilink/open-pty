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
in the six windows with a child at least 68 m tall, excluding reserved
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
