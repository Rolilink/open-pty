# Panamá Viejo · cathedral and surrounding ruins

`build(THREE)` in [index.js](index.js) returns six independently selectable
landmarks. Each group contains one indexed, vertex-colored mesh. The six
share a small procedurally generated stone texture per build. There is no
runtime I/O. Place the returned horizontal bounds center at the record's
WGS84 latitude and longitude. The ground plane is Y = 0 in metres, with
+X east, +Y up and +Z south. The rotation is already in the mesh.

| Site | Approximate mesh center (lat, lon) | Estimated height | Plan controls |
|---|---|---:|---|
| Tower and lookout | 9.006701, -79.485257 | 28.5 m | [w669457331](https://www.openstreetmap.org/way/669457331) |
| Cathedral nave, chapels and sanctuary | 9.006929, -79.485151 | 9.3 m | [w669457329](https://www.openstreetmap.org/way/669457329), w1095209539–42 |
| Cabildo and yard fragments | 9.006603, -79.485035 | 6.2 m | [n1298351996](https://www.openstreetmap.org/node/1298351996), [w1095209538](https://www.openstreetmap.org/way/1095209538), w1263991266, w1095209546 and w1095209548 |
| Casas Terrín | 9.007057, -79.485648 | 8.2 m | [n6269089435](https://www.openstreetmap.org/node/6269089435), w1095209543–45 |
| Casa Alarcón | 9.007558, -79.485295 | 6.6 m | [w669457330](https://www.openstreetmap.org/way/669457330), w1095209534–37 |
| Iglesia y Convento de Santo Domingo | 9.008096, -79.485754 | 8.1 m | [w669457328](https://www.openstreetmap.org/way/669457328), w1095209529–33 and w1267630727 |

Each record links the individual features in `sources`. Only the tower and
Cabildo have generic extrusions to suppress in city tile `1_-3`. The
cathedral outline is an archaeological site, and the separate tower way
occupies a cutout in its southwest corner. The four other records therefore
have empty `replaces` lists. The Cabildo assignment of the unnamed ruin
uses proximity to the named node, its partition and the passage behind the
church. The extent of its rear yard is inferred. The south wall of Santo Domingo
is set 0.25 to 0.89 m inward from the mapped line so the thick masonry
clears the 1.8 m wide [path](https://www.openstreetmap.org/way/550789882) in the renderer.

## Plan and estimates

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the local
[Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
`.cache/panama-latest.osm.pbf`. A streaming pass retained nodes in
8.999–9.010 N and 79.480–79.491 W, followed by local way lookup. The
working origin is (9.0067, -79.48525). The site frame follows the nave,
with its north entrance facing approximately 350° true. To reproduce local
coordinates, compute east and south offsets E and S with 109,967 and
110,601 m per degree respectively, then use
`x = E cos(10°) − S sin(10°)` and `z = E sin(10°) + S cos(10°)`.
Each mesh is rotated back to the city axes before centering.

- Iosvany Hernández Mora, [*Arqueología en la catedral de Panamá (1519–1671)*](https://manglar.uninorte.edu.co/bitstream/handle/10584/10096/9789587893281%20eArqueolog%C3%ADa-Catedral%20de%20Panam%C3%A1.pdf?isAllowed=y&sequence=1#page=85),
  Universidad del Norte, 2022, chapter 2, especially figure 2.3 and surrounding
  text. The study gives a 47.62 × 19.40 m nave, 7.70 × 9.35 m altar area,
  a roughly 10 m square tower with 1.8 m walls, nearly 29 m high, and three
  round arches per face at the top. The model uses a 19.48 m paved width
  to meet the mapped side walls and keeps the side chapels open.
- The mapped tower is irregular, about 8.4 × 9.3 m. I used a 9.6 m square
  centered on the mapped tower, with 1.8 m walls below, to reconcile the
  two sources. Tops of the four stages are estimated at 9.15, 16.55, 23.05
  and 28.5 m. The stepped setbacks, individual openings, brickwork, exposed
  stair recess, modern stairs, canopy, ramp and rails are interpretations
  of photographs. The lookout is schematic and the ruined nave is open to
  the sky. The model depicts surviving fabric and selected visitor works.
- The [Patronato site guide](https://www.patronatopanamaviejo.org/sitio-arqueologico/)
  identifies the structures, the south-facing apse and the Cabildo passage.
  Juan B. Sosa's *Panamá la Vieja* describes the [Cabildo rooms and yard](https://www.patronatopanamaviejo.org/docs/PANAMA_LA_VIEJA_2019.pdf#page=59)
  and [Santo Domingo church and cloister](https://www.patronatopanamaviejo.org/docs/PANAMA_LA_VIEJA_2019.pdf#page=88).
  Historical descriptions inform the layout. Openings, surviving heights,
  missing stretches, small piers and interior partitions outside the mapped
  wall lines are estimated. Broken crests and stone colors are procedural.
  The extra digits in placement and `heightM` serve geometry checks only.

## Photographic references

Wikimedia Commons photographs were consulted visually. No imagery is shipped,
sampled into the texture or traced. The following references are
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) unless indicated.

- Mirna Isabel Jaramillo, [west face](https://commons.wikimedia.org/wiki/File:Frontal_Torre_Panam%C3%A1_Viejo.JPG)
  and [southwest corner](https://commons.wikimedia.org/wiki/File:Lateral_Torre_Panam%C3%A1_Viejo.JPG).
  Jarima05, [stair scar and ramp](https://commons.wikimedia.org/wiki/File:Vieja_Perspectiva.JPG).
  Editorpana, [view along the nave wall](https://commons.wikimedia.org/wiki/File:Panama_viejo_torre_y_ruina.jpg)
  ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)).
- Kelsey Navarro, [portal](https://commons.wikimedia.org/wiki/File:Torre_de_la_Catedral_DSC07582.JPG)
  and [nave from the tower](https://commons.wikimedia.org/wiki/File:Plaza_Mayor_DSC07567.JPG).
  Rodolfo Aragundi, [lookout interior](https://commons.wikimedia.org/wiki/File:Torre_de_la_Catedral_Panam%C3%A1_Viejo_desde_adentro.jpg)
  ([CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)).
  Kiwanils, [aerial context](https://commons.wikimedia.org/wiki/File:TORRE_PANAMA_VIEJO_DESDE_EL_CIELO.jpg).
  Tomo．N, [cathedral elevation](https://commons.wikimedia.org/wiki/File:Catedral_de_Panam%C3%A1_Viejo.JPG).
- Ayaita, [Cabildo](https://commons.wikimedia.org/wiki/File:Cabildo_en_las_ruinas_de_Panam%C3%A1_Viejo.JPG)
  and [Terrín frontage](https://commons.wikimedia.org/wiki/File:Casas_Terr%C3%ADn.JPG)
  ([CC0](https://creativecommons.org/publicdomain/zero/1.0/)).
  Ssaucedoc, [Terrín aerial](https://commons.wikimedia.org/wiki/File:Vista_A%C3%A9rea_de_las_Casas_Terr%C3%ADn.jpg)
  and Nancy507, [brick arch](https://commons.wikimedia.org/wiki/File:Arco_en_Panam%C3%A1_Viejo.jpg)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
- Gustavob528, [Alarcón from the tower](https://commons.wikimedia.org/wiki/File:El_pasado_viendo_hacia_el_futuro_%28Vista_desde_la_torre_de_Catedral%29.JPG).
  Isaías Montilla, [Alarcón masonry](https://commons.wikimedia.org/wiki/File:Casa_Alarc%C3%B3n_-_Panam%C3%A1_Viejo.JPG).
  Gualberto107, [Santo Domingo](https://commons.wikimedia.org/wiki/File:Convent_of_Santo_Domingo_in_Old_Panama_site.jpg)
  and Luigivampire, [window bracing](https://commons.wikimedia.org/wiki/File:Iglesia_y_convento_de_Santo_Domingo_%284%29.JPG).

## Checks

Run `node --test models/viejo/viejo.test.js` from the repository root.
Tests cover the renderer contract, repeatability, mesh budgets, finite
attributes, triangle areas and normals, independent PBF control points,
the belfry, lower apertures, nave, ramp, neighboring ruins and path clearance. Browser-free
orthographic previews were checked from the plaza, northeast, and overhead.

A local comparison of the modeled tower's ground hull to w669457331 gave
about 84% intersection over union. The chosen square encloses the smaller
OSM footprint. The renderer seats each record at one elevation. Sampling
the local 50 m relief grid with the six 32–110 m platform transitions used
in the renderer gave maximum absolute differences of about 0.04 m for
the tower, 0.21 m for the cathedral and 0.28 m across all six models.
The unadjusted grid gave up to 0.53 m at Santo Domingo. At shallow angles some low walls may sit slightly above or
below the terrain. These models are for city-scale visualization.
