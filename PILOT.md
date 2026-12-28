# 13 · Adaptive neighborhood loading trial

The production viewer still uses the 2 km grid. This experiment builds
two temporary viewer variants on loopback using [Vite](pilot/server.mjs).
The control uses the current loader. Both get identical camera and
measurement hooks. Only the experimental build substitutes a loader.
The six regions, 24 work areas, native GLBs, replacements, terrain
generator and published URLs are unchanged.

## How the pilot works

* [Packing](pilot/pack.mjs) reads all 768 tiles, preserving the source
  checksum and WGS84 origin and scale. Coordinates remain metres east
  and south, with height up. A parent with over 65,536 bytes of compact
  road and building JSON or over 256 footprints splits recursively down
  to 1 km, 500 m or 250 m. A feature goes to one child by the centre
  of its bounds. Parent, feature class, OSM ID and input row distinguish
  parts in this pinned source. Keep the OSM ID for replacement and picks.
* Each padded bounding box posts its owner or correction page to all
  intersected 250 m cells. The [query](pilot/spatial.js) unions their
  postings within 500 m of the actual target, including negative cells
  and far owners. Padding is 2 m for footprints, half the nominal road
  width plus 3 m for roads. Boxes can overfetch on curves. Existing
  clipped way parts remain distinct. No new feature cuts are made.
* The parent keeps integer centimetre road deltas and all footprints.
  Keeping the complete road list allows the terrain stripe and Metro
  support clearance to use the same input. Holes, platforms, narrow or
  complex outlines and special structures stay at full precision.
  Eligible convex footprints use a 20 cm grid until their small
  correction page restores the original centimetre vertices. Maximum
  coarse error per axis is 10 cm. The correction is residual data only.
  There is no second owner of the OSM feature. The parent keeps all
  heights, IDs and attribution.
* [Loading](pilot/runtime.js) retains the viewer's wider context range
  and adds remote owners from the focus query. Detail enters below
  1,850 m camera distance and exits at 2,200 m. A coarse mesh stays
  visible until all requested corrections for that parent are available.
  The new mesh replaces it in one frame. This rebuilds a full parent
  building mesh even for a small change. The road and building triangle
  counts generally remain high.
* The [queue](pilot/pool.js) gives nearest focus owners priority. It
  permits two concurrent neighborhood fetches and adds at most one new
  neighborhood mesh to the scene per rendered frame. It defers that
  addition on a native swap frame. This bounds scene attachment, not
  actual GPU driver uploads or CPU construction time. The independent
  native controller, initial index request and global city layers are
  outside the queue. The 4 MiB LRU limits cached response buffers only.
  Parsed active data, the index, scene geometry and textures are additional.
  A failed request retries once. A failed child keeps the whole previous
  building mesh available and a new visit can retry. An unavailable
  parent with no cached representation can still leave a gap.

## Reproduce

Use the same Node 24, npm dependencies and local Chrome as the
[main viewer](README.md). Run the comparisons sequentially from the root.

```sh
mkdir -p .cache/pilot13
node pilot/measure.mjs adaptive
node pilot/measure.mjs base
node pilot/report.mjs
```

For interactive inspection run `node pilot/serve.mjs adaptive` and
`node pilot/serve.mjs base` in separate terminals. Compare
[adaptive](http://127.0.0.1:4183/#long) with
[control](http://127.0.0.1:4182/#long). Close both with Ctrl-C.
Other stops include `#C3-line`, `#S3-azucar`, `#S1-viaduct`,
`#S4-lucre`, `#E2-close`, `#E2-pedregal`, `#view-9` and `#view-15`.
The one-off fault injection and assertions described below were separate local checks. Metrics and inspection frames stay in the ignored pilot directory.
No credentials or remote tiles are required. The existing open data
[credits and licences](README.md) apply to the in-memory derived data.

## Results on 013fada

**Keep production unchanged.** The isolated loader fixed one coverage
gap and reduced transferred bytes. The first homepage took 7.03 s to
settle instead of 1.91 s on desktop and 10.45 s instead of 1.56 s on
the emulated phone. It also increased request counts. Reassembling
whole blocks and submitting many partial frames cost more than the
saved transfers on loopback.

The following are matched Chrome runs on the Mac mini. Each profile
started at the homepage, visited 72 stops in order with a 500 m focus
around the camera target, then visited nine controls, repeated Villa
Lucre and returned home. Desktop was 1280 × 800 and phone emulation
390 × 844. Control and pilot used gzip level 6 and HTTP no-store.
The pilot also had its own 4 MiB response cache. Each cell below gives
control then pilot. These are samples from one run per variant and
viewport, including local CPU contention. They do not predict phone
hardware, GPU timing or network latency.

| 72 stops, excluding initial home | Desktop | Phone |
| --- | ---: | ---: |
| City response bodies, MB | 9.999 → 4.756 | 9.999 → 4.564 |
| City requests | 316 → 395 | 316 → 398 |
| Median first frame with a resident tile, ms | 80 → 95 | 73 → 87 |
| Median settled frame, ms | 97 → 315 | 129 → 303 |
| p95 settled frame, ms | 831 → 4,584 | 579 → 6,414 |
| p95 of stop-level p95 CPU submission, ms | 13.4 → 45.7 | 10.7 → 37.3 |
| CPU submissions over 16.7 ms | 2 / 206 → 162 / 1,204 | 1 / 206 → 151 / 1,204 |
| Estimated missed 60 Hz intervals | 381 → 2,642 | 261 → 4,540 |
| Peak sampled JS heap, MB | 513 → 652 | 585 → 586 |
| Peak resident tile attribute arrays, MB | 141.65 → 141.65 | 141.65 → 141.65 |

HTTP body bytes omit headers and include the city manifest and pilot
index when requested. Across all 84 visits including home and global
resources, body totals fell 37.3% desktop and 37.9% phone. The cold
desktop home city bytes fell 22.6%, from 1,668,364 to 1,292,011.
First-frame timing is a proxy. A resident tile can be from a previous
view. The missed interval estimate sums rounded excess gaps between
animation callbacks while awaiting readiness, including loader stalls.
It cannot measure dropped GPU frames. JS heap readings include garbage
awaiting collection. Attribute bytes exclude textures and global models.

**What saved bytes.** The 52.4% desktop and 54.4% phone city reductions
on the 72-stop walk combine encoding, memory reuse and page selection.
An independent cold calculation in `report.mjs` uses only intersecting
owners, excludes the wider context and startup index, and sums gzip
bodies anew at each target. Original JSON used 13,893,371 bytes. Exact
integer deltas alone used 10,571,592. With the coarse rings and selective
corrections that fell to 10,460,078, only a further 1.05% for 505 extra
requests. The one-time index costs 83,235 compressed bytes. There were
62 split parents, 1,525 occupied leaves including unsplit tiles and
663 correction pages. The next experiment should try packed exact
geometry and exposure of long features without per-view refinement.

| Control after district walk | Desktop city kB | Phone city kB | Desktop settled ms | Phone settled ms |
| --- | ---: | ---: | ---: | ---: |
| C3 Line 1 | 1,681 → 979 | 1,681 → 979 | 665 → 3,009 | 664 → 3,928 |
| Pan de Azúcar | 230 → 175 | 248 → 186 | 241 → 1,816 | 322 → 1,817 |
| S1 viaduct | 76 → 68 | 76 → 68 | 101 → 1,204 | 180 → 1,095 |
| S4 Villa Lucre | 256 → 185 | 279 → 203 | 213 → 1,075 | 304 → 1,981 |
| E2 Don Bosco | 495 → 358 | 472 → 340 | 393 → 2,564 | 350 → 3,086 |
| E2 Pedregal | 15 → 14 | 15 → 14 | 121 → 451 | 132 → 544 |
| Long road | 5.3 → 6.6 | 5.3 → 6.6 | 389 → 2,552 | 337 → 3,066 |
| Tocumen | 699 → 145 | 781 → 195 | 657 → 3,618 | 927 → 4,657 |
| Centenario | 104 → 86 | 104 → 86 | 568 → 3,551 | 522 → 5,360 |

These controls are warm, order-dependent city traffic. The owner's
earlier airport and Centenario archive comparison measured unchanged
3D membership. In this trial geometry counts stayed the same there.
At 83 of 84 visits per viewport, rendered triangle and building record
counts matched. No triangle benefit was demonstrated at C3 (1,102,708
desktop) or Pan de Azúcar (1,351,228 desktop and 733,794 phone).

The exception was **w467678477**. Both control captures show bare ground
near its western endpoint. Both experimental captures show a road rising
from the lower edge. The original midpoint owner 20_-18 lies outside
the control range. The experimental query loads its 619-point way whole.
The additional tile raises the triangle count from 12,762 to 19,642.

All 121,842 parts round-tripped exactly with corrections, including
multiple pieces of 221 road IDs and three building IDs. Tests cover
negative corners, the X = 4,250 m Lucre seam, both Domingo Díaz roads,
S1, the long way and full parent road inputs. Six picks passed per
profile and variant. C3 w581776360 retained its estimated 21.6 m
platform and Pedregal w684868244 its 15 m tag. The browser recovery
test forced two child 503 responses, picked the station over the
fallback, crossed the zoom band, recovered all 618 local building
records and rejected a late request after reversing direction.
The experiment injects hooks by matching the current source text.
Recheck integration after any loader change. Parent failures remain
untested and can prevent readiness. Detail is initially enabled within
the hysteresis band.
