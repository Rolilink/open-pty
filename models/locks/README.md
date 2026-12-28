# Miraflores

`build(THREE)` in `index.js` returns two independent landmark groups. The
renderer places each at its returned longitude, latitude and sampled ground
elevation. Rotation is baked into a single indexed, vertex-colored mesh per
group. Dimensions are meters, with X east, Y up and Z south. The origin is
the horizontal bounding-box center at local ground. Both heights include the
modeled plinth or raised lock deck and carry `heightBasis: 'Model estimate'`.

| Landmark | Returned latitude, longitude | Replaces | Estimated top | Triangles |
|---|---|---|---:|---:|
| Centro de Visitantes de Miraflores | 8.99728223, −79.59094951 | [w388289618](https://www.openstreetmap.org/way/388289618) | 33.40 | 6,220 |
| Esclusas de Miraflores y casa de control | 8.99644506, −79.59146926 | [w516775942](https://www.openstreetmap.org/way/516775942) | 29.98 | 9,338 |

Only those two generic buildings are suppressed. The visitor record includes
the long entry stairs, so its center is close to the entrance canopy. The
lock record includes both lanes, the center wall, its control house and the
apron below the observation decks. It ends just outside the outer gate pairs.
The adjacent cinema, workshops, long approach walls, swing bridge and dam
are outside this reconstruction. There are no interiors or moving mechanisms.

## Plan and placement

Plan coordinates and identifiers © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The local
[Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
had replication timestamp `2026-12-26T21:21:21Z`. A bounding-box pass retained
only local nodes and their incident ways. No imagery was traced.

Both frames start at 8.9968000, −79.5916500. Conversion uses the city's
109,967 m per longitude degree and 110,601 m per latitude degree. Returned
precision keeps the meshes aligned after recentering and is not survey precision.

- The [visitor POI](https://www.openstreetmap.org/node/1538872772) is within
  the stepped public building. Its approximately 40.8 m wide canal edge and
  the offset landward wings follow the way vertices. The main facade faces
  northeast at a bearing of about 44.7°. The [stairs](https://www.openstreetmap.org/way/263823743)
  and [moving stair](https://www.openstreetmap.org/way/263823744) each run
  about 43.5 m in plan. The number of steps, two covers, portal widths,
  facade recesses and planting are estimates.
- The chamber grid turns 44.2° about Y. Positive local Z runs toward the
  Pacific at bearing 135.8°. The lane edges follow ways
  [388579628](https://www.openstreetmap.org/way/388579628),
  [835872436](https://www.openstreetmap.org/way/835872436),
  [834061611](https://www.openstreetmap.org/way/834061611) and
  [69545367](https://www.openstreetmap.org/way/69545367). Parallelizing the
  outlines gives a center strip about 16.76 m wide. The control house uses
  the mapped 11.1 × 38 m envelope, with a narrower lower story and broad eaves.
- The [Panama Canal Authority's lock design account](https://pancanal.com/en/design-of-the-locks/)
  specifies two paired steps here, 110 × 1,000 ft chambers and gate leaves
  64 ft wide and 7 ft thick. The reconstruction uses 33.528 m clear width,
  19.5072 m leaves and 2.1336 m normal thickness. The chamber lengths follow
  the mapped gate pairs, with the upper pair adjusted within a meter to
  allow for gate thickness. Upper hinge pitch is 307.35 m, giving about
  304.99 m between corresponding steel faces along the lane. Lower pitch
  is 327.5 m. The nominal operating length is 304.8 m. The 0.84 m hinge
  inset is inferred.
- Rack and return tracks use the 1,524 mm gauge in OSM ways
  [1201833026](https://www.openstreetmap.org/way/1201833026),
  [1113404210](https://www.openstreetmap.org/way/1113404210),
  [1113404207](https://www.openstreetmap.org/way/1113404207) and
  [1201833025](https://www.openstreetmap.org/way/1201833025).
  Track offsets are simplified to fit the decks. Locomotive positions, lights,
  shelters, bollards and surface marks are illustrative.

Gate pairs are ordered from lake to Pacific. Stations are modeled hinge lines
along local Z. The last column gives plan distances from the modeled meeting
posts to the corresponding middle nodes of the mapped ways, rounded to 0.1 m.

| Station (m) | West OSM way | East OSM way | West / east difference (m) |
|---:|---|---|---:|
| −337 | [69545345](https://www.openstreetmap.org/way/69545345) | [69545329](https://www.openstreetmap.org/way/69545329) | 0.9 / 2.3 |
| −308.7 | [854668044](https://www.openstreetmap.org/way/854668044) | [854668042](https://www.openstreetmap.org/way/854668042) | 1.5 / 2.4 |
| −1.35 | [69546001](https://www.openstreetmap.org/way/69546001) | [69546000](https://www.openstreetmap.org/way/69546000) | 0.3 / 1.1 |
| 24.5 | [206283729](https://www.openstreetmap.org/way/206283729) | [69963271](https://www.openstreetmap.org/way/69963271) | 0.7 / 0.5 |
| 352 | [206283727](https://www.openstreetmap.org/way/206283727) | [206283728](https://www.openstreetmap.org/way/206283728) | 1.1 / 1.2 |
| 428.5 | [69545326](https://www.openstreetmap.org/way/69545326) | [69545427](https://www.openstreetmap.org/way/69545427) | 2.9 / 3.2 |

## Elevation assumptions

The city relief grid samples about 7.95 m at the visitor anchor and 5.77 m
at the lock anchor. The visitor plaza at local Y 11.40 and the upper apron
at 13.63 consequently meet within 0.06 m in the current scene. The lower
deck is at 5.20. If the terrain changes, recheck this joint and pool clearance.
The four viewing decks are spaced 4.65 m apart. The control house rises
16.35 m above its deck. Neither building has a surveyed height in these ways.

The closed gates and ten level water polygons illustrate different stages
of a lockage. Water elevations, the grade between decks, retaining slopes,
submerged extent and freeboard are visual estimates fitted to the city grid.
They do not describe a tide, real-time operation or navigation clearances.

Terrain checks use the project's [Copernicus DEM](https://registry.opendata.aws/copernicus-dem/)
relief. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and
© Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by
the European Union and ESA, all rights reserved.

## Visual references

Original procedural geometry and lettering. Open photographs informed
proportions, colors and visible features. No images or textures are bundled.

- ArnoldReinhold, [landward entrance](https://commons.wikimedia.org/wiki/File:Miraflores_visitor_center.agr.jpg)
  and Mario Roberto Durán Ortiz, [side window and viewing decks](https://commons.wikimedia.org/wiki/File:Miraflores_Lock_observation_decks_2006_34.JPG),
  both [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Youngiovani, [entry portal](https://commons.wikimedia.org/wiki/File:Centro_de_Visitantes_de_Miraflores.JPG)
  and Linette Gonzalez, [control house and water levels](https://commons.wikimedia.org/wiki/File:Desniveles_en_Esclusas_de_Miraflores.JPG),
  both [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- David Brossard, [observation gallery](https://commons.wikimedia.org/wiki/File:Viewing_Platform_Miraflores_Locks.jpg),
  [canal approach](https://commons.wikimedia.org/wiki/File:Entering_the_Lock.jpg),
  [control house and gates](https://commons.wikimedia.org/wiki/File:Locked_In_-_Miraflores_Locks.jpg),
  [gate plating](https://commons.wikimedia.org/wiki/File:Closing_of_the_Gate_-_Miraflores_Locks.jpg),
  [towing locomotive](https://commons.wikimedia.org/wiki/File:Crane,_Mule,_and_Ship.jpg)
  and [upper chamber](https://commons.wikimedia.org/wiki/File:View_of_the_Miraflores_Locks_of_the_Panama_Canal_from_the_Observation_Deck_of_the_Visitor%27s_Center.jpg),
  [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).

## Checks

Run `node --test models/locks/locks.test.js`. Tests cover the public records,
bounds, normals, triangle areas, mapped corners, gate lengths and placement,
water width, gallery openings and ray picking. With local city tiles and
relief present they also check building replacement, neighboring footprints,
the apron joint and terrain clearance. During construction a local projection
of the triangles against tiles `-4_-2` and `-5_-2` found no overlap with
unreplaced buildings. Oblique views and the entrance and gallery elevations
were inspected using temporary CPU-rendered previews, without a browser.
