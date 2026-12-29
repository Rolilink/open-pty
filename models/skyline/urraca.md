# Parque Urracá · Bella Vista

The model covers the park and the pedestrian crossing to Cinta Costera.
The [feature plan](urraca.plan.json) records 31 ways and seven nodes in
project metres. Each key identifies one exact OpenStreetMap version.
Closed rings omit the duplicate final point. The plan is available under
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
Credit produced works and offer publicly used derivative databases or
qualifying changes under ODbL.

## Evidence and interpretation

[Parque Urraca - Ciudad de Panamá 2025.jpg](https://commons.wikimedia.org/w/index.php?title=File:Parque_Urraca_-_Ciudad_de_Panam%C3%A1_2025.jpg&oldid=1203679001)
by National507, own work on Wikimedia Commons, 17 November 2025,
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The photograph shows spreading tree crowns, lawn, pale benches and a
terracotta path. No artwork, photographs or textures were copied. The
[register](urraca.sources.json) identifies the checked file and extract.

- The baseball ground, basketball court, two play areas, dog run and
  pavilion use mapped outlines. Infield lines, markings, goals, equipment,
  fence details, entrances, roof, finishes and heights are illustrative.
- The six mapped tree nodes and the MiBus stop retain their positions.
  The other 32 trees illustrate shade on open grass. Crown form, seating
  and shelter dimensions are estimates.
- OSM maps both approaches and the footbridge axis. The seaward curve
  is a footway. Its rise to the deck is inferred from the connected
  nodes. The low approach to the west conflicts with the ground walk
  in plan. The rendering takes w586397334 around the outside of that
  curve, meeting the stub w1229740827 before the first rail. A section of
  w989194045 supplies the connection to the last bend. The project
  retains the original geometry of all these paths in the base data.
- Both dog run gates share an edge. The paths extend into their open
  spans. A short bend in w575690047 keeps mapped tree n5597297859
  outside the path. The feature plan retains its original alignment.
- The viewer omits the generic pavilion and 21 path or crossing ribbons.
  The three mapped ways of the crossing share continuous sections.
  The span is about 50.6 m long. A 13.05 m EGM2008 deck surface, 2.92 m
  deck width, columns, railings, slopes and clearances are model estimates.
  This scene cannot establish real-world access or vehicle clearance.

## Placement and export

The local origin is at project X −887, Z −591 and 4.20 m EGM2008, at
the base of a seaward footing. Blender uses east, north, up. Translate
the Y-up GLB to `[-887, 4.2, -591]` without rotation. Height in the
registry is the full asset extent from this datum to the tallest crown.
Walks follow the shared 50 m surface grid, including its triangle
diagonal and the viewer's small pavement offsets. The court is level.
The neighbouring Miramar foundation blend stops before the park.

Estimated grade uses the project's modified Copernicus DEM GLO-30
surface data. It includes surface returns and local processing.
Retain [the notices](../../public/relief/grid.json) and
[processing history](../../SOURCES.md#cleared-geographic-inputs).

```sh
.venv-blender/bin/python -B models/skyline/urraca.py
.venv-blender/bin/python -B scripts/check_blender.py urraca miramar
.venv-blender/bin/python -B scripts/native_lod.py
node scripts/check_sources.mjs
node --test scripts/bella-vista.test.js scripts/east.test.js
```

The editable Blender file has seven collections. The engine export
batches geometry into one mesh with four material groups and vertex
colours. The coarse version retains the bridge, sports areas, pavilion,
paths, all six mapped trees and a subset of the inferred trees.
