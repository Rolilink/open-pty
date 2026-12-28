# San Miguelito · S1

`station.js` exports `build(THREE)`. One record places both elevated halls on a shared level pad at [n13186119270](https://www.openstreetmap.org/node/13186119270), 9.0300941° N, 79.5065495° W. The group uses metres, with +X east, +Y up and +Z south. The offsets use the same scales as `scripts/city.py`, 109967 m per longitude degree and 110601 m per latitude degree. The L2 centre is about 137.3 m east and 47 m north of the origin.

## Integration

| Element | L1 | L2 |
| --- | --- | --- |
| Station | [w581769337](https://www.openstreetmap.org/way/581769337) | [r19661996](https://www.openstreetmap.org/relation/19661996) |
| Platforms | Two side platforms, about 97–98 m long | One island, about 93 m long |
| Rail top above pad | 19 m | 12 m |
| Model platform surface | 20.1 m | 13.1 m |
| Model concourse | 11.5 m | 6.6 m |
| Model roof ridge before trim | 31.2 m | 23.5 m |

The rail elevations are project estimates. [L1](https://www.openstreetmap.org/way/1434622073) crosses above the L2 yard tracks [w684868250](https://www.openstreetmap.org/way/684868250) and [w1053790584](https://www.openstreetmap.org/way/1053790584). The OSM layers establish their order at the crossing. The model leaves space for the separately rendered 3.35 m wide × 1.6 m deep guideways. Station crossheads touch their underside. Keep the rail renderer's ordinary piers outside the agreed 55 m radius of each hall. The model contains no track or guideway mesh.

Use the record's ten `replaces` IDs for the two station shells, four access roofs and four associated buildings. `replacesFootways` contains only the covered crossing w684887070 and stairways w684887071/72. External footbridges and streets stay in the network.

## Evidence and limits

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the cached [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html). The [L1](https://www.openstreetmap.org/relation/7712342) and [L2](https://www.openstreetmap.org/relation/9536804) stop areas identify the four platform lines w684887073–76. The transfer follows [w701608039](https://www.openstreetmap.org/way/701608039), [w701417245](https://www.openstreetmap.org/way/701417245) and [w701417244](https://www.openstreetmap.org/way/701417244). The record lists the individual way and relation links.

Visual references by José Chuito on Wikimedia Commons, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- [L1 exterior](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_L1_-_2025.jpg) and [platforms](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_L1_-_2024_%28Andenes%29.jpg) show the vaulted stair covers, slotted end panels, open sides and glazed ridge. [Second platform angle](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_L1_-_2024_%28Andenes%29_%282%29.jpg).
- [L2 exterior](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_L2_-_2026.jpg) and [island](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_L2_-_2026_%28And%C3%A9n%29.jpg) show the deeper wraparound roof, transverse skylights, steel web, yellow edges and stair balustrades.
- [Transfer corridor](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_-_%28Pasillo_de_Correspondencia_L1_L2%29.jpg) shows the glazed curve and mullions.

An earlier [L1 view by Valenciano](https://commons.wikimedia.org/wiki/File:San_Miguelito_metro_station,_Panama.jpg) ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) provided railing context. The lead's vicinity observation from [stephanieev, 2020-03-12](https://www.mapillary.com/app/?pKey=1468881286794473) concerned elevated guideways and piers only. No station geometry was inferred from that observation. No photos are embedded or distributed.

The canopies simplify the OSM boundaries. Roof profiles, structure spacing, cladding, colours, vertical dimensions, stairwell position and passage grade are modelling estimates. The two southern stairways reach mapped street entrances. The northern roof ways have no corresponding mapped stair flights and are shown as covered elevated bays. Interior circulation is schematic.

## Validation

Run `node --test models/skyline/station.test.js`. The tests check replacements, bounds, mesh validity, platform and access coverage, and triangle intersections along the eight mapped rail ways. The clearance check extends from the underside of each slab to 5.3 m above the rail, allowing 1 mm at the bearings. This is a scene integration check only.

The model uses one indexed draw and 15,332 triangles. Local in-memory Three.js previews with test slabs covered the pair of halls, L1 street entrances, transfer glazing and L2 island. The final terrain, rail grading and street network belong to the host scene.
