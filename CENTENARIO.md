# Arraiján Centro to Panamá via Puente Centenario

Select **Vía Centenario** in the viewer. Choose a direction and city
connection, then a stop. **Road** and **Overview** switch camera scale.
Drag the distance slider to inspect a position. Release it to update
the bookmark URL. Close the panel with × to continue exploring the city.

| Stop | Road | Overview |
| --- | --- | --- |
| Arraiján Centro | `/#drive-start` | `/#drive-start-wide` |
| Burunga tunnels | `/#drive-tunnel` | `/#drive-tunnel-wide` |
| Western forest | `/#drive-west` | `/#drive-west-wide` |
| Canal crossing | `/#drive-bridge` | `/#drive-bridge-wide` |
| Eastern forest | `/#drive-east` | `/#drive-east-wide` |
| La Paz overpass | `/#drive-city` | `/#drive-city-wide` |
| Tumba Muerto ramp | `/#drive-city-alfaro` | `/#drive-city-wide-alfaro` |

Append `-back` before any `-alfaro` suffix for the other direction.
For example, `/#drive-city-back-alfaro` looks into the return ramp.
Numeric positions are metres from the selected origin, as in `/#drive-24685`.
The distances below use the project's local projection. This is a
visual reconstruction. Do not use it for navigation or clearance decisions.

## Directed traces

| Connection | Start → end OSM nodes | Length | OSM edges |
| --- | --- | ---: | ---: |
| Arraiján → La Paz | 2036257802 → 1608197340 | 24,752.64 m | 479 |
| La Paz → Arraiján | 1608197375 → 2036257802 | 26,738.02 m | 467 |
| Arraiján → Ricardo Joaquín Alfaro | 2036257802 → 12010029030 | 25,950.12 m | 542 |
| Ricardo Joaquín Alfaro → Arraiján | 324297996 → 2036257802 | 27,095.22 m | 501 |

The [town origin](https://www.openstreetmap.org/node/2036257802) feeds
w160390028. At [n1724367811](https://www.openstreetmap.org/node/1724367811)
the eastbound route joins w1262628878 with about 33 m left before
[w1329174232](https://www.openstreetmap.org/way/1329174232). The scene
includes the full 1,295 m of that approach. Follow w147612785 over the
Canal. On the return, w147612784 leads back through
[w1329174229](https://www.openstreetmap.org/way/1329174229) and
[n1608212029](https://www.openstreetmap.org/node/1608212029), then
w147614169, [w147614184](https://www.openstreetmap.org/way/147614184)
and Panamericana w1000539352. The traces avoid the gated Vía Huile shortcut.

Vía Centenario becomes Avenida La Paz at
[n1608197388](https://www.openstreetmap.org/node/1608197388) and
[n1608197391](https://www.openstreetmap.org/node/1608197391).
The [outbound](https://www.openstreetmap.org/way/147613383) and
[return](https://www.openstreetmap.org/way/563650048) decks pass over
Avenida Ricardo Joaquín Alfaro, known as Tumba Muerto. To reach that
road, take the [separate exit](https://www.openstreetmap.org/way/42936329)
onto w621247286. From Alfaro, the
[return ramp](https://www.openstreetmap.org/way/147613394) continues
via w1264540514 and w147613382.

[Route extraction](scripts/routes.py) follows directed public roads using
pinned mainline nodes. It excludes service roads, private, loading,
destination-only and conditional access, and blocks gates. It checks
mapped generic static turn restrictions, including r8620113 and r14496291.
Vehicle-specific exceptions, ambiguous tags, live closures and lane-level
turn guidance remain outside this check. [The ledger](routes.json)
includes nine shorter checks around both Canal crossings.

## Geometry and limitations

The [generated layer](public/centenario.json) includes the full polylines
of 137 ways. Of 87 named motorway and trunk ways, 85 use the
[road renderer](models/skyline/centenario.md) and two use the existing
[bridge](models/casco/bridge.js). Each route stores X, Z and cumulative
distance per node plus one way ID per edge. That ID selects the road
height even where two roads cross in plan. The deck follows the modeled
104 m ties and the estimated 110.5 m crown.

The [generator](scripts/centenario.py) smooths the regional DEM samples
along connected roads. Estimates use a 6.5% motorway and trunk grade
cap and 9.5% elsewhere. Shared pavement at forks is leveled. The two
bores have estimated 110 m floors, 5.5 m minimum clearance above the
bare surface, concrete collars and lids. Their interior finish is
schematic. The terrain uses a 5 m mesh near the corridor interpolated
from a 50 m source grid. The finer mesh represents cuts and fills.
It adds no survey precision. Road widths, junctions, retaining faces,
lighting, supports and water levels are approximate. Angular mapped bends,
overlapping lane paint, missing generic buildings and abrupt changes
to the simpler street rendering can be visible.

The [woodland generator](scripts/woodland.py) seeds 40,837 crowns within 235 m
of named ways, in OSM natural=wood or landuse=forest polygons on land.
It excludes mapped development, buildings, water, wetlands, rail and roads,
checking features beyond their owner tile. The grass tint near rural
shoulders is an estimate. [Canopy tiles](public/woodland/) store X and Z
in metres, radius and height in decimetres. Each [woodland mesh](models/casco/woodland.md)
uses one draw call and no shadow pass. Tree locations, species and canopy
edges are illustrative. The planting band ends abruptly in some overviews.

## Representative checks and attribution

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
via [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html),
December 26, 2026. The [viewer guide](GUIDE.md) supplies the ODbL 1.0 terms
and Copernicus WorldDEM-30 credit. The model directories include other
source credits. The [reference helper](MAPILLARY.md) returned the following
unique image and sequence counts within 175 m. Proximity alone does not
verify the subject. The visual observations come from individual public
Mapillary views checked by the project team, credited under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

| Sample latitude, longitude | IDs / sequences | Viewer and observation |
| --- | ---: | --- |
| 8.96156, −79.65388 | 379 / 18 | [kaart_1, 2024-01-10](https://www.mapillary.com/app/?pKey=358332150127660) · concrete box and transverse beams |
| 8.99010, −79.64860 | 337 / 25 | [kaart_1, 2024-01-07](https://www.mapillary.com/app/?pKey=986188192873441) · metal rail, grass and dense trees |
| 9.03100, −79.63520 | 407 / 22 | [kaart_1, 2024-01-10](https://www.mapillary.com/app/?pKey=1922165014867906) · central stay barrier and outer rails |
| 9.02744, −79.59899 | 387 / 21 | [kaart_2, 2024-01-09](https://www.mapillary.com/app/?pKey=1077183226690852) · dashed lanes, median rail and twin-arm lights |
| 9.02419, −79.52770 | 1175 / 44 | [kaart_2, 2024-01-06 local](https://www.mapillary.com/app/?pKey=921959502661478) · poles and urban development |

No photos or raw coverage tiles are distributed.

## Reproduction

Use the [regional build sequence](GUIDE.md#rebuild-the-geography) first.
The ignored area cache is keyed to the PBF SHA-256. Rebuild it explicitly
with `.cache/venv/bin/python scripts/woodland.py` after changing extracts.
For the reviewed input, rerun the following from the repository root.

```sh
.cache/venv/bin/python scripts/routes.py
.cache/venv/bin/python scripts/centenario.py
.cache/venv/bin/python scripts/test_centenario.py
npm test
npm run build
npm run preview -- --port 4178 --strictPort
```

In a second terminal, with local Chrome installed, generate the review
frames for desktop and emulated phone. Remove the temporary renders
from the ignored inspection directory after review.

```sh
node scripts/inspect.mjs drive-west drive-west-wide drive-bridge drive-bridge-wide \
  drive-east drive-east-wide drive-start drive-start-wide drive-tunnel drive-tunnel-back \
  drive-tunnel-wide drive-city drive-city-wide drive-city-back drive-city-alfaro \
  drive-city-wide-alfaro drive-city-back-alfaro drive-west-back drive-bridge-back \
  drive-east-back drive-288-back-alfaro drive-1715 drive-24685 drive-24710 drive-318-back-alfaro
```

The tests cover four traces, road and deck heights, seven junctions and
three feeder groups, terrain vertices, both tunnel bores, all tree setbacks,
navigation controls, a 160-input scrub and the two viewport sizes.
