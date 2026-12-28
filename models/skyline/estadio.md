# Estadio Rommel Fernández Gutiérrez · E1

`estadio.js` exports `build(THREE)`. Its single record places the origin at the centre of the pitch on a level pad, latitude 9.0358700, longitude −79.4694750. The city projection gives X 5556.08 m east and Z −7285.29 m south of the city origin. The model uses Y up. Its long axis runs 2.06° east of north. The yaw is baked into the mesh.

Use a flat radius of 120 m, blending into the surroundings by about 158 m. The farthest mapped outer vertex lies 117.15 m from the centre. The model reaches 114.90 m in plan and 26.52 m above the pad at the lamp housings. The host supplies the terrain, streets and surrounding plaza.

## Alignment and replacement

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the cached [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html). Coordinates use 109967 m per longitude degree and 110601 m per latitude degree as in `scripts/city.py`.

- Suppress only [r9080390](https://www.openstreetmap.org/relation/9080390), the stadium building in `public/city/2_-4.json`. Its [outer w180003519](https://www.openstreetmap.org/way/180003519) and [inner w665906202](https://www.openstreetmap.org/way/665906202) bound the stands. The stepped shoulders, recessed ends and opposing wings simplify these rings.
- [Track r9080391](https://www.openstreetmap.org/relation/9080391) comprises [w617153655](https://www.openstreetmap.org/way/617153655) and [w665906201](https://www.openstreetmap.org/way/665906201). Their approximate 178 m and 157 m longitudinal extents inform an eight-lane oval with 82.6 m straights and 37.4 m inner radius.
- [Pitch w611769937](https://www.openstreetmap.org/way/611769937) provides the grass envelope and orientation. The marked 105 × 68 m playing surface follows [Spanish Wikipedia contributors, Estadio Rommel Fernández](https://es.wikipedia.org/wiki/Estadio_Rommel_Fern%C3%A1ndez), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Neither the track nor the pitch requires a building replacement.

## Architectural references

The model is original procedural geometry. Commons references were visually inspected in memory. No photos, image textures, external fonts or additional dependencies are included.

- Virpana, [2025 façade](https://commons.wikimedia.org/wiki/File:Estadio_Rommel_Fern%C3%A1ndez_Guti%C3%A9rrez_2025.jpg) and [entrance detail](https://commons.wikimedia.org/wiki/File:Estadio_Rommel_Fern%C3%A1ndez_Guti%C3%A9rrez_en_Ciudad_de_Panam%C3%A1.jpg), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). These show the curved silver fascia, dark joints, vertical red fins, portal recesses and lettering.
- 123Hollic, [2024 entrances](https://commons.wikimedia.org/wiki/File:Entrada_Estadio_Rommel_Fern%C3%A1ndez_noche_2024.jpg) and [2024 interior](https://commons.wikimedia.org/wiki/File:Estadio_Rommel_Fern%C3%A1ndez_2024.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). These show the grouped roof lighting, red seats, glazed suites, players’ tunnel and benches.
- 123Hollic, [September 2021](https://commons.wikimedia.org/wiki/File:Estadio_Rommel_Fern%C3%A1ndez_Septiembre_2021.jpg), [2021 at dusk](https://commons.wikimedia.org/wiki/File:Estadio_Rommel_Fern%C3%A1ndez_al_atardecer_2021.jpg) and [day panorama](https://commons.wikimedia.org/wiki/File:Estadio_Rommel_Fern%C3%A1ndez_Day.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The wider views inform the open goal ends, roof trusses, upper seating and track. Later views take precedence for the renovated exterior.

The roof heights, cantilever depth, simplified seating courses, truss and lamp spacing, colours, gate positions and west-facing lettering are estimates. The video board is placed at the south end for this model. The lamp banks have pale solid lenses for daytime viewing. Entrance and tunnel recesses end at dark back walls. Public interiors, access routes and individual seats are outside the model.

## Verification and camera positions

Run `node --test models/skyline/estadio.test.js`. The six tests cover placement, replacement, geometry, 28 radial façade checks against the outer OSM vertices, playing dimensions, track lanes, roofs, light banks and openings. At 6 m above the pad the model façade is within 6 m radially of each mapped vertex. The geometry uses one indexed draw, 22,256 triangles and 44,552 vertices.

The following views were inspected locally in memory at a 43° vertical field of view. Target X and Z are global metres. Add the Y offset to the host pad elevation. Bearing and pitch are in degrees using the host’s spherical camera convention.

| View | Target X | Target Z | Y offset | Distance | Bearing | Pitch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Southwest overview | 5556.08 | −7285.29 | 5 | 338 | −39 | 42 |
| West entrance | 5470.08 | −7288.29 | 10 | 94 | −92 | 3 |
| Bowl toward north goal | 5556.08 | −7303.29 | 7 | 80 | 18 | 5 |

The previews isolate the model on level ground. Nearby host scenery may affect the entrance sightline.
