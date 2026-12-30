# 12 · Balboa, Corredor Norte and Pan de Azúcar

In **City tour & districts**, open **Avenues and transfers**. The names
below are also direct links when appended as URL fragments.

| Views | What to look for |
| --- | --- |
| `#C1-yacht`, `#C1-yacht-street` | Curved balconies, sloping crown, podium and street entry |
| `#C1-cinta`, `#C1-italia`, `#C1-sur` | Cinta Costera, the Italia turn, the Balboa and Sur viaducts |
| `#C3-rivera`, `#C3-rivera-ramp`, `#C3-rivera-toll` | Juan Rivera Reyes, the loop and its open toll canopy |
| `#C3-pablo`, `#C3-pablo-ramp`, `#C3-pablo-toll` | Juan Pablo II, northern forks and toll lanes |
| `#S3-azucar`, `#S3-steps`, `#S3-below` | Pan de Azúcar, the west crossing and the road under Line 1 |

## Site records

Both native scenes are original editable Blender models in metres,
with separate named collections and synchronized Principled materials.
The GLBs have four vertex-coloured material groups each. The [ledger](models/native.json)
lists WGS84 anchors, ground elevations, exact replacements and source URLs.
Add the local GLB position to the projected anchor, east, up, south.
The native scenes use east, north, up. No external files or export-only
geometry are needed to assemble either scene.

| Site | XYZ in metres | Height above base | Editable meshes | Far / mid / full triangles |
| --- | --- | --- | ---: | --- |
| [P.H. Yacht Club](models/skyline/yacht.md) | −1138.701, 6.03, −193.603 | 196 m from [w146641906 v6](https://www.openstreetmap.org/way/146641906/history/6) | 44 | 2,217 / 7,393 / 13,367 |
| [Pan de Azúcar](models/casco/azucar.md) | 1276, 49.10, −7850.215 | 23.50 m estimated above a level pad | 85 | 848 / 3,528 / 11,940 |

[Checkpoint 26](models/skyline/balboa.md) replaces the earlier Yacht Club
scene and its two lighter meshes. Use `#C1-avenida` for the full block and
`#street-yacht` for the door. The tower has a separate mapped 57-level blade and a seven-level
podium. Only the outer record was present in the base tile. The pool,
bay counts and finishes are interpretations. The neighbouring Miramar
retains its own footprint. The station replaces three roofs and five
elevated pedestrian segments. Its stairs, lifts and trusses leave both
mapped tracks and the ground connections in the host network.

The station height tag is absent. Raw terrain near its centre is about
44.66 m. A first estimate of 48.50 m held the nearby rail nodes level
but missed an interpolated rise near the edge of the platform. The
49.10 m pad keeps the rail surface at 61.10 m over the 58 m test radius.
The host keeps generated piers outside this radius. A 5 m clearance test
uses the model pad as datum. The minimum in 2,328 overhead probes from
the raised viewer pavement was 4.945 m. Road widths and
the profile adjustment are estimates.

## Roads and vegetation

[Generation](scripts/avenidas.py) traces 25 public movements with the
directed graph and turn checks from [routes.py](scripts/routes.py). These
traces share 71 complete ways, including two additional context ways.
The [output](public/avenidas.json) records each trace and the pavement
owners. The earlier [08](WEST.md) motorway ways keep their IDs. Heights,
lane widths without tags and the position of supports are inferred.

* Ten movements cover Cinta Costera, Balboa and the Sur connections.
  The two Balboa Viaducto directions measure 263.50 and 230.62 m.
  Four short transfers use the paired links at nodes 5393062376 and
  290300933 and the ramps at 958547857 and 11691474424. The model
  continues slabs over short gaps in bridge tagging. The upper Sur
  approaches peak at 20.40 m. At the eastern fork the model fits
  two 3 m lanes without shoulders to w557454118 and w557461660 and
  a single 3.55 m lane to w82306566. These are clearance assumptions.
* Five movements connect [Juan Rivera Reyes](https://www.openstreetmap.org/way/179183837)
  and its feeders. Ten cover [Juan Pablo II](https://www.openstreetmap.org/way/82212396)
  and the Norte ramps. The upper crossing estimates are 39.10 and
  36.10 m respectively. The model leaves the lower motorway open.
  Five toll footprints have open sides and a roof with an underside.
* Shared ramp grades and openings in the inner parapets follow
  overlapping pavement. The [tests](scripts/avenidas.test.js) check
  shared points, maximum 7% model grade on the generated ways, fork
  centres, ground, lower lane clearance, toll roofs and seven ties to
  generic roads. A 25 cm sweep checks both inner lanes at centre and
  1 m either side. Generic side streets outside the checked joins may
  have abrupt transitions. Other streets under the C1 decks have no
  continuous headroom sweep. Some stripes still overlap where ramps converge.
* Nineteen single-column supports fit narrow spaces under the Cinta
  viaducts and Juan Pablo II. Their shafts reach the terrain and keep
  over 1.30 m from the centre of each shaft to surrounding road edges
  and mapped building outlines. Intermediate supports are still omitted
  where the assumed space is insufficient. The result includes long
  unsupported spans. Posts, markings and girder layouts are schematic.
  The viewer is for inspection and cannot certify navigation or clearance.
* Four streamed files add 3,058 estimated crowns. Of these, 2,805
  centres fall in OSM woodland and 483 in the WorldCover tree class,
  with overlap. Juan Pablo II uses OSM alone. The area excludes a
  425 m radius around the earlier La Amistad planting. A cross-tile
  test checks mapped obstacles, buffers and ownership including the
  earlier inline vegetation. Individual tree sizes and positions are synthetic.

## Open evidence

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL, [Geofabrik Panama](https://download.geofabrik.de/central-america/panama.html)
2026-12-26. The [source ledger](public/city/manifest.json) records the
PBF checksum. See the [WorldCover credit and terms](GUIDE.md) for the
2021 class mask. Open architectural credits and photo dates are in the
two model notes above. Public Mapillary viewer comparisons below are
attributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Only links and observations are retained.

| Contributor and capture | Observed cue |
| --- | --- |
| [macarrizo05, 2025-05-06](https://www.mapillary.com/app/?pKey=719827640391587) | Balboa frontage, dark glazing, white bands, fins and planters |
| [jorge12, 2019-01-31](https://www.mapillary.com/app/?pKey=897658180799227) | Concrete piers, ribbed crossheads, median and outside pier by the stairs |
| [kaart_2, 2024-01-06 local, 2024-01-07 UTC](https://www.mapillary.com/app/?pKey=3771821593092562) | Rivera bend, steel rail, vegetation and overhead lines |
| [kaart_2, 2024-01-06](https://www.mapillary.com/app/?pKey=3790667291222874) | View from below Juan Pablo II, wooded ramps and lights. Deck dimensions remain unknown |
| [kaartcam for Kaart, 2015-11-15](https://www.mapillary.com/app/?pKey=785273479020818) | Concrete viaduct and railings, mall and palms at the Cinta approach |

## Runtime checks

Chrome used a 1280 × 800 viewport and an emulated 390 × 844 phone.
The tower and station cards passed both mouse and touch tests. The
narrow layout places the crown below the selector. At the west stair
foot the scale bar may wrap the visible OSM credit onto two lines.
Both the station and tower retain their main silhouettes at all three
detail levels. CPU counters exclude GPU work and physical phone testing.

| Final district sample | Desktop | Emulated phone |
| --- | ---: | ---: |
| Maximum triangles, Pan de Azúcar | 1,351,228 | 733,794 |
| Maximum draw calls across 16 views | 74 | 47 |
| Highest sampled CPU submission, ms | 28.2 | 9.1 |

The separate 24 de Diciembre zoom trial measured p95 CPU submission
of 13.6 ms on desktop and 18.5 ms on the phone viewport, with maxima
of 46.9 and 24.4 ms. That trial exercised one native swap per frame at
most. The eight-site detail checks produced 48 near, mid and far views,
plus ten zoom and fallback checks. A failed full GLB request kept the
mid model selectable, and losing both higher levels retained the far model.

An earlier desktop run reached 54 ms at the Italia turn. Submission time
varies between runs. The 396,803 byte far geometry table travels with
the main script. The build still warns about its size. The adaptive
loading pilot should measure these costs before any production change.

## Reproduce

Use the [base rebuild](GUIDE.md) through checkpoint 11, including
`west.json` and the verified WorldCover raster. The Blender commands use
Python 3.13 and Blender Foundation bpy 5.3.1. The native check reopens
the scenes and imports their exported GLBs.

```sh
.venv-blender/bin/python -B models/casco/azucar.py
.venv-blender/bin/python -B models/skyline/yacht.py
.venv-blender/bin/python -B scripts/check_blender.py
.venv-blender/bin/python -B scripts/native_lod.py
.cache/venv/bin/python -B scripts/avenidas.py
.cache/venv/bin/python -B scripts/test_avenidas.py
PTY_DENSE_CHECK=1 npm test
npm run build
npm run preview -- --port 4178 --strictPort
```

In another terminal run the desktop and portrait checks with Chrome installed.

```sh
node scripts/inspect.mjs C1-yacht C1-yacht-street C1-cinta C1-italia C1-sur C3-rivera C3-rivera-ramp C3-rivera-toll C3-pablo C3-pablo-ramp C3-pablo-toll S3-azucar S3-steps S3-below S3-avenue S3-andes
node scripts/detail.mjs
```

## Calidonia Sur · checkpoint 27

Enter `#C1-calidonia-sur` for the inland view from the bay. Each exterior
below has a separate pedestrian view. The [street guide](models/skyline/sur.md)
links to the open evidence, GLBs and model estimates.

| Exterior | Pedestrian view | Subject |
| --- | --- | --- |
| `#C1-destiny` | `#street-destiny` | Destiny Tower and its shaded entrance |
| `#C1-boulevard` | `#street-boulevard` | Café Boulevard Balboa |
| `#C1-element` | `#street-element` | Element and the seven-level base |
| `#C1-atalaya` | `#street-atalaya` | Atalaya and the lower wing |
| `#C1-ecuador` | `#street-ecuador` | Palm median from the south walk |
| `#C1-balboasur` | `#street-balboasur` | Balboa sidewalk near Calle 33 |

## Calidonia Oeste · checkpoint 29

Start at `#C1-calidonia-oeste` for the section from Calle 27 Este
to the service road near Avenida Haití. The [model guide](models/skyline/oeste.md)
lists the geometry, source records, placements and limits.

| Exterior | Pedestrian view | Subject |
| --- | --- | --- |
| `#C1-officecenter` | `#street-officecenter` | Balboa Office Center and the entrance steps |
| `#C1-sands` | `#street-sands` | The Sands apartment wings and mall gallery |
| `#C1-balboaoeste` | `#street-balboaoeste` | Inland walk near Calles 25 and 26 Este |

## Marañón · checkpoint 30

Open `#C1-calidonia-maranon` then follow the three approaches below.
The [placement guide](models/skyline/maranon.md) lists model bounds,
height estimates and assembly instructions.

| Aerial view | Street view | Subject |
| --- | --- | --- |
| `#C1-bayview` | `#street-bayview` | Curved wings, central oval and recessed entry |
| `#C1-plazapacifico` | `#street-plazapacifico` | Five-level wings and a sheltered door |
| `#C1-zonapaga` | `#street-zonapaga` | Platform roof, gates and waiting area |

All existing roads remain. The roof edge steps back beside Calle 23
Este to keep clear of the rendered shoulder. The station gate leaves
the bus lanes visible. A continuous route from the gate to a nearby
crossing still needs evidence.

## Calle 31 Este · checkpoint 32

See [H2O, Edificio Daniela and the corner](models/skyline/treinta.md).

| Exterior | Street | Subject |
| --- | --- | --- |
| `#C1-h2o` | `#street-h2o` | Setback and entrance below the tower |
| `#C1-daniela` | `#street-daniela` | Courtyard block and estimated door |
| `#C1-paseotreinta` | `#street-paseotreinta` | Paving from the avenue to the side street |

## Calle 32 Este · checkpoint 33

[Compare the balcony treatments](models/skyline/calle32.md) at
`#C1-atalaya` and `#C1-element`. Then look behind the avenue at the
three lower buildings and walk southeast along their estimated entrances.

| Exterior | Street | Subject |
| --- | --- | --- |
| `#C1-balboa32` | `#street-balboa32` | Five-level Edificio Balboa 32 |
| `#C1-casas32` | `#street-casas32` | Two storeys next to one |
| `#C1-paseo32` | `#street-paseo32` | Southwest sidewalk, planters and doorways |

## The Cinta Costera parking area and crossing · checkpoint 34

See [the park approach](models/skyline/balboa-access.md) to distinguish
the walkway endpoint from the branch that reaches Avenida Balboa.

| Exterior | Street | Subject |
| --- | --- | --- |
| `#C1-parqueobalboa` | `#street-parqueobalboa` | Mapped parking boundary and service aisle |
| `#C1-crucebalboa` | `#street-crucebalboa` | Two signalised crossings and the median |

## La Exposición · checkpoint 35

Open a link in the [local viewer](GUIDE.md). Follow the park from
Calle 34 Este to Calle de la Concordia. The
[block audit](models/skyline/exposicion.md) distinguishes the seven
mapped crossing approaches and the evidence for their markings.

| Godot | Aerial view | Street view | Look for |
| --- | --- | --- | --- |
| 45–46 | `/#C1-espana` | `/#street-espana` | Three portals under the blue awnings |
| 47–48 | `/#C1-gobernacion` | `/#street-gobernacion` | Green awnings and a raised gallery |
| 49–50 | `/#C1-artes` | `/#street-artes` | The clock gable and split stair |
| 51–52 | `/#C1-porras` | `/#street-porras` | The two stone piers across the plaza |
| 53–54 | `/#C1-glorieta` | `/#street-glorieta` | A sienna tiled cone between the palaces |

## Calle 42 · checkpoint 36

Three distinct upper footprints occupy the Calidonia side of this
block. Use the [scene guide](models/skyline/calle42.md) for floor
counts and the [elevation record](TERRAIN.md#checkpoint-36) for the
existing pad effect.

| Above | Street | Subject | Godot |
| --- | --- | --- | ---: |
| `/#C1-marina` | `/#street-marina` | Marina Terraces and its diagonal tower edge | 55–56 |
| `/#C1-nuovo` | `/#street-nuovo` | Nuovo and its recessed podium entrance | 57–58 |
| `/#C1-aquazul` | `/#street-aquazul` | Aquazul and its chamfered street corner | 59–60 |

Calle 42 w265048833 is tagged as asphalt with two lanes and one-way
traffic. The display retains its 10 m width. The estimated lane
divider leaves a gap at the service road and Calle República de
Bolivia. The side streets and the rear parking aisle retain their
centre lines without added stripes. Their displayed widths are
estimates. No pedestrian crossing, entrance path or route is inferred.

## Calles 39 and 40 · checkpoint 37

Use these camera pairs to compare the different upper-floor plans.
The [guide](models/skyline/vista.md) includes the source IDs, limits
of the evidence and the [geometric audit](models/skyline/vista-audit.json).

| Aerial | Street | Look for | Godot |
| --- | --- | --- | ---: |
| `/#C1-vista` | `/#street-vista` | Perforated panels below the tower | 61–62 |
| `/#C1-southbeach` | `/#street-southbeach` | The slats above the entrance | 63–64 |
| `/#C1-balboabay` | `/#street-balboabay` | Red fins facing Calle 40 Este | 65–66 |
| `/#C1-alexa` | `/#street-alexa` | The ochre frame at the corner | 67–68 |

Calle 39 Este is one-way through n317441115. A signal faces the
incoming way w386567272. Two more face the two-way Avenida 5a Sur
approaches. The mapped signal is a single node. The three poles,
positions and dimensions are illustrative. The incoming street owns
the geometry. The model assigns no active signal phase.

At the Calle 40 Este parking aisles, w1449281338 and w1323034169,
the display centres omit the gate nodes. The model projects the
nodes onto the corresponding segments and places the arms beside
them. The open position conveys no right of passage. The [tests](scripts/calidonia_street.test.js)
check the existing roads and clearance around the fixtures.

## Calle 41 and Avenida Cuba · checkpoint 38

| Aerial | Street | Look for | Godot |
| --- | --- | --- | ---: |
| `/#C1-bonanza` | `/#street-bonanza` | The angle of the screen changes at each bay | 69–70 |
| `/#C1-habana` | `/#street-habana` | The lower three floors face Avenida Cuba | 71–72 |
| `/#C1-tarraco` | `/#street-tarraco` | A terracotta frame over the doorway | 73–74 |
| `/#C1-americana` | `/#street-americana` | A row of pale window shades | 75–76 |

Avenida Cuba w28878053 and Avenida Justo Arosemena w386989162 each
carry four mapped lanes in one direction. The [road model](src/west.js)
uses the existing 11 m corridor and leaves breaks in the paint at
shared nodes. These include driveway mouths absent from the simplified
lines. Calle 41 changes from asphalt w28878447 to concrete w28878456
at n317440938. Both ways lack lane counts, so the model leaves them
unstriped. Colours, widths and dash intervals are estimates.

On Calle 39 Este the [signal models](src/calidonia.js) belong to w28878137.
At n317441107 and n317441114 each junction has two incoming approaches.
Each gets one illustrative head. No active signal state is assigned.
The gate at n14287622799 on service way w1323034165 folds back along
the verge in the model. That position avoids a building footprint.
Its dimensions, open state and hardware are estimates. It implies
no right of passage.

The [road tests](scripts/avenidas41.test.js) and [fixture tests](scripts/cuba_street.test.js)
check the generated triangles. The [audit](models/skyline/bonanza-audit.json)
includes 23 shared highway nodes, a separate barrier and the 16
additional ways that meet the nine selected road segments.

## Hatillo · checkpoint 39

| Aerial | Street | What to check | Godot |
| --- | --- | --- | ---: |
| `/#C1-hatillo` | `/#street-hatillo` | Daylight between the wings under the glazed top floor | 77–78 |
| `/#C1-gorgas` | `/#street-gorgas` | Terracotta sunshades and recessed portico | 79–80 |
| `/#C1-latino` | `/#street-latino` | Blue-green panels on the Calle 36 frontage | 81–82 |

The [municipal block](models/skyline/hatillo.md) is bounded by two
one-way avenues. Avenida Cuba w619834153 has three lanes here.
Avenida Justo Arosemena w265035144 has four. They cross the tile edge
at Z = 0. The [road code](src/west.js) retains the existing road axes.
Three dashed dividers on Justo Arosemena break at the five internal
junctions, including both driveway mouths. On Cuba, the gaps at Calles
35 and 36 follow the original node coordinates. The simplified display
line drops the Calle 35 node. Calle 35 w589716807 and Calle 36
w386987699 and w380228814 have no lane counts. They keep a 7 m
display width and no stripes.

The [audit](models/skyline/hatillo-audit.json) checks entire ways,
so it includes control nodes beyond this block. At the two Calle 36
junctions n317441292 and n3903298865, each model has two heads,
one facing each incoming direction. The parking aisle w1309108770
owns a gate at n14290807181. Pole positions, signal hardware, paint
spacing, widths and the open gate position are estimates. They imply
no active traffic phase or public access. See the [pavement](scripts/hatillo_roads.test.js)
and [fixture](scripts/hatillo_street.test.js) tests.

## Cristo Rey · checkpoint 40

| Aerial | Street | Second street view | Godot |
| --- | --- | --- | ---: |
| `/#C1-cristorey` | `/#street-cristorey` | `/#street-cristorey-detail` | 83–85 |
| `/#C1-escuela` | `/#street-escuela` | `/#street-escuela-detail` | 86–88 |
| `/#C1-referencia` | `/#street-referencia` | `/#street-referencia-detail` | 89–91 |
| `/#C1-esquina` | `/#street-esquina` | `/#street-esquina-detail` | 92–94 |

On Calle 36, the asphalt on w386987699 meets the concrete on
w28878157 at Avenida Justo Arosemena. The signal at n3903298865
is retained. On Calle 37, w380227015 and w28878318 share an asphalt
surface and meet at n317441222. Only w380227015 has a one-way tag.
The junction has no signal tag. All four streets keep a 7 m
display width. The [surface tests](scripts/hatillo_roads.test.js)
check widths, elevations and contact at both joins. None of these
four ways has a lane count. Their pavement is unstriped.

The [audit](models/skyline/cristorey-audit.json) covers nine road
ways, 18 connecting ways and 22 shared nodes. Three additional
nodes have gate tags. The [gate models](src/calidonia.js) use a
4 m display width for the underlying service roads.

| Gate node | Way | Location |
| --- | --- | --- |
| n14411107976 | w146798975 | Calle Santo Tomás |
| n14411170453 | w1583850764 | Parking aisle off Calle 36 |
| n14431489564 | w1586577180 | Driveway across Calle 37 from the school |

The verge, barrier type, open position and dimensions are estimates.
No public access or institutional association is implied. The
[street tests](scripts/cristorey_street.test.js) check the estimated
hardware separately from the [parking aisle clearance](models/skyline/referencia.md).

## Torre Mundial · checkpoint 41

| Aerial | Street | Second street view | Godot |
| --- | --- | --- | ---: |
| `/#C1-mundial` | `/#street-mundial` | `/#street-mundial-detail` | 95–97 |
| `/#C1-supreme` | `/#street-supreme` | `/#street-supreme-detail` | 98–100 |
| `/#C1-anayansi` | `/#street-anayansi` | `/#street-anayansi-detail` | 101–103 |

The [road audit](models/skyline/mundial-audit.json) follows seven ways,
24 adjoining ways and 27 shared nodes. The one-way service drive
w1568657988 turns off Avenida Balboa at n14288483488 and rejoins at
n14288483494. Both ends lie on the three-lane w860209444. Its crossing
n3048489750 and the signal at n317441115 on Avenida 5a Sur were
already mapped. The drive has no width or access tag in the checked
records.

The drive axis passes 0.995 m from the building. A centred strip
4 m wide would run through the entrance wall. The [pavement](src/west.js)
keeps the display axis and the ends in place. It clips the inner edge
against an estimated 18 cm setback, then samples ground at each new
point. Its display lift decreases from 38 cm at the joins to 2 cm
near the estimated entry. The [tests](scripts/mundial_street.test.js) check the height across the central approach, contact at both joins
and the strip around the bend. The dimensions describe
the rendering and are unsuitable for deciding where to drive.

## Perejil · checkpoint 42

| Aerial | Street | Second street view | Godot |
| --- | --- | --- | ---: |
| `/#C1-bellavista` | `/#street-bellavista` | `/#street-bellavista-detail` | 104–106 |
| `/#C1-carmana` | `/#street-carmana` | `/#street-carmana-detail` | 107–109 |
| `/#C1-connie` | `/#street-connie` | `/#street-connie-detail` | 110–112 |

The [audit](models/skyline/perejil-audit.json) covers ten streets,
24 shared nodes, two additional gates and 21 connecting ways.
Avenida Central runs one way through w618626190, w618626191 and
w1427235705. All three ways have three lanes and asphalt paving.
The [lane markings](src/west.js) stop short of junctions. The existing
10 m display width and the clearances are estimates. The side streets
w148286758 and w37958761 rise to meet the avenue. We left them
unstriped since neither has a lane count. The signal at n317441290
is included for context in the audit only.

Calle José Moisés Abadi has two gates. The model shows n11419828404
closed because the source records `access=no`. There is no access
value for n5709288235 or for the third gate, n1613904557 at the join
of Calle 3a Perejil and a service road. The [fixture code](src/calidonia.js)
draws that gate just once, on the service road. The two parked positions, hinges, dimensions and hardware are estimates.
The scene gives no permission to enter.

[Road tests](scripts/perejil_roads.test.js) check continuous surfaces
and lane markings. [Gate tests](scripts/perejil_gates.test.js) check
the number of gates, clearance, ground contact and the closed span.

## Hospital Nacional · checkpoint 43

| Aerial | Street | Second street view | Godot |
| --- | --- | --- | ---: |
| `/#C1-clinicabv` | `/#street-clinicabv` | `/#street-clinicabv-detail` | 113–115 |
| `/#C1-integral` | `/#street-integral` | `/#street-integral-detail` | 116–118 |
| `/#C1-nacional` | `/#street-nacional` | `/#street-nacional-detail` | 119–121 |

The [audit](models/skyline/hospital-audit.json) checks eleven complete
road axes, 56 junction nodes and 49 connecting ways. Eight nodes
carry signals. Two crossings on Avenida Cuba have no marking type.
The connecting ways provide selected tags and junction membership.

Avenida Perú w619834152 has three one-way lanes. The [viewer](src/west.js)
restores two intermediate vertices from the source so that lane
markings stop near the service roads. At n317444625 the secondary link
w387000970 and the continuation w383633280 keep their display widths.
The continuation has no surface tag. Its matching finish and a 12 mm
rendering offset at the join prevent an overlap from flickering at eye
level. The source street axes and terrain are unchanged.

Calle 38 w28878129 joins Perú
and Cuba at pavement height. It has no lane count and remains
unstriped. The driveway w1581295577 across Avenida Cuba joins the
road at both ends. Its overlap sits 2 mm below the rendering of the
avenue. The driveway and parking aisles w1315432490 and w1315432485
lie across the streets from the buildings. Their proximity gives
no evidence of a hospital entrance.

### Bus stops

Both stops have their own nodes. Neither shares a node with a highway.
We checked the nearest of the eleven axes. This does not establish
an operator, interchange or connection to a building.

| Stop | Nearest selected way | Distance to centreline | Rendering |
| --- | --- | ---: | --- |
| Metro Santo Tomas n3578426437 v5 | Avenida Justo Arosemena w386989162 | 7.3749 m | Marker at mapped position |
| Bella Vista I n3578426438 v1 | Avenida Perú w619834152 | 4.9505 m | Post moved about 49 cm toward the verge |

Only Metro Santo Tomas has the additional platform and bus tags.
The illustrative [markers](src/calidonia.js) have a neutral bus symbol.
The position adjustment clears the estimated 10 m carriageway. The
audit retains the original coordinates. See the [street checks](scripts/hospital_roads.test.js)
and [stop checks](scripts/hospital_stops.test.js) for the visual offsets,
footings and clearance.

## Calles 33 and 34 · checkpoint 44

| Aerial | Street | Entrance | Godot |
| --- | --- | --- | ---: |
| `/#C1-maternidad` | `/#street-maternidad` | `/#street-maternidad-detail` | 122–124 |
| `/#C1-nino` | `/#street-nino` | `/#street-nino-detail` | 125–127 |
| `/#C1-escuelapanama` | `/#street-escuelapanama` | `/#street-escuelapanama-detail` | 128–130 |
| `/#C1-innfiniti` | `/#street-innfiniti` | `/#street-innfiniti-detail` | 131–133 |

The [street audit](models/skyline/calle34-audit.json) records 15 complete
ways, 57 junctions and tags from 31 additional ways at those junctions.
The 62 node entries include three gate positions and both ends of the
covered walk. Connecting ways provide context, with no inferred direction.

### Below the bridge

Follow Calle 34 Este between the two hospitals. The [bridge](src/hospital_link.js)
tapers from 5.12 to 4.57 m. Its footprint intersects 4.87 m of the
street axis. Two enclosed levels span the street. A model floor pitch
of 3.2 m gives the lower slab a nominal 6.4 m lift. The road has its own
grade, so the rendered distance to the slab differs. The [tests](scripts/calle34.test.js)
cast 119 rays upward across the carriageway. These dimensions are
estimates and must never be used to route vehicles.

Both Calle 34 Este and Calle 33 have one-way and asphalt tags. Neither
has a lane count. [The renderer](src/west.js) uses 7 m of unstriped
pavement with two 1 m verges. At seven service entrances the asphalt
sits 24 mm above the nominal join. This small display offset prevents
pale slivers of the side streets appearing across the asphalt.
It leaves the terrain and source coordinates intact.

### The covered walk

The nine-node footway w696991672 starts at n6545724551, on the outline
of Hospital Maternidad. The entrance tag is at the opposite end,
n14431580631. The path meets two sections of Calle 35 Este at
n11403494729 and n11403494730. Only the third meeting, with the
service road w1586631586 at n14431702397, has a crossing tag. There
is no marking type. The estimated roof, gutters and support posts
leave all three road crossings clear. See the [canopy checks](scripts/calle34_footway.test.js)
and [pavement checks](scripts/calle34_roads.test.js).

The gate on Calle 34 Este (n14430784764) and the swing gate on
w146798999 (n12242506163) have permissive access tags. The parking
gate n14431702380 has no access tag. Two points on Calle 34 Este,
n3835739959 and n3835739960, have private access tags. No route-wide
access conclusion follows. The gate hardware and parked positions
are illustrative.

## Avenida Ecuador oeste · checkpoint 45

| Aerial | Street | Detail | Godot |
| --- | --- | --- | ---: |
| `/#C1-dunas` | `/#street-dunas` | `/#street-dunas-detail` | 134–136 |
| `/#C1-cancun` | `/#street-cancun` | `/#street-cancun-detail` | 137–139 |
| `/#C1-mexico` | `/#street-mexico` | `/#street-mexico-detail` | 140–142 |
| `/#C1-ecuadoroeste` | `/#street-ecuadoroeste` | `/#street-ecuadoroeste-detail` | 143–145 |

The [block audit](models/skyline/ecuadoroeste-audit.json) has ten
street ways, 50 junctions, one additional gate node and 29 adjoining
ways. Their records include only selected tags. Two private access
nodes on Calle 34 and a permissive gate retain their separate tags.

The [road layer](src/west.js) restores three omitted vertices on each
side of Avenida México. Way w384052614 has two one-way asphalt lanes.
Way w380231546 is also one-way. Its lane count and paving are unknown,
so the model leaves its surface unstriped. Widths of 7 m for pavement
and 9 m including verges are estimates. The [street tests](scripts/ecuador_roads.test.js)
check dash setbacks and grades on adjoining roads.

### Tree positions

Eight of [fifteen trees](src/mexico_trees.js) stand in the gap between
the México carriageways. Two estimated planting beds sit there. The
[intersection tests](scripts/ecuador_trees.test.js) check that all eight
trunks meet soil and that the beds clear the pavement. Three trunk
positions in the display differ from the source. Preserve the original
points when updating the artwork.

| Node | Original X, Z | Display X, Z | Offset | Reason |
| --- | --- | --- | ---: | --- |
| n6545724538 | −1544.9814, 254.0947 | −1546.0128, 255.9354 | 2.11 m | Calle 33 verge |
| n6545724549 | −1498.0914, 113.8416 | −1498.2492, 113.7550 | 0.18 m | México lane edge |
| n6545724550 | −1493.4178, 105.5244 | −1493.6282, 105.4089 | 0.24 m | México lane edge |

The first node is 2.67 m from the Calle 33 axis. A 7 m road places
that point about 0.83 m inside the displayed asphalt. More accurate
width measurements could change the offset. The four palms and six
hedge groups [on Avenida Ecuador](models/skyline/ecuadoroeste.md)
are separate landscape estimates.

## Don Bosco · checkpoint 46

| Aerial | Street | Detail | Godot |
| --- | --- | --- | ---: |
| `/#C1-basilica` | `/#street-basilica` | `/#street-basilica-detail` | 146–148 |
| `/#C1-central34` | `/#street-central34` | `/#street-central34-detail` | 149–151 |
| `/#C1-granja` | `/#street-granja` | `/#street-granja-detail` | 152–154 |
| `/#C1-saloon` | `/#street-saloon` | `/#street-saloon-detail` | 155–157 |

The [audit](models/skyline/basilica-audit.json) checks 11 road ways,
19 junctions and 13 additional connecting ways. [Avenida Central](https://www.openstreetmap.org/way/619834155/history/8)
has three one-way asphalt lanes. Four vertices omitted from the
simplified road reappear in the [street layer](src/basilica_streets.js).
The 10 m width and divider positions are estimates. The three street
mouths meet the avenue at its display grade. The blend extends 12 m.

The two signal heads represent one control at Calle 34 Este and Calle V,
node n317441503. Their positions, number and orientation are illustrative.
Calle V has no one-way tag in the selected data. The audit also records
a signal at Calle 36. No phase or traffic rule is inferred. The Iglesia
Don Bosco stop n3049758951 is 9.14 m from the mapped avenue axis.
The pole uses that point. The sign dimensions and direction are estimates.

The [forecourt](src/basilica_forecourt.js) follows the mapped fence,
gate and main entrance. Its four shallow treads, railing, three palms
and opening width are illustrative. The 3.76 m between gate and door
is straight-line spacing. The map has no connecting footway at that
entrance. None of these details establishes a right of access or an
accessible route.

## Avenida Balboa and Calles 42–43 · checkpoint 47

Follow Torre BAC from the park side of Avenida Balboa to the service
bay, then compare the setbacks on Calle 43. The names in the first
column link to the individual camera angles and source records.
Each height includes the embedded base and the estimated roof plant.

| Building | Levels by section | Estimated m | Aerial | Street | Detail | Godot |
| --- | --- | ---: | --- | --- | --- | --- |
| [Torre BAC](models/skyline/bac.md) | 30, 8, 3, 2, 1 | 114.89 | `/#C1-bac` | `/#street-bac` | `/#street-bac-detail` | 158–160 |
| [P.H. Roca Mar](models/skyline/rocamar.md) | 25, 4 | 82.76 | `/#C1-rocamar` | `/#street-rocamar` | `/#street-rocamar-detail` | 161–163 |
| [PH Colores de Bella Vista](models/skyline/colores.md) | 40, 5 | 137.59 | `/#C1-colores` | `/#street-colores` | `/#street-colores-detail` | 164–166 |
| [PH 43 Green View](models/skyline/green43.md) | 34, 8 | 113.53 | `/#C1-green43` | `/#street-green43` | `/#street-green43-detail` | 167–169 |
| [PH Belle View](models/skyline/belle43.md) | 30, 7 | 102.77 | `/#C1-belle43` | `/#street-belle43` | `/#street-belle43-detail` | 170–172 |
| [P.H. Bella Vista](models/skyline/vista42.md) | 9 | 32.76 | `/#C1-vista42` | `/#street-vista42` | `/#street-vista42-detail` | 173–175 |

## Eastern Avenida Balboa · checkpoint 48

The west end of this tour begins near Parque Urracá. Compare the two
48-level towers and continue toward BICSA and the two Los Delfines
buildings. Heights include the embedded foundation. The last column
lists the corresponding Godot camera numbers.

| Building | Mapped levels | Height m and basis | Aerial | Street | Detail | Godot |
| --- | --- | --- | --- | --- | --- | --- |
| [Le Méridien Panama](models/skyline/meridien.md) | 48 | 159.00 (OSM height tag) | `/#C1-meridien` | `/#street-meridien` | `/#street-meridien-detail` | 176–178 |
| [Edificio Vista Marina](models/skyline/vistamarina.md) | 48 | 159.00 (OSM height tag) | `/#C1-vistamarina` | `/#street-vistamarina` | `/#street-vistamarina-detail` | 179–181 |
| [BICSA](models/skyline/bicsa68.md) | 68 | 246.07 (Model estimate) | `/#C1-bicsa68` | `/#street-bicsa68` | `/#street-bicsa68-detail` | 182–184 |
| [Princesa y Condesa del Mar](models/skyline/princesa.md) | 33 | 109.30 (Model estimate) | `/#C1-princesa` | `/#street-princesa` | `/#street-princesa-detail` | 185–187 |
| [PH Villa del Mar](models/skyline/villamar.md) | 29 | 99.48 (Model estimate) | `/#C1-villamar` | `/#street-villamar` | `/#street-villamar-detail` | 188–190 |
| [Contraloría General de la República](models/skyline/contraloria.md) | 18 | 61.25 (OSM height tag) | `/#C1-contraloria` | `/#street-contraloria` | `/#street-contraloria-detail` | 191–193 |
| [Torre Davivienda](models/skyline/davivienda.md) | 24 | 86.01 (Model estimate) | `/#C1-davivienda` | `/#street-davivienda` | `/#street-davivienda-detail` | 194–196 |
| [PH Los Delfines · Mar](models/skyline/delfinesmar.md) | 58 | 188.12 (Model estimate) | `/#C1-delfinesmar` | `/#street-delfinesmar` | `/#street-delfinesmar-detail` | 197–199 |
| [Edificio Gusromares](models/skyline/gusromares.md) | 10 | 31.68 (OSM height tag) | `/#C1-gusromares` | `/#street-gusromares` | `/#street-gusromares-detail` | 200–202 |
| [PH Waters on the Bay](models/skyline/waters.md) | 69 | 232.00 (OSM height tag) | `/#C1-waters` | `/#street-waters` | `/#street-waters-detail` | 203–205 |
| [PH Los Delfines · Norte](models/skyline/delfinesnorte.md) | 58 | 188.70 (Model estimate) | `/#C1-delfinesnorte` | `/#street-delfinesnorte` | `/#street-delfinesnorte-detail` | 206–208 |
| [P.H. Parque Urracá](models/skyline/parqueurraca.md) | 8, 2 | 30.32 (Model estimate) | `/#C1-parqueurraca` | `/#street-parqueurraca` | `/#street-parqueurraca-detail` | 209–211 |

## Façade relief · checkpoint 50

Compare each updated building to its own previous export at commit
`482c3970` using the same 59° camera. The [review guide](.agents/skills/map-open-pty/references/facade-review.md)
explains how to inspect an oblique detail in neutral light with the original
materials and again with a single matte material. Check the street and
overhead cameras listed above as well.

The table gives the **largest sampled underside width** in metres in each
model. The tool samples rectangular faces on the shaft. Check the visible
gap between the outside edge and glazing before drawing conclusions.
These readings describe the meshes. Architectural dimensions, hidden
elevations and the alignment of the adjoining Vista Marina façade remain
estimates. The mapped envelopes are unchanged. See each building record for later photographic checks.

| Building | Previous near | Revised near | Revised middle | Detail to check |
| --- | ---: | ---: | ---: | --- |
| [Torre BAC](models/skyline/bac.md) | 0.25 | 0.95 | 0.95 | The two glazed sections have projecting vertical frames and crosspieces at four-storey intervals |
| [P.H. Roca Mar](models/skyline/rocamar.md) | 0.44 | 1.28 | 1.29 | Stacked loggias switch sides in groups of three floors |
| [PH Colores de Bella Vista](models/skyline/colores.md) | 0.44 | 1.32 | 1.33 | Alternating groups of four loggias expose vertical returns |
| [PH 43 Green View](models/skyline/green43.md) | 0.44 | 1.21 | 1.22 | Stacked decks use a deeper slab every third storey |
| [PH Belle View](models/skyline/belle43.md) | 0.44 | 1.22 | 1.22 | Narrower decks sit between upright screens with visible returns |
| [P.H. Bella Vista](models/skyline/vista42.md) | 0.44 | 1.17 | 1.18 | The gallery has a separate edge, railing, return and inner window plane |
| [Le Méridien Panama](models/skyline/meridien.md) | 0.44 | 1.48 | 1.48 | The 4.06 m hotel entrance recess opens onto the east cross street under a dark canopy |
| [Edificio Vista Marina](models/skyline/vistamarina.md) | 0.44 | 1.48 | 1.48 | The west arcade has circular openings, low walls and iron pickets under the second red pyramid |
| [BICSA](models/skyline/bicsa68.md) | 0.25 | 1.38 | 1.39 | The shaft uses a projecting spine and framed courses every six levels |
| [Princesa y Condesa del Mar](models/skyline/princesa.md) | 1.48 | 1.51 | 1.52 | Continuous courses return around the two wings above a curved common frontage |
| [PH Villa del Mar](models/skyline/villamar.md) | 1.32 | 1.33 | 1.34 | The framed central bay projects ahead of the darker side galleries |
| [Contraloría General de la República](models/skyline/contraloria.md) | 0.44 | 0.93 | 0.93 | Projecting vertical fins cross ledges on alternate storeys |
| [Torre Davivienda](models/skyline/davivienda.md) | 1.20 | 1.23 | 1.23 | A sloping screen with individual lips gives way to a diagonal break in the glass |
| [PH Los Delfines · Mar](models/skyline/delfinesmar.md) | 0.44 | 1.41 | 1.41 | The seaward tower has tiered balcony bands with returns at the opposite end from the northern model |
| [Edificio Gusromares](models/skyline/gusromares.md) | 0.44 | 0.88 | 0.89 | The short facets around the curved perimeter carry gallery edges, supports and guards |
| [PH Waters on the Bay](models/skyline/waters.md) | 0.44 | 1.60 | 1.60 | Two recessed balcony stacks share a pale upright above the blue and silver screen |
| [PH Los Delfines · Norte](models/skyline/delfinesnorte.md) | 0.44 | 1.38 | 1.39 | The northern model reverses the balcony returns relative to the seaward model |
| [P.H. Parque Urracá](models/skyline/parqueurraca.md) | 0.44 | 1.13 | 1.14 | Gallery slabs project from the longer wall with separate guards and side returns |

## BICSA at the Hilton edge

The corner of the bank has its own vertical frame. The gold bay sits between two recessed panes of cool glass. The parking bands turn away from the bay before the hotel frontage. A diagonal support and pale piers mark the street corner. The outline and 68 levels come from OSM. The 246.07 m height, entrance, framing depths, partial roofs and finishes are estimates.

[Credits, photographs and model history](https://rolilink.github.io/open-pty/contributors/#scene/bicsa68) · [Street view](https://rolilink.github.io/open-pty/map/#street-bicsa68) · [Upper wings](https://rolilink.github.io/open-pty/map/#C1-bicsa68)

Astra’s first comparison found the entrance too generic and the hotel transition difficult to see. I recessed the side glazing, gave the gold wall a shaded return and added the splayed corner supports, their connecting beam and recessed palm beds. The second comparison prompted a solid support tied into the pier, a deeper side wall and additional bronze courses near the crown. The wider camera includes the adjoining hotel. The doorway is partly hidden in the references, so its treatment is illustrative.

## Hilton Panama · Partial frontage

[Above the block](https://rolilink.github.io/open-pty/map/#C1-hilton) · [Street level](https://rolilink.github.io/open-pty/map/#street-centro-hilton) · [Entrance](https://rolilink.github.io/open-pty/map/#street-centro-hilton-detail) · [Photographs and credits](https://rolilink.github.io/open-pty/contributors/#district/w1221217345)

From east to west the frontage runs from BICSA past the Hilton entrance to Waters, YOO and the shared Princesa and Condesa base. The [survey](https://rolilink.github.io/open-pty/contributors/survey.html#w1221217345) has no floor count for the hotel footprint. The podium height of about 40 m, planting and canopy dimensions are illustrative. This is a partial entrance and podium study. It does not add an independent high-rise to the count.

Rebuild with Blender’s Python environment using `python models/frontages/hilton.py`. The script reopens the editable Blender model, exports the local-coordinate GLB and writes the grouped centimetre geometry to `public/frontages/hilton.json`. Only the surrounding tile requests it. Godot receives the same geometry through the context export and the same three visits via the End key.
