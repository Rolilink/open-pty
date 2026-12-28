# Arraiján Centro

`build(THREE)` in [index.js](index.js) returns five independent landmark records.
Use the returned latitude and longitude for the horizontal center of each
mesh's bounds. Set the group at terrain height without rotating it. Coordinates
are meters, with X east, Y up and Z south. Each group uses one indexed mesh
with vertex colors, built using the [Casco geometry helpers](../casco/geometry.js).
No textures, fonts, browser APIs or data downloads are needed at runtime.

## Position and scale

| Landmark | Center lat, lon | Front bearing | Estimated top | Triangles | OSM basis |
|---|---|---:|---:|---:|---|
| San Nicolás de Bari | 8.9517626, -79.6533628 | 190.25° | 12.70 m | 3,604 | [w604103611](https://www.openstreetmap.org/way/604103611) |
| Biblioteca Pública Lucas Bárcenas | 8.9510366, -79.6531511 | 13.62° | 5.90 m | 2,886 | [w1427816620](https://www.openstreetmap.org/way/1427816620) |
| Glorieta del Parque Central | 8.9515301, -79.6533736 | 101.66° stair | 5.13 m | 3,248 | [w604103610](https://www.openstreetmap.org/way/604103610) park |
| Edificio Municipal | 8.9534151, -79.6543496 | 48.66° | 7.55 m | 2,960 | [w604103613](https://www.openstreetmap.org/way/604103613) |
| Estación de Bomberos Julio A. Martínez | 8.9535993, -79.6544503 | 54.16° | 6.52 m | 1,576 | [n5733044006](https://www.openstreetmap.org/node/5733044006) point |

Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the local
[Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html).
The PBF header gives 2026-12-26 21:21:21 UTC. A streaming pass retained nodes
inside longitude −79.656 to −79.651 and latitude 8.949 to 8.955 and inspected
local ways. The test fixtures preserve the building and park rings.

The three building plans use the frontage midpoint as a construction origin,
the city's 109,967 and 110,601 meters per degree, and clockwise bearings from
north. The final bounds offset accounts for projecting details. Only these
three building ways appear in `replaces`. The park and fire station lack
building outlines in the extract. Both have empty replacement lists.
Coordinate precision supports repeatable placement. All five heights are
**model estimates**. The mapped buildings have no height or level tags.

## Architectural evidence and estimates

- **Church and plaza.** [Arraijan, Panama](https://commons.wikimedia.org/wiki/File:Arraijan,_Panama_-_panoramio.jpg)
  by Fernandofrancisco, 16 January 2014, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The reference shows a white stepped frame, dark clerestory, stacked stone
  panels, two crosses, radial grilles, planters and a tiled open pavilion.
  The 21.76 m church front tapers to about 16.70 m across the rear, roughly
  29.5 m away. The model assumes 8.01 m eaves, a 9.62 m roof ridge and an
  11.22 m central screen below the upper cross. The roof material, side
  openings, rear and obscured doorway are inferred. The gazebo's octagonal
  form, 6.58 m platform diameter, six steps, garden layout and central position
  are estimates. Its apex is near 8.9515149, −79.6533820. The returned center
  includes the paving and low railings inset from the park boundary.
- **Library.** The [Sicultura entry](https://files.sicultura.gob.pa/espacios-culturales/bibliotecas-archivos-historicos/biblioteca-publica-lucas-barcena)
  by Fundación pro Biblioteca Nacional, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
  shows the gridded windows, outward-opening grille, pale walls, brown strip
  tiles and two-line entrance sign. The sign reads “LUCAS BARCENA” while
  the listing and OSM use Bárcenas. The plan is about 24.80 × 14.91 m.
  The model extrapolates the entrance treatment across one level facing
  Calle 11 de Octubre, with an assumed 3.71 m wall and a hipped metal roof.
- **Municipal building.** The [official address](https://www.gacetaoficial.gob.pa/storage/gacetas/2023/09/29865_A/100463.pdf#page=2)
  places the building next to the fire station. [TVN's report on the proposed move](https://www.tvn-2.com/nacionales/municipio-arraijan-avanza-proceso-traslado_1_2204572.html)
  provides context for the glazed entrance and white fascia. The model depicts
  the cabecera building without asserting current office occupancy. The front
  is 24.45 m wide. The angled rear edge gives perpendicular depths of 26.36
  and 38.87 m. One level, the 5.97 m roof cap, window spacing, flagpole,
  lettering and finishes are approximations. The reported top includes the pole.
- **Fire station.** The [official station directory](https://www.bomberos.gob.pa/estaciones/estaciones/estacion-arraijan-julio-a-martinez/)
  identifies the station. The [August 2023 fire service bulletin](https://www.bomberos.gob.pa/wp-content/uploads/2023/09/boletin-informativo-agosto-2023.pdf#page=20)
  documents the white and red exterior, barred windows and open apparatus bay
  on the right. The approximately 14.4 × 17.5 m roof envelope, orientation,
  lettering and simplified parked engine are illustrative. The roof covers
  the OSM point. The site was fitted between the street bend and municipal
  wall, with a bearing about 5.5° clockwise from the hall.

All geometry and lettering are procedural. The open photos informed observed
architectural features. Other public records and reporting provide factual
context. No imagery is traced or redistributed. Exterior relief represents
glazing and grilles. The buildings contain no modeled interiors beyond the
open garage and pavilion.

## Validation

Run `node --test models/arraijan/landmarks.test.js` from the project root.
The tests check the public records, suppression IDs, all twelve mapped wall
bases to 1 cm of the input coordinates, park containment, station clearance,
bounds, normals, triangle areas, repeated triangles and index limits. Three.js
rays probe the cross, open pavilion, garage, grilles and 243 roof locations.
The five meshes total 14,274 triangles. Front, oblique and rear views were
inspected using a local software rasterizer with back-face culling.

A separate local check polygonized ground-level edges, including thresholds
and planter bases, and compared their union with city tile outlines in
`-8_0` and `-8_1`. Intersection over union was 95.54% for the church,
98.48% for the library and 99.05% for the hall. The fire station ground
footprint cleared the hall by 1.13 m and the nearest 7 m road corridor by
0.69 m. These comparisons measure agreement with map geometry only.

The renderer's nominal 7 m roads already intersect the mapped church and
library by about 12 and 1 m² respectively. Their mapped walls remain in
place. Local sampling with the renderer's 32–110 m terrain blending showed
up to about 0.32 m of residual slope relative to the flat bases at the
library. Ground contact can vary with changes to terrain or platform order.
