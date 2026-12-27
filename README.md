# Open PTY

Explore Panama City in a standalone Three.js map. Start over the bay, then
visit Plaza Mayor, Avenida Balboa, downtown or Punta Pacífica. Drag to pan,
right-drag to orbit and scroll to zoom. On touchscreens drag with one finger
or use two to orbit and pinch. Select a building for its height basis and
source. The compass faces north on click. The scale approximates horizontal
distance at the camera target.

## Run locally

Use Node 24 with npm and a WebGL 2 browser. The generated map is included.
No API keys, remote basemap or imagery services are needed.

```sh
npm ci
npm test
npm run dev -- --port 5178 --strictPort
```

Visit http://127.0.0.1:5178/. In a second terminal run `npm run capture`
with Chrome installed. Playwright Core visits each camera on desktop and
emulated mobile, logs render counters and writes local PNGs in
`.cache/preview/`. Set `PTY_URL` to test another local port. Run
`npm run build` for the static site in `dist/`, served at the domain root.

## Rebuild the geography

Use Python 3.12 and uv. Run from the repo root.

```sh
uv venv --python 3.12 .cache/venv
uv pip install --python .cache/venv/bin/python -r requirements.txt
.cache/venv/bin/python scripts/download.py
.cache/venv/bin/python scripts/city.py bay
.cache/venv/bin/python scripts/check.py
npm test
```

The downloader reuses one ignored Panama PBF, checks the provider's MD5
before replacing it on `--refresh`, limits downloads to 100 MiB and
reserves that space against a 512 MiB cache cap. The public
[Geofabrik extract](https://download.geofabrik.de/central-america/panama.html)
changes daily. Match the SHA-256 and replication timestamp in
[the ledger](public/city/manifest.json) for the same input. A newer PBF
will produce different data. Recheck replacements and coast before publishing.

Each tile covers 2 km × 2 km. The origin is WGS84 longitude −79.52,
latitude 8.97. X = (lon + 79.52) × 109967, Z = (8.97 − lat) × 110601.
Y is height above flat ground, in metres. This local approximation is
intended for visualization. Longitude scale varies away from the origin.
Tile coordinates floor X and Z divided by 2000. Polygon rings are open
arrays of [X, Z] in global metres, exterior first followed by holes.

- Land is polygonized from directed OSM coastline ways and the frame.
  Land lies to the left of travel. Vegetation and inland water come from
  tagged areas. These three layers are clipped to the grid.
- Roads store [way ID, approximate class width, bridge flag, points].
  Tunnels tagged yes and highway areas are skipped. Bridge decks use a
  nominal elevation. Street widths, junctions and grade separation are schematic.
- Buildings store [OSM reference, height in metres, basis, rings]. A w
  prefix denotes a way and r a relation. The centroid assigns the tile.
  Explicit height tags in metres or feet take precedence, then
  building:levels × 3.2 m, then type defaults in scripts/city.py (6 m
  for unknown types). OSM tags may themselves be estimates. Extrusions
  omit parts, setbacks, roof shapes and terrain.
- The viewer suppresses the union of landmark replacement IDs. Independent
  [skyline](models/skyline/README.md) and [Casco](models/casco/README.md)
  modules export build(THREE) with ground-centred Groups, WGS84 coordinates,
  height and references. These are interpretive models. Reuse this interface
  or invert the coordinate formulas for a future exporter. No external
  city engine or checkout is required.

## Coverage and attribution

See [the batch log](QUEUE.md) for checks and remaining gaps. Unmapped areas
and data beyond the coverage boundary can appear empty. This is a visual
model and cannot establish building dimensions or navigable water.

Map database and derived tiles © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The editable derived database is in `public/city/`. Keep the attribution
visible and the database available under the same licence when sharing.
The model directories credit individual Wikipedia and Commons references.
No reference photos are distributed. Three.js is MIT licensed.

The default download targets the reviewed dated snapshot while Geofabrik
retains it. If it expires, use a local copy with the same hash or explicitly
refresh to a new extract. The December 26 snapshot contains overlapping
commercial outlines on OSM layers 1 and 2. Both are preserved in the tiles.
The viewer shows the larger w1371662105 and hides the coincident w388733604
roof for this snapshot.

Optional backend tools can import `mapillary_token` from
`scripts/mapillary_auth.py`. It reads MAPILLARY_ACCESS_TOKEN first, then the
local file `~/.config/open-pty/mapillary.token`. Keep any file owner-readable
only. The viewer and map build do not use this credential.

The ODbL notice applies to the database. No separate licence for original
code or models has been selected by the owner.
