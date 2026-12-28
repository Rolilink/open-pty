# Panamá Pacífico · Howard

`build(THREE)` in `index.js` returns the passenger terminal and four hangar
exteriors. Each record has a named group with one indexed, vertex-colored
mesh, one OSM building ID in `replaces`, source URLs, and
`heightBasis: 'Model estimate'`. The models reuse the mesh writer in
`../casco/geometry.js`. They require no image, font or network requests.

Place each group at its returned longitude and latitude and the renderer's
local ground elevation. The origin is the horizontal center of the mesh
bounds at Y = 0. X points east, Z south and Y up. Units are meters. The
heading is baked in. Asymmetric trim and overhangs shift the origin from
the polygon centroid, especially at the terminal.

## Plan data

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The local
[Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
has replication timestamp 2026-12-26T21:21:21Z. The extraction retained
only nearby nodes and ways. The coordinates below are placement values
rounded to seven decimals. Their precision supports alignment with the
city grid and exceeds the accuracy of the underlying mapping.

| Mapped building | Center lat, lon | Mapped plan W × D (m) | Estimated top (m) | Plan IoU |
|---|---|---:|---:|---:|
| [Terminal](https://www.openstreetmap.org/way/573290163) | 8.9196472, -79.5950110 | 65.0 × 79.8 overall | 7.60 | 96.64% |
| [Hangar norte](https://www.openstreetmap.org/way/30902966) | 8.9165853, -79.5958959 | 102.1 × 79.2 | 24.48 | 96.19% |
| [Hangar oeste](https://www.openstreetmap.org/way/30902968) | 8.9148991, -79.5968691 | 99.4 × 86.8 | 24.10 | 96.39% |
| [Hangar centro-sur](https://www.openstreetmap.org/way/30902970) | 8.9132583, -79.5958305 | 91.9 × 87.8 | 23.02 | 96.34% |
| [Hangar sureste](https://www.openstreetmap.org/way/30902972) | 8.9122698, -79.5948522 | 104.8 × 78.1 | 24.86 | 96.18% |

The [aerodrome boundary](https://www.openstreetmap.org/way/880950819)
identifies the former Howard Air Force Base. Its perimeter follows part
of the terminal outline. The [service road](https://www.openstreetmap.org/way/794429001)
passes beneath the east canopy. Both are context features and stay in
the map. The hangar names describe positions within this group. OSM
tags all four as buildings of type hangar and supplies no individual names.

The terminal was laid out in a facade frame about the mapped area centroid
(8.91961691, -79.59505311), with local +Z turned 90.29° from south toward
east. Wall runs follow the stepped perimeter, including the notch at the
apron side. Small deviations from orthogonality were straightened.
For the hangars, width is the mean of the two long sides and depth the
mean of the short sides. Bilinear interpolation fits the nominal rectangle
to each way's four corners. The scale matches the city manifest at
109,967 m per longitude degree and 110,601 m per latitude degree.

## Elevation references and estimates

None of the five ways supplies a measured height. All top elevations in the
table are relative to the model base. The geometry is an original visual
reconstruction using the following open references.

- José Chuito, [Entrada Aeropuerto Internacional Panamá Pacífico, 2025](https://commons.wikimedia.org/wiki/File:Entrada_Aeropuerto_Internacional_Panam%C3%A1_Pac%C3%ADfico_-_2025.jpg),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The two raised
  canopy fascias, four supports, lighter center span, dark gridded glazing,
  blue signs and rooftop equipment follow this entrance view. The mapped
  canopy width of 14.6 m guided the estimate of 5.72 m to the soffit and
  7.6 m to the upper surface. The signs use hand-built strokes. The roof
  divisions, equipment count, southeast arcade, apron-side doors and
  secondary elevations are inferred.
- U.S. Air Force, [Howardafb-panama.jpg](https://commons.wikimedia.org/wiki/File:Howardafb-panama.jpg),
  public domain in the US. The historical oblique view shows the four
  vaults, their different orientations and low wings. The file's date
  fields disagree, so it serves only as a historical massing reference.
- U.S. Army, Sgt. Jabari Middleton, September 2026,
  [DVIDS 9949426](https://www.dvidshub.net/image/9949426/nasa-pilots-and-panamanian-flight-students-tour-wb-57f-aircraft-after-flight-exercise)
  and [DVIDS 9949446](https://www.dvidshub.net/image/9949446/nasa-pilots-and-panamanian-flight-students-tour-wb-57f-aircraft-after-flight-exercise),
  marked public domain. These show light curved roofing, white end panels
  with red edging, upper glazing in sliding leaves, a tail clearance slot,
  and red lean-to roofs interrupted by small gables. These details are
  generalized across the group. The door positions, slot assignments,
  colors, number of bays and window spacing are illustrative.

The two intermediate nodes on the southeast hangar's long edge divide it
into approximately 8.89, 87.05 and 8.83 m lengths. The model uses 8.85 m
for each side wing throughout the group. The main roof is a circular
segment with estimated rise 14.3% of the remaining span above 12.25 m
eaves, plus a 0.16 m ridge cap. The door head is at 11.35 m. Recesses
suggest the shaded bays behind the doors. The models omit full interiors.

## Validation

Run `node --test models/pacifico/pacifico.test.js` from the repository
root. The tests include the five projected reference rings from city tiles
`-5_2` and `-5_3`, so they run independently of the tile build. They
check placement, metadata, bounds, normals, triangle areas, colors, mesh
budgets and plan coverage. Three.js raycasts check the four-meter-wide
drive, barrel profiles, lower wings, door recesses and slots.

The IoU column reports a separate polygon check. Upward-facing triangles
were projected into the city plane, unioned and compared with each original
PBF way by intersection area divided by union area. They cover over 99.9%
of each mapped plan. Projecting trim, eaves and door hoods account for
most of the extra area. This comparison measures plan agreement only.
The renderer's tile filter removed exactly the five generic buildings.
Front, reverse and elevated views were inspected with a local software
rasterizer. The five meshes total 13,770 triangles.
