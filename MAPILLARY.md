# Street references for Open PTY

**Source hold.** Follow [source clearance](SOURCES.md) first. Discovery is metadata only. Document the individual capture, author, date, terms, changes, attribution and obligations before any use. The older observations below grant no clearance.

Use OpenStreetMap for mapped geometry. Use Mapillary for visual comparisons of the same street, bank or façade. A nearby camera can face the wrong way. Inspect the actual frame before describing what it shows.

## Setup

[Guía en español para configurar Mapillary](docs/primer-aporte.md#6-guarda-la-clave-tú-mismo). On macOS or Linux, a contributor can run `python3 scripts/configurar_mapillary.py` from the project root in a private terminal. It asks for the client token with input hidden, refuses command arguments and preserves existing credentials. The local file uses mode 600 and is not encrypted.

Only the optional reference tool needs these packages. The viewer and OSM build work independently.

```sh
uv venv --python 3.12 .cache/mly-tools
uv pip install --python .cache/mly-tools/bin/python mapbox-vector-tile==2.3.0
.cache/mly-tools/bin/python -m unittest discover -s scripts -p 'test_map*.py'
```

The tests use synthetic data and local audits. For live queries, provide a Mapillary client token to the backend through the existing local file `~/.config/open-pty/mapillary.token` (mode 600) or the environment variable `MAPILLARY_ACCESS_TOKEN`. Never put a token in a command argument, frontend variable, source file, trace or output. The coverage endpoint takes a query credential over HTTPS. The helper keeps the request in memory, declines redirects and redacts transport errors. Keep HTTP debug logging off.

## Automatic discovery

Use one command for every new reference search. It queries only
OpenStreetMap, Wikimedia Commons and Mapillary. No search agent,
search engine or manual fallback is part of discovery. Run from the
project root after setup. In linked worktrees also set `OPEN_PTY_PAUSE`
to the shared pause marker.

```sh
.cache/mly-tools/bin/python scripts/map_harness.py discover --block basilica
.cache/mly-tools/bin/python scripts/map_harness.py discover --block basilica --only granja
.cache/mly-tools/bin/python scripts/map_harness.py discover --near 8.9515810816749 -79.534695036946 --radius 50 --image 516375032734243
```

1. **OpenStreetMap** supplies footprint IDs from the audited block. New
   points query the pinned local city tiles for the nearest three building
   and road IDs in range. The harness checks the declared snapshot digest.
   Confirm versions against the source extract before changing geometry.
2. **Wikimedia Commons** supplies up to three nearby image file IDs per
   target from one [geosearch](https://www.mediawiki.org/wiki/API:Geosearch)
   of up to 40 files per block. The [metadata](https://www.mediawiki.org/wiki/API:Imageinfo)
   filter retains only recognised open licence hints. It also lists up to
   three existing pinned Commons revisions from a site's source register.
   Resolve a returned `pageid` at `https://commons.wikimedia.org/?curid=ID`
   and a registered revision at `https://commons.wikimedia.org/w/index.php?oldid=ID`.
3. **Mapillary** screens coverage tiles for camera directions. Use
   `https://www.mapillary.com/app/?pKey=ID` for each returned ID.
   `--image` requests an exact capture near a point. No Graph call is
   required. The credential goes only to Mapillary.

The default radius is 85 m. Choose 12–500 m. The output contains candidate
IDs and never approves a claim. `review` means there is a lead to check.
`hold` means the screen could not support that part of the work. Check
the exact record, rights, date, framing and relevance before use. Record
gaps without broadening the search. Empty results say nothing about
whether a feature exists. A complete search can return holds. Missing
Mapillary setup, failed requests or an absent required capture can return
partial JSON and exit 2. Authentication or rate errors can stop the run.

`--only` selects one site from the shared screen. The last successful
Commons summary uses `.cache/commons-screen.json` for up to six hours,
or five minutes for an empty response. Failed requests are not cached.
`--refresh` bypasses both screens. Keep the summaries local.
The [workflow diagram](CONTRIBUTING.md#how-discovery-works) shows the
separate review and authoring steps.

## Keep one block in scope

For a local audit or a Mapillary-only diagnostic, the [one-shot harness](scripts/map_harness.py) also supports compact briefs.
It never starts a worker, changes a model or publishes anything. Only the
coordinator keeps session history. Use one worktree per area. In a linked
worktree set `OPEN_PTY_PAUSE` to the shared pause file. The local pause
file also applies.

```sh
# Read an existing OSM audit and match native models by footprint. Offline.
python3 scripts/map_harness.py brief --block basilica
# Screen the block once. Give a worker just its site from that same screen.
.cache/mly-tools/bin/python scripts/map_harness.py brief --block basilica --coverage --radius 85
.cache/mly-tools/bin/python scripts/map_harness.py brief --block basilica --coverage --radius 85 --only granja
# New block without a registered model. Use a point on the proposed façade.
.cache/mly-tools/bin/python scripts/map_harness.py brief --near 8.9515810816749 -79.534695036946 --image 516375032734243
```

`--block` reads a matching `models/skyline/<block>-audit.json`. Check
`unmatched_osm` on the whole block before splitting work. A registered
model may cover only part of an audit. Keep reported ground, model heights
and audited levels separate. Re-run the appropriate source audit against
the pinned extract before accepting changes. For registered sites without
a block audit use `brief --sites ID ...` with 1–12 IDs.

The optional screen groups overlapping tiles and returns at most two
directional candidates per site. `pKeys` are search leads. A requested
`match` compares the exact ID against **all** hits within the radius.
The latest complete positive screen stays in the worktree's ignored
`.cache/map-screen.json` for reuse for six hours. A different set of
targets, radius, ID or screening code invalidates reuse. Use `--refresh`
to check live. A hit has zero tile requests and reports its age. This
single replaceable summary has a 64 KiB limit. The tool stores no photos,
raw tiles, access tokens, temporary image URLs or Graph responses.

### Check the two services separately

```sh
.cache/mly-tools/bin/python scripts/map_harness.py brief --control
.cache/mly-tools/bin/python scripts/map_harness.py brief --control --refresh --probe
```

The first command uses only [coverage tiles](https://www.mapillary.com/developer/api-documentation/#coverage-tiles).
The optional diagnostic asks the [Graph API](https://www.mapillary.com/developer/api-documentation/)
for the requested ID once. On 29 December 2026 the Casco control was
present in the tile. Direct Graph requests returned HTTP 400, code 100,
subcode 33. Image search returned no rows. Neither response establishes
that a capture is missing or why Graph cannot serve it. Do not repeat
the diagnostic per worker. A successful match establishes only that the
ID appears in coverage. It says nothing about visible subjects or rights.

Exit 2 covers bad arguments or an incomplete or inconclusive screen,
including a missing requested ID. Exit 3 means coverage succeeded but
the explicit Graph diagnostic did not confirm the ID. Inspect the JSON.
Authentication and rate errors stop the run. Keep uncertain evidence
on hold and use individually verified open alternatives where available.

## Start with a known image

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --control
```

The control checks whether [this San Felipe capture](https://www.mapillary.com/app/?pKey=516375032734243) occurs within 50 m of the supplied point, regardless of which examples are displayed. On 27 December 2026 the [coverage tile API](https://www.mapillary.com/developer/api-documentation/#coverage-tiles) included that ID even though an image search using the same client returned no rows. Treat empty search results as inconclusive. If the control fails, inspect the linked frame and service status before interpreting other results.

## Screen camera directions for a block

Use `--sites` with one to twelve IDs from [the scene register](models/native.json).
Each origin is an approximate target. For a specific entrance, a corner
or a proposed model, use `--near LAT LON --facing` with a point on the
façade. In the example below the point is the Sky Residences origin.

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --sites skyres balboapoint yacht torremar ensenada acera --radius 175 --examples 6
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.972313 -79.529951 --facing --radius 125 --examples 4
```

Compare `examples` (nearby) with `candidates` (directional screen).
The counts `candidate_images` and `candidate_sequences` include all
qualifying IDs before the display limit. Use `--examples 0` for counts
only. Each overlapping tile is requested once per run. The same camera
may appear for multiple buildings, so never add their counts to estimate
unique coverage.

Use a radius of 12 to 500 m for directional screening. The screen skips
cameras closer than 12 m to reduce unstable bearings. A heading of 360°
means north, like 0°. Missing and invalid headings become null.
A regular camera must have a usable heading within 35° of the initial
bearing from the camera to the target. A panorama can face any direction.
Its `difference_deg` is null. Bearings use degrees clockwise from true
north. These thresholds are search heuristics. Camera accuracy, field
of view, walls, trees, the model’s centre and the date all affect what a
photograph can establish.

The sample uses the best alignment per sequence, breaking ties by
distance and image ID. A panorama ranks like a zero-angle match. The
shortlist alternates regular views and panoramas when both are present
and cycles through eight compass sectors within each group. Start with
a street or landmark view whose position and direction you can verify.
Confirm the actual image and rights using the steps below. A candidate
always has `subject_verified: false`.

If image search returns an empty list, check `--control` independently.
A listed image can be unavailable through the image endpoint. Record
that as an unresolved visual check. Use only individually cleared open
alternatives, or explicitly mark the relevant feature as estimated.

## Inspect a work package

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.95262 -79.53495 --radius 175
.cache/mly-tools/bin/python scripts/mapillary_refs.py --bbox -79.537 8.950 -79.532 8.954
.cache/mly-tools/bin/python scripts/mapillary_refs.py --package Z2 --radius 175 --examples 4
.cache/mly-tools/bin/python scripts/mapillary_refs.py --packages --radius 175 --examples 2 > .cache/mly-samples.json
```

Use latitude then longitude for a point. A box takes west, south, east, north. Package modes read `packages.json` rows of the form `[code, name, latitude, longitude]`. Each anchor is one sample. Document additional viewpoints for dispersed packages such as the two bridge approaches, Arraiján Centro and Panamá Pacífico.

For a separate approach, run `--near` with its own coordinates and label the inspection separately, e.g. `Z2:east` or `Z2:west`. Keep the shared list at one anchor per package.

The helper reads only the z14 image point layer from `mly1_public/2`. It requests each overlapping tile once per run and uses the Mapillary image property ID to deduplicate tile edges. Distances are spherical estimates to quantized capture points. Examples show the nearest capture in each of several sequences. They are not ranked by visibility. A decimal distance is useful for sorting, but GPS and quantization errors can be several metres. Treat device headings as approximate. Check both sides of the subject and look for a panorama or a second viewing angle. Package circles may overlap. Do not sum their counts or use them as a neighborhood completion score.

- **Observed** means the sample returned at least one capture ID with no tile errors. Check orientation, capture date, obstructions and the visible subject manually.
- **Inconclusive** means no ID fell within the sample. Recheck one relevant approach or widen to 500 m at most. A larger circle is weaker evidence.
- **Incomplete** means some tiles could not be read or lacked the image layer. Even a positive partial count is a lower bound. The process exits with code 2 for incomplete samples or a missing control ID. Authorization failures and throttling stop the run. Honor the service limit and the local `.cache/PAUSE` switch.

Each result and example carries `subject_verified: false`. Open the link and confirm the subject is actually visible. Get the contributor and date from the viewer. Record the source link, contributor, date, location and visible evidence for each view used, along with any uncertainty. If no usable image opens, mark the detail as an estimate and cite no frame. Link to the original Mapillary viewer for attribution. The helper retrieves no photos. Check the image attribution and [CC BY-SA 4.0 licence](https://creativecommons.org/licenses/by-sa/4.0/) in the original viewer before any reuse. Keep temporary imagery, screenshots and raw responses out of Git. See [Mapillary terms](https://www.mapillary.com/terms) before reusing any imagery.

## Marañón · 29 December 2026

At 05:28 UTC the z14 point layer returned the following coverage.
The sample used the three [model anchors](models/native.json), an
85 m radius and the tool's direction filter. The table counts distinct
capture IDs and sequences per anchor. A capture can enter more than
one circle. The last two columns include panoramas.

| Site | IDs | Sequences | Candidate IDs | Candidate sequences |
| --- | ---: | ---: | ---: | ---: |
| Bay View | 1,010 | 74 | 228 | 40 |
| Plaza del Pacífico | 277 | 25 | 39 | 10 |
| Zona Paga del Marañón | 2,388 | 93 | 807 | 82 |

To sample current coverage, run the commands below after setup.
Counts can change as the service updates.

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --control
.cache/mly-tools/bin/python scripts/mapillary_refs.py --sites bayview plazapacifico zonapaga --radius 85 --examples 3
```

The 50 m San Felipe control contained 543 capture IDs in 18 sequences,
including the known frame. Graph metadata probes for that frame,
one candidate at Bay View, one at Plaza del Pacífico and a public
comparison ID returned HTTP 400 with code 100 and subcode 33. The
Bay View bounding box returned HTTP 200 and an empty list. The cause
remains undetermined. No image content, view direction or licence
was inferred from these results. No Mapillary photographs were used
for [this scene](SOURCES.md#checkpoint-30).

## Western Cinta Costera

On 29 December 2026 at 06:15 UTC, the San Felipe control again found
the known image among 543 IDs in 18 sequences. Camera metadata within
85 m of each target gave the following overlapping sets. Counts in the
last two columns passed the directional screen, including panoramas.

| Feature | IDs | Sequences | Candidate IDs | Candidate sequences |
| --- | ---: | ---: | ---: | ---: |
| Gazebo 1 · w695054643 | 1,051 | 77 | 383 | 50 |
| Southern span · w300746756 | 1,372 | 95 | 505 | 60 |
| Training centre · w300746718 | 375 | 48 | 81 | 21 |

To repeat this search with the optional local setup, use the same
target points in the order above. The service can change over time.

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9610591 -79.5359612 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9624398 -79.5354251 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9626444 -79.5347143 --radius 85 --facing --examples 3
```

The first candidates were panoramas dated 6 January 2024 at distances
of 18.3, 13.9 and 57.8 m respectively. The last predates the training
centre's OSM `start_date` of 29 November 2024. None was used for visual
detail. For the two previously verified street images and their limited
use, see [the original credits](SOURCES.md#visual-references-for-the-waterfront).

## H2O and Edificio Daniela

On 29 December 2026 at 06:54 UTC the 50 m San Felipe control found the
known frame among 543 capture IDs in 18 sequences. The following 85 m
searches overlap. Each row counts unique IDs within that search, then
narrows them using the camera-direction screen above.

| Target | IDs | Sequences | Candidate IDs | Candidate sequences |
| --- | ---: | ---: | ---: | ---: |
| H2O tower · w1309528488 | 897 | 54 | 306 | 47 |
| H2O base · w1309931599 | 833 | 55 | 321 | 47 |
| Edificio Daniela · w1093272146 | 863 | 59 | 235 | 34 |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9660167 -79.5344380 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9659752 -79.5343935 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9662828 -79.5345709 --radius 85 --facing --examples 3
```

The nearest candidates included panoramas 829709045348824 for H2O and
462702992787269 for Daniela, both dated 6 January 2024. These are search
leads only. Neither the subject nor the individual grant was confirmed.
No Mapillary imagery was used for [this block](SOURCES.md#checkpoint-32).

## Atalaya, Element and Calle 32 Este

On 29 December 2026 at 07:29 UTC the 50 m San Felipe control found
the known capture among 543 IDs in 18 sequences. The three 85 m searches
below overlap. Counts are unique within each row. The last two columns
use the direction screen, including panoramas.

| Target | IDs | Sequences | Candidate IDs | Candidate sequences |
| --- | ---: | ---: | ---: | ---: |
| Atalaya · w352060993 | 726 | 53 | 244 | 43 |
| Element · w352060994 | 683 | 46 | 221 | 37 |
| Balboa 32 · w1093272143 | 626 | 50 | 151 | 27 |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9666221 -79.5338966 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9664637 -79.5341296 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9668165 -79.5341425 --radius 85 --facing --examples 3
```

Panoramas 1469575143621486, 756712313036436 and 1189801948702088,
respectively, date from 6 January 2024. They remain search leads only.
Neither subject visibility nor individual reuse permission was verified.
No geometry or finishes come from these candidates.

Two separate [verified captures by edward](SOURCES.md#checkpoint-33)
give context for neighbourhood street materials and lighting. They
do not establish the appearance of the three Calle 32 buildings.

## Parking and crossings in Calidonia

On 29 December 2026 at 07:56 and 07:59 UTC, both 50 m San Felipe
controls returned the known frame among 543 unique IDs in 18 sequences.
Each local search used an 85 m radius. The final count columns include
panoramas and other direction candidates. The areas overlap, so counts
cannot be added. The links point to metadata leads only.

| Target | IDs | Sequences | Candidates | Candidate sequences | Panorama |
| --- | ---: | ---: | ---: | ---: | --- |
| Parking boundary n6521714814 | 2,159 | 89 | 985 | 79 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=933024391900983) |
| Service end n11357329365 | 2,243 | 90 | 1,094 | 83 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=385674901125734) |
| Bench n4968782222 | 2,051 | 89 | 892 | 76 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=984546550338141) |
| Inland crossing n3048489220 | 1,456 | 98 | 645 | 70 | [10 Jan 2024](https://www.mapillary.com/app/?pKey=417563447606185) |
| Bay-side crossing n3048489218 | 1,532 | 98 | 655 | 78 | [8 Jan 2024](https://www.mapillary.com/app/?pKey=471987475411653) |
| Bend n3048489172 | 1,505 | 96 | 633 | 82 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=406131075759518) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9635273 -79.5350162 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9636490 -79.5350437 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9634347 -79.5349952 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9625167 -79.5360675 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9624566 -79.5359378 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9621354 -79.5357874 --radius 85 --facing --examples 3
```

The subject and individual reuse terms for each candidate remain
unverified. No visual information, photographs or derived assets from
these searches went into either model. An independently verified open
view of the parking end could help a future contributor assess the
unmapped gap.

## La Exposición and Parque Porras

The San Felipe control returned the known image among 543 IDs in 18
sequences on 29 December 2026 at 08:23 UTC. These six overlapping
85 m searches returned the following candidate metadata. The last
two targets are possible future additions to this block.

| Target | IDs | Sequences | Candidates | Candidate sequences | Panorama lead |
| --- | ---: | ---: | ---: | ---: | --- |
| Monument n12290861992 | 455 | 22 | 58 | 7 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=377156918078872) |
| Palacio de España w157402115 | 283 | 18 | 46 | 13 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=1273193844085126) |
| Gobernación w1283072522 | 513 | 15 | 118 | 14 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=805488801178349) |
| Palacio de Arte w255532416 | 217 | 13 | 51 | 7 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=457933270180291) |
| Former Tribunal Electoral w157402116 | 462 | 14 | 128 | 9 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=756884616613714) |
| Pabellón de Cuba w611272755 | 292 | 10 | 78 | 8 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=307673265613948) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.969892 -79.5363881 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9695321 -79.5368697 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9705198 -79.5363421 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9702533 -79.5358703 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9692895 -79.5364451 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9692456 -79.5358049 --radius 85 --facing --examples 3
```

The separate Graph requests for the control and the linked monument,
España and Arte images returned HTTP 400, code 100, subcode 33.
This response does not establish why access failed. Metadata coverage
was available. The depicted subjects, individual permissions and dates
of capture have not been independently verified from the originals.
No Mapillary view supplied any model detail. See the six separately
checked [Commons sources](SOURCES.md#checkpoint-35).

## Calle 42 in Calidonia

The 50 m San Felipe control returned the known image among 543 distinct
IDs across 18 sequences at 08:52 UTC on 29 December 2026. All three
85 m searches below used the projected centres of the main outlines.
Areas overlap. Candidate counts include panoramas and other images
whose recorded heading could face the target.

| Target | IDs | Sequences | Candidates | Candidate sequences | Panorama lead |
| --- | ---: | ---: | ---: | ---: | --- |
| Marina Terraces w146645041 | 951 | 40 | 351 | 27 | [8 Jan 2024](https://www.mapillary.com/app/?pKey=455424130409667) |
| Nuovo w1319747677 | 613 | 24 | 217 | 17 | [8 Jan 2024](https://www.mapillary.com/app/?pKey=1542438106319502) |
| Aquazul w146802051 | 605 | 24 | 209 | 17 | [8 Jan 2024](https://www.mapillary.com/app/?pKey=466892652535939) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9736983 -79.5296734 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9738035 -79.5302025 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9738924 -79.5306071 --radius 85 --facing --examples 3
```

Separate requests for the three example IDs and the control returned
HTTP 400, code 100, subcode 33. The response does not establish the
cause. Metadata leads alone cannot confirm what is visible or whether
an individual image is cleared for use. No Mapillary imagery informed
these models. See [the footprint audit](models/skyline/calle42.md)
for the evidence used.

## Calles 39 and 40 in Calidonia

At 09:13 UTC on 29 December 2026 the San Felipe control found the
known image among 543 IDs and 18 sequences within 50 m. Each of
the following searches used a radius of 85 m and the projected
centroid of one outline. These areas overlap. Candidates include
panoramas and other records whose heading could face a site.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Vista Balboa w386993453 | 346 | 9 | 64 | 8 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=1490681085174784) |
| South Beach w386998669 | 138 | 4 | 27 | 3 | [14 Nov 2015](https://www.mapillary.com/app/?pKey=894797571079375) |
| Balboa Bay w1568601734 | 388 | 19 | 68 | 10 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=834753301420755) |
| Alexa w1574243699 | 246 | 5 | 41 | 4 | [14 Nov 2015](https://www.mapillary.com/app/?pKey=845662983025277) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9721065 -79.530999 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9714465 -79.5312213 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9726523 -79.5319893 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9720198 -79.5321966 --radius 85 --facing --examples 3
```

The individual requests for the four leads and the control returned
HTTP 400, code 100, subcode 33. The reason remains unknown. Metadata
alone cannot verify the subject or the licence of a capture. No
Mapillary image informed these models.

## Calle 41 and Avenida Cuba

At 09:36 UTC on 29 December 2026 the San Felipe control found the
known image among 543 IDs and 18 sequences within 50 m. Each of
the following searches used a radius of 85 m and the projected
centroid of one outline. These areas overlap. Candidates include
panoramas and other records whose heading could face a site.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Bonanza Plaza w1315833798 | 302 | 20 | 48 | 9 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=338110782632948) |
| Torre Habana w1086997955 | 207 | 21 | 60 | 10 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=939573991302987) |
| Edificio Tarraco w1086997954 | 247 | 11 | 41 | 7 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=433680536123103) |
| Escuela Americana w1568587192 | 261 | 16 | 72 | 12 | [2 Oct 2018 panorama](https://www.mapillary.com/app/?pKey=563804401690266) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9739134 -79.5328088 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9741455 -79.5336287 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9737505 -79.5339056 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9737753 -79.5324646 --radius 85 --facing --examples 3
```

The individual requests for the four leads and the control returned
HTTP 400, code 100, subcode 33. The reason remains unknown. Metadata
alone cannot verify the subject or the licence of a capture. No
Mapillary image informed these models.

## Hatillo and neighbours

At 09:55 UTC on 29 December 2026 the San Felipe control found the
known image among 543 IDs and 18 sequences within 50 m. Each of
the following searches used a radius of 85 m and the projected
centroid of one outline. These areas overlap. Candidates include
panoramas and other records whose heading could face a site.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| P.H. Hatillo r17955847 | 415 | 21 | 86 | 9 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=1453722368569914) |
| Facultad Gorgas w385872851 | 339 | 15 | 117 | 15 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=752453996969132) |
| Hotel Latino w1570975111 | 154 | 8 | 46 | 7 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=349000787834338) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9708535 -79.5345253 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9702067 -79.5345249 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9716943 -79.5349324 --radius 85 --facing --examples 3
```

The individual requests for the three leads and the control returned
HTTP 400, code 100, subcode 33. The reason remains unknown. Metadata
alone cannot verify the subject or the licence of a capture. No
Mapillary image informed these models.

## Cristo Rey and neighbours

At 10:15 UTC on 29 December 2026 the San Felipe control found the
known image among 543 IDs and 18 sequences within 50 m. Each of
the following searches used a radius of 85 m and the projected
centroid of one outline. These areas overlap. Candidates include
panoramas and other records whose heading could face a site.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Iglesia Cristo Rey w385872844 | 376 | 15 | 89 | 12 | [2 Oct 2018 panorama](https://www.mapillary.com/app/?pKey=248344977029664) |
| Escuela Latinoamericana w385872850 | 420 | 15 | 152 | 14 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=391659697251446) |
| Laboratorio Central w385871401 | 295 | 15 | 39 | 7 | [2 Oct 2018 panorama](https://www.mapillary.com/app/?pKey=300356325016476) |
| Adjoining corner w385871402 | 374 | 15 | 96 | 12 | [2 Oct 2018 panorama](https://www.mapillary.com/app/?pKey=462423278200085) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9710604 -79.5334072 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9713369 -79.5337744 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9704657 -79.5334556 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9708234 -79.5335497 --radius 85 --facing --examples 3
```

The individual requests for the four leads and the control returned
HTTP 400, code 100, subcode 33. The reason remains unknown. Metadata
alone cannot verify the subject or the licence of a capture. No
Mapillary image informed these models.

## Torre Mundial and Avenida 5a Sur

### Checking the approach

Six photographs by [edward](https://www.mapillary.com/app/user/edward)
from Mapillary sequence `t95PN0WAXoOs7iJvBujZbg` cover part of the
southbound approach on Avenida Balboa. Each has a separate Wikimedia
Commons file record with a [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
grant. The [register](models/skyline/mundial.sources.json) retains the
file titles, page revisions, original links, creator, terms and SHA-256
hashes. MGeog2022 transferred these files to Commons. The times below
are seconds within 14:27 UTC on 27 August 2025.

| Time | Mapillary key | Commons revision | Visible context |
| --- | --- | --- | --- |
| 12 s | [1303114594599958](https://www.mapillary.com/app/?pKey=1303114594599958&focus=photo) | [1316635307](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316635307) | Approach along the avenue |
| 14 s | [1471796557189985](https://www.mapillary.com/app/?pKey=1471796557189985&focus=photo) | [1313513473](https://commons.wikimedia.org/wiki/Special:PermanentLink/1313513473) | Light frame emerging |
| 16 s | [1495258881467920](https://www.mapillary.com/app/?pKey=1495258881467920&focus=photo) | [1316635483](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316635483) | Inclined glazing above the drive |
| 18 s | [1061582535792736](https://www.mapillary.com/app/?pKey=1061582535792736&focus=photo) | [1316635084](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316635084) | Trees and a pale side frame |
| 19 s | [1747272059494094](https://www.mapillary.com/app/?pKey=1747272059494094&focus=photo) | [1316635618](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316635618) | Curved canopy further on |
| 21 s | [1102187991897220](https://www.mapillary.com/app/?pKey=1102187991897220&focus=photo) | [1316636839](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316636839) | Fence along a later frontage |

The capture positions move about 41 m west and 76 m south. This gives
a travel bearing near 208°. The recorded headings are 114°–121°. The
road ahead is visible, so projecting a line of sight from those headings
alone would give an unreliable result. Positions can also fall several
metres away from the road axis.

The diagonal frame is visible just before a different frontage with a
curved canopy. The sequence order, the turn at the drive and the two
shallow mapped sections support a tentative match with Torre Mundial.
They do not identify a door, show all floors or establish dimensions.
We used the inclined glazing, pale diagonal supports and blue band as
qualitative clues only. The model omits the later canopy, logos, text
and all photograph pixels. The other two sites have no verified image
match. The [next check](models/skyline/mundial.md#help-with-one-detail)
is a separate angle across the avenue.

### Nearby metadata

At 10:38 UTC on 29 December 2026 the San Felipe control found the
known image among 543 IDs and 18 sequences within 50 m. These separate
85 m searches overlap. Candidate headings and panorama flags cannot
verify an image subject or its reuse terms.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Torre Mundial w386567270 | 804 | 48 | 283 | 36 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=348201051403876) |
| Supreme Storage w1315833350 | 398 | 8 | 83 | 7 | [6 Jan 2024 panorama](https://www.mapillary.com/app/?pKey=339817542484033) |
| Condominio Anayansi w386998665 | 140 | 4 | 35 | 3 | [14 Nov 2015](https://www.mapillary.com/app/?pKey=475884783667140) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9726750 -79.5297955 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9725980 -79.5304828 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9711968 -79.5312978 --radius 85 --facing --examples 3
```

Individual requests for the control and these three leads returned
HTTP 400, code 100, subcode 33. The cause remains unknown. The
separately licensed Commons files above come from a different sequence
than these three examples.

## Perejil and Avenida Central

At 10:56 UTC on 29 December 2026 the San Felipe control returned
543 IDs from 18 sequences within 50 m, including the known image.
These separate 85 m searches overlap. A panorama or a matching
direction is a lead only.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| P.H. Bella Vista w382572620 | 1,379 | 63 | 289 | 33 | [5 Jan 2024](https://www.mapillary.com/app/?pKey=344521118636714) |
| Carmana w1568985181 | 507 | 29 | 147 | 21 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=834329878566089) |
| P.H. Connie w297689217 | 539 | 26 | 199 | 23 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=263375080124674) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9764838 -79.534527 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9746747 -79.5353712 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9743331 -79.5355101 --radius 85 --facing --examples 3
```

Individual requests for the control and all three examples returned
HTTP 400, code 100, subcode 33. We could not determine why. No image
from these searches was used. An [open research task](models/skyline/bellavista.md#help-with-one-detail)
is to identify the two roof sections of Bella Vista in one verified view.

## Hospital Nacional and neighbouring clinics

At 11:10 UTC on 29 December 2026 the San Felipe control returned
543 IDs from 18 sequences within 50 m, including the known image.
These separate 85 m searches overlap. A panorama or a matching
direction is a lead only.

| Target | IDs | Sequences | Candidates | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Clínica Bella Vista w611285973 | 269 | 14 | 48 | 10 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=358167420704751) |
| Centro Médico w1569293686 | 686 | 19 | 208 | 18 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=419768377510976) |
| Hospital Nacional r18042490 | 482 | 19 | 158 | 12 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=998717611801504) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9737754 -79.534458 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9724549 -79.5332496 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9726746 -79.5336405 --radius 85 --facing --examples 3
```

The four individual requests, including the control, returned HTTP 400,
code 100 and subcode 33. The cause is unknown. No Mapillary image
was used. The [CC0 hospital photograph](models/skyline/nacional.md#the-photo)
is a separate source.

## Calles 33 and 34

At 11:26 UTC on 29 December 2026 the control at San Felipe returned
543 IDs across 18 sequences within 50 m, including the known image.
Four separate 85 m searches around the Calidonia buildings gave the
following leads. These searches overlap. Do not add the counts.

| Site | IDs | Sequences | Facing or panorama | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Hospital Maternidad | 112 | 2 | 16 | 2 | [14 Nov 2015](https://www.mapillary.com/app/?pKey=2035303363275809) |
| Hospital del Niño | 436 | 10 | 83 | 9 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=781274380812964) |
| Escuela Panamá | 379 | 12 | 56 | 4 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=975695280757920) |
| Hotel Innfiniti | 189 | 18 | 42 | 7 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=337450072570526) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.96914 -79.533067 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9685471 -79.5330928 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9678428 -79.5338456 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9678585 -79.5347187 --radius 85 --facing --examples 3
```

Individual requests for those four examples and the control again
returned HTTP 400, code 100 and subcode 33. The cause remains unknown.

### Looking for a second angle

We checked six separate images on Wikimedia Commons. All six
are by [edward](https://www.mapillary.com/app/user/edward), 27 August 2025,
from Mapillary sequence `t95PN0WAXoOs7iJvBujZbg`. Each file has an
individual [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
statement. The [source records](models/skyline/nino.sources.json) include
separate credit, revision and file digest for every view.

| UTC | Listed heading | Mapillary | Commons revision |
| --- | ---: | --- | --- |
| 14:28:19 | 62° | [789995120082570](https://www.mapillary.com/app/?pKey=789995120082570) | [1316633376](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316633376) |
| 14:28:49 | 51° | [1068814945401414](https://www.mapillary.com/app/?pKey=1068814945401414) | [1316635743](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316635743) |
| 14:29:16 | 92° | [775144575012258](https://www.mapillary.com/app/?pKey=775144575012258) | [1316633192](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316633192) |
| 14:29:32 | 89° | [714753634926443](https://www.mapillary.com/app/?pKey=714753634926443) | [1316632670](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316632670) |
| 14:29:39 | 90° | [1845255203038397](https://www.mapillary.com/app/?pKey=1845255203038397) | [1316630317](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316630317) |
| 14:30:00 | 90° | [999406842224248](https://www.mapillary.com/app/?pKey=999406842224248) | [1316633645](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316633645) |

The coordinates follow the Balboa and Ecuador approaches. Some headings
disagree with the apparent forward view along the road. Trees, fences and
other buildings obscure much of the campus. None establishes which
building has the red entrance in [Virpana’s photograph](models/skyline/nino.md#the-red-portal).
No part of a Mapillary photo was incorporated into geometry or imagery.
Keep credit, source and licence with any reuse of the photographs,
identify changes and apply the same or a compatible licence to adaptations.

## Avenida Ecuador west of México

At 11:44 UTC on 29 December 2026, the known San Felipe control returned
543 images in 18 sequences within 50 m. The three 85 m searches around
the Calidonia outlines overlap. One example panorama is shared between
Las Dunas and Cancún. A nearby ID cannot verify a building.

| Site | IDs | Sequences | Facing or panorama | Candidate sequences | Example metadata |
| --- | ---: | ---: | ---: | ---: | --- |
| Las Dunas | 263 | 15 | 54 | 7 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=975695280757920) |
| Turístico Cancún | 343 | 25 | 68 | 8 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=975695280757920) |
| Residencial México | 508 | 24 | 118 | 9 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=311086588708325) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9682066 -79.5344777 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9682392 -79.5345645 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9685067 -79.5344607 --radius 85 --facing --examples 3
```

The example lookups and known control returned HTTP 400, code 100,
subcode 33 at the individual image endpoint. The cause remains
undetermined. The counts come from sequence metadata.

### Palms and hedges

We inspected six images from the sequence `t95PN0WAXoOs7iJvBujZbg`
on Wikimedia Commons, individually credited to
[edward](https://www.mapillary.com/app/user/edward), Mapillary,
27 August 2025, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The [register](models/skyline/ecuadoroeste.sources.json) includes a
revision link, file digest and attribution per image.

| UTC | Listed heading | Mapillary | Commons revision |
| --- | ---: | --- | --- |
| 14:30:04 | 90° | [1493821001953689](https://www.mapillary.com/app/?pKey=1493821001953689) | [1316632416](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316632416) |
| 14:30:47 | 82° | [4145038572410373](https://www.mapillary.com/app/?pKey=4145038572410373) | [1316636008](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316636008) |
| 14:30:52 | 80° | [779891474590370](https://www.mapillary.com/app/?pKey=779891474590370) | [1316630162](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316630162) |
| 14:30:56 | 76° | [2284748568650631](https://www.mapillary.com/app/?pKey=2284748568650631) | [1316630670](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316630670) |
| 14:31:01 | 76° | [3867444936732429](https://www.mapillary.com/app/?pKey=3867444936732429) | [1316629962](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316629962) |
| 14:31:05 | 74° | [654468153848091](https://www.mapillary.com/app/?pKey=654468153848091) | [1316632528](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316632528) |

The first two views show yellow kerbs, turf and tall palms. Later
views show groups of clipped hedges. Some headings disagree with
the apparent direction of travel. These observations inform the
type of planting along the corridor. They do not establish an exact
tree position, a measured island width or any of the three façades.

The models use original geometry. No photographic pixels, text, people
or vehicles were reproduced. Keep individual source, author, licence
and change notices with any future reuse of the photographs. Release
adaptations under the same or a compatible licence.

## Basílica Don Bosco and Avenida Central

On 29 December 2026 at 12:09 UTC, the San Felipe control returned
543 images in 18 sequences within 50 m, including the known image.
The following searches use a radius of 85 m. Some areas overlap.
The facing filter includes panoramas. These counts describe metadata.

| Site | IDs | Sequences | Facing or panorama | Candidate sequences | Example |
| --- | ---: | ---: | ---: | ---: | --- |
| Basílica Don Bosco | 533 | 25 | 89 | 15 | [6 Jan 2024](https://www.mapillary.com/app/?pKey=802873588524538) |
| Edificio Central | 620 | 34 | 197 | 25 | [7 Jan 2024](https://www.mapillary.com/app/?pKey=1531194380942092) |
| La Granja | 629 | 30 | 148 | 20 | [2 Oct 2018](https://www.mapillary.com/app/?pKey=1411569022556217) |
| Saloon | 710 | 35 | 182 | 24 | [7 Jan 2024](https://www.mapillary.com/app/?pKey=1508707026750420) |

```sh
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9708707 -79.5380701 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9707247 -79.5374515 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9712699 -79.5378167 --radius 85 --facing --examples 3
.cache/mly-tools/bin/python scripts/mapillary_refs.py --near 8.9703587 -79.5375525 --radius 85 --facing --examples 3
```

The individual image endpoint returned HTTP 400, code 100, subcode 33
for these four examples and the San Felipe control. The cause remains
unknown. No visual claims here depend on these candidates. The
[church guide](models/skyline/basilica.md#two-views-of-the-façade)
identifies the two independent photographs actually inspected.

## Balboa and Calles 42–43 · checkpoint 47

The automatic screens observed 1,587 nearby capture IDs at Torre BAC,
847 around Calle 43 and 609 at the Calle 42 stop. Respectively 668, 314
and 281 passed the directional filter. These counts can include overlapping
coverage. Six individual Commons copies of Mapillary frames were checked
separately. See the [evidence notes](SOURCES.md#checkpoint-47) for limits.
No Mapillary tiles, keys or photographs are in the model files.

## Eastern Avenida Balboa · checkpoint 48

Five automatic screens found nearby coverage. Candidate counts were
475 near the hotel pair, 325 near Waters, 511 near Los Delfines, 298
near Villa del Mar and 590 near Parque Urracá. These neighborhoods
overlap and the counts are not unique photographs. Six distinct
licensed frames from two groups contributed observations. The two
neighbour assignments are tentative. All other matches, including
records that could not be retrieved after a rate limit, were excluded.
See [source notes](SOURCES.md#checkpoint-48).

## Direct photographs in a model record

Follow the approved discovery command first. Resolve a selected public capture with the local backend and confirm its original ID, UTC timestamp, contributor and subject. Review the applicable [image notice](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) and linked terms for that use. For a panorama, check the bearing against the street. An image under a roof or inside the neighboring property can pass an angle filter.

The [Decapolis register](models/skyline/decapolis.sources.json) shows the required metadata. Record the SHA-256 of the reviewed image rendition, width, date, observation, stable capture and creator links. Keep tokens, signed CDN addresses and downloaded pictures out of the project. The gallery opens a reviewed direct capture on Mapillary. Wikimedia Commons files keep their credited thumbnails. Run `node scripts/check_sources.mjs` and check the record on the contributor map.
