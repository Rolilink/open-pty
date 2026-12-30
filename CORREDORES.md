# Corredor Norte and Sur, Río Abajo and two stadiums

In **City tour & districts**, use **Stadiums and crossings** to open any of these views.
A direct link such as `/#C4-bay` works on either local server. The district
codes identify work packages. They do not define administrative boundaries.

| Views | What to inspect |
| --- | --- |
| `#C3-norte`, `#C3-deck` | North corridor loop ramps and two overpasses |
| `#Carew-park`, `#Carew-diamond`, `#Carew-stands` | Baseball field, grandstand and youth field next door |
| `#C4-bay`, `#C4-road`, `#E1-shore` | Bay crossing, eastbound pavement and Costa del Este approach |
| `#C4-estuary`, `#C4-river` | Río Abajo outlet, tidal flats and upstream crossings |
| `#E1-access` | Corredor Sur above the Costa del Este access roads |
| `#E1-stadium`, `#E1-gate`, `#E1-bowl`, `#E1-pitch` | Football stadium, west entrance, stands and athletics track |

## Trace and model coverage

[The ledger](corredores.json) follows each directed motorway way with the
exact OSM name, chaining end nodes to start nodes. The selection excludes
ramps and the short trunk extension of Norte. It covers 169 named motorway
ways from the December 26, 2026 Panama extract. Distances are horizontal
metres in the local city projection. The tile list records the cells an
axis intersects, independent of the base map's owner tile.

| Trace | Start and end nodes | Ways | Metres | Detailed metres |
| --- | --- | ---: | ---: | ---: |
| Norte outbound | 496174939 → 3905570498 | 56 | 28,676.07 | 1,885 |
| Norte return | 3905570498 → 1895031102 | 51 | 28,738.99 | 1,701 |
| Sur outbound | 290300933 → 324030611 | 31 | 18,665.07 | 8,952 |
| Sur return | 324028344 → 5393062376 | 31 | 18,653.10 | 8,664 |

This is a connectivity check of mapped motorway geometry. It does not
test legal turns, payment requirements, live access, travel times or
connections between the two highways. The endpoints describe the source
ways. The [western extension](WEST.md) models both Sur tunnels w26488072 and w386415590 and the El Dorado interchange.
Other stretches outside the detailed sections retain the generic streets.

[The detailed layer](public/crossings.json) replaces 32 mainline ways
and two ramps. [The generator](scripts/corredores.py) samples the source
axes at intervals up to 8 m. The 50 m terrain grid informs an estimated
longitudinal profile limited to 6.5% between samples. The viewer cuts the
same adaptive surface as Vía Centenario. The two detailed projects do
not share replacement IDs. Heights use the city sea datum.

- [Norte w29418704](https://www.openstreetmap.org/way/29418704) and
  [w29418716](https://www.openstreetmap.org/way/29418716) pass above two
  loop roads w29418403 and w82930617. Estimated pavement levels are
  59.5 and 51.5 m at the crossings. Seven nearby OSM woods contribute
  1,028 illustrative crowns within a 325 m radius. The same
  [setbacks](scripts/woodland.py) apply as at Vía Centenario.
  [w179141198](https://www.openstreetmap.org/way/179141198) is tagged
  `building=roof`, `layer=1`. The canopy has an estimated 7 m height
  over the ramp pavement with four corner posts. The transition to
  generic streets beyond the roof remains approximate.
- [Sur w26488019](https://www.openstreetmap.org/way/26488019) and
  [w26488153](https://www.openstreetmap.org/way/26488153) span 2,369
  and 2,365 m. A gentle estimated crown rises from 8 to 11.5 m. Twin
  pier columns extend below the modeled water surface. The eastern
  access bridges w29408034 and w29408038 have separately placed bents
  to clear the streets below. Widths, transitions to generic surfaces,
  barriers, lights, spans, pier stations and embankments are estimates.
- [Río Abajo w81983807](https://www.openstreetmap.org/way/81983807)
  ends on the coast. Its final 1,400 m use a painted channel 14 m wide
  and 22 m wide over the last 500 m, clipped around nearby building and
  nonbridge road footprints. Widths are illustrative. The two mapped
  tidal flats [w1478721556](https://www.openstreetmap.org/way/1478721556)
  and [w1478721557](https://www.openstreetmap.org/way/1478721557) frame
  the seaward channel. Their angular edges are retained on the water
  surface. There is no simulated tide, depth or flow.
- [Rommel Fernández](models/skyline/estadio.md) replaces r9080390 at
  9.0358700, −79.4694750. Its modeled top is 26.52 m above the pad.
  [Rod Carew](models/casco/beisbol.md) replaces w179147526 at
  9.041555057, −79.545403803, with a modeled top of 36.88 m. It is
  near Vía Centenario and outside the C3 and S3 sample circles. Its
  separate youth-field stand w179147533 remains. Both stadium heights
  are estimates. The pads hold vertices level across coarse grid cells.

## Evidence

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) via
[Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html).
See [viewer guide](GUIDE.md) for Copernicus attribution and source hashes,
and each stadium's notes for Commons and dimensional references.

The [backend lookup](MAPILLARY.md) sampled unique image IDs and sequences.
Only the listed public viewer observations were visually checked.
Mapillary photographs are credited under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
No reference image or coverage tile is distributed.

| Latitude, longitude | Radius | IDs / sequences | Reference and limitations |
| --- | ---: | ---: | --- |
| 9.0008225, −79.4872083 | 175 m | 369 / 39 | [kaart_1, 2024-01-08](https://www.mapillary.com/app/?pKey=769695198604044) · two lanes, concrete side barrier, single-arm lamps |
| 9.0079291, −79.4792969 | 175 m | 543 / 38 | [kaart_4, 2024-01-07](https://www.mapillary.com/app/?pKey=1696427191158476) · divided road toward towers, verge palms |
| 9.0387878, −79.5328311 | 175 m | 847 / 40 | [kaart_2, 2024-01-07 local](https://www.mapillary.com/app/?pKey=357957387030661) · open rail and tree cover above ramp |
| 9.0358701, −79.4694703 | 175 m | 1,238 / 46 | [kaart_4, 2024-01-07](https://www.mapillary.com/app/?pKey=761610626181085) · curved stadium frontage before later renovation views |
| 9.0415554, −79.5454040 | 500 m | 1,361 / 31 | [kaart5, 2024-01-10](https://www.mapillary.com/app/?pKey=904976008296896) · roadside only, stadium unconfirmed from this position |
| 9.0080648, −79.4823523 | 500 m | 3,459 / 80 | Vicinity metadata only. No direct confirmation of the outlet width |

## Reproduce

After the [regional rebuild](GUIDE.md#rebuild-the-geography), run
`.cache/venv/bin/python scripts/corredores.py`, then
`.cache/venv/bin/python scripts/test_corredores.py` and `npm test`.
The PBF and woodland cache must match the manifest. Start the production
preview on port 4178. Use a second terminal with local Chrome for the
following desktop and emulated phone checks. The command generates
temporary review frames under the ignored inspection directory.

```sh
node scripts/inspect.mjs E1-gate E1-bowl E1-stadium E1-pitch Carew-park \
  Carew-diamond Carew-stands C4-estuary C4-river C4-bay C4-road \
  E1-shore E1-access C3-norte C3-deck
```
