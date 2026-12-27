# Casco Antiguo landmarks

Call `build(THREE)` from `index.js`. Each record contains a standalone group with
one indexed, vertex-colored mesh. The origin is the horizontal center of the
world-aligned mesh bounds at ground level. Place it at the returned latitude
and longitude with no further rotation. Coordinates are in meters, X east,
Y up and Z south. Suppress all generic building IDs in `replaces` once,
including the shared Teatro Nacional and Palacio Nacional outline.

## Placement and scale

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Coordinates and plan
sizes approximated from public OSM node and way coordinates, checked against
the [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html).
The plan measurements below use facade-aligned extents, rounded to decimeters,
with 109,980 m per longitude degree and 110,600 m per latitude degree. Front
bearings run clockwise from north. Asymmetric trim and annexes shift mesh
centers slightly from the main rectangles. Returned precision permits repeatable
alignment and does not indicate survey accuracy.

| Building and OSM reference | Center lat, lon | Plan W × D (m) | Front | Estimated top (m) |
|---|---|---|---|---|
| [Catedral](https://www.openstreetmap.org/way/140348509) | 8.9526436, -79.5353477 | 34.4 × 61.7 plus north annex | 94.55° | 31.40 |
| [Teatro Nacional](https://www.openstreetmap.org/node/14292072420) | 8.9528193, -79.5331013 | 35.8 × 30.2 | 4.4° | 19.12 |
| [Palacio Municipal](https://www.openstreetmap.org/way/301268537) | 8.9519873, -79.5349433 | 26.0 × 26.1 max | 5.1° | 20.64 |
| [Museo del Canal](https://www.openstreetmap.org/relation/2389829) · [outer](https://www.openstreetmap.org/way/140461896) | 8.9518095, -79.5346679 | 26.7 × 55.6 | 5.4° | 20.81 |
| [Palacio Nacional](https://www.openstreetmap.org/way/140348512) | 8.9524592, -79.5331320 | 49.8 × 48.5 max | 184.4° | 21.23 |
| [La Merced](https://www.openstreetmap.org/way/301268556) | 8.9527236, -79.5366254 | 22.8 × 40.6 excluding chapels | 279.5° | 20.22 |
| [San José](https://www.openstreetmap.org/way/157401240) | 8.9513811, -79.5360090 | 19.7 × 36.8 | 5.7° | 24.97 |

All heights are **model estimates**. OSM gives no measured heights for these
outlines. The cathedral uses a 7 m tower width, approximately 17 m to the belfry
base and 14.4 m for the upper tiers, spire and cross. The civic buildings assume
roughly 5–7 m per historic storey with parapets, pediments or roof rise added.
The theatre occupies the narrower north projection of way 140348512, split
at its shoulders. The internal boundary is inferred. Side and rear bays, roof
pitches, colors and ornament are schematic. Doors and windows are opaque reliefs.
No interiors, photographic textures or copied image assets.

La Merced includes the separately mapped [south chapel](https://www.openstreetmap.org/way/1590457489)
and [north chapel](https://www.openstreetmap.org/way/1590457490), approximately
5.1 × 7.7 m and 4.5 × 5.7 m. Its origin includes both. The square towers
are about 4.7 m wide, with a modeled 12.1 m shaft, 5.3 m bell stage and
2.8 m dome and cross. San José has a single 5.4 m wide tower. Its estimated
height includes a 12.5 m shaft, 5.7 m bell stage and 6.8 m upper drum, spire
and cross. The elevations use approximate ratios to mapped tower or facade
width, with the tower width at San José itself inferred from the facade.

## Architectural references

Original procedural models. Open photographs consulted for architectural
features, proportions and colors. Credits for Wikimedia Commons references
follow, using [BY 3.0](https://creativecommons.org/licenses/by/3.0/),
[BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

- Catedral — [Editorpana](https://commons.wikimedia.org/wiki/File:Catedral_panama.jpg)
  (BY 3.0), [Desi burgos](https://commons.wikimedia.org/wiki/File:Catedral_de_Panama.jpg)
  (BY-SA 3.0). Paired white towers, clock, stone screen and three portals.
- Teatro — [Melpanama](https://commons.wikimedia.org/wiki/File:Teatro_Nacional_Panam%C3%A1.jpg)
  (BY 3.0). Arcade, paired pediments, canopy and medallions.
- Municipal — [David A. Nuñez Linares](https://commons.wikimedia.org/wiki/File:Palacio_Municipal_Panam%C3%A1.jpg)
  (BY-SA 3.0). Monumental columns and four projecting balconies.
- Museo — [Editorpana](https://commons.wikimedia.org/wiki/File:Museo_del_Canal_02.jpg)
  (BY 3.0). Five bays, green doors, dormers and continuous central balcony.
- Nacional — [Virpana](https://commons.wikimedia.org/wiki/File:Palacio_de_Gobierno_-_Sede_del_Ministerio_de_Gobierno_de_Panam%C3%A1.jpg)
  (CC0 1.0), [Gualberto107](https://commons.wikimedia.org/wiki/File:National_Palace_of_the_Ministry_of_Government_and_Justice_in_Panama%27s_Old_Town.jpg)
  (BY-SA 3.0). Arched entries, five upper bays and central crest.
- La Merced — [Danelet](https://commons.wikimedia.org/wiki/File:Iglesia_de_la_Merced_Panam%C3%A1.jpg)
  ([BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)),
  [Franco4444](https://commons.wikimedia.org/wiki/File:Iglesia_Nuestra_Se%C3%B1ora_de_La_Merced_en_Panam%C3%A1.JPG)
  (BY-SA 3.0). Twin cupolas, stone gable, clock and contrasting chapel trim.
- San José — [Isaías Montilla](https://commons.wikimedia.org/wiki/File:Iglesia_de_San_Jos%C3%A9_en_el_Casco_Antiguo.JPG)
  (BY-SA 3.0), [Y.Y.Y.G.](https://commons.wikimedia.org/wiki/File:Iglesia_de_San_Jos%C3%A9_CascoViejo.jpg)
  ([BY 2.0](https://creativecommons.org/licenses/by/2.0/)). Single corner
  belfry, blue-gray trim, oculus and shuttered openings.

Architectural context from Spanish Wikipedia contributors,
[Catedral de Panamá](https://es.wikipedia.org/wiki/Catedral_de_Panam%C3%A1),
[Iglesia de la Merced](https://es.wikipedia.org/wiki/Iglesia_de_la_Merced_%28Panam%C3%A1%29)
and [Teatro Nacional de Panamá](https://es.wikipedia.org/wiki/Teatro_Nacional_de_Panam%C3%A1)
([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).

Run `node --test models/casco/landmarks.test.js` from the project root.
The tests exercise the public interface, placement, mesh budget, bounds,
finite attributes and triangle areas. Front oblique and elevated reverse-side
oblique views checked in Three.js with headless Chrome. Captures are temporary.


A local placement check polygonized the ground-contact mesh edges and
compared their union to the corresponding OSM building polygons in city
tiles `-1_0` and `-1_1`. Intersection over union was 96.7% for the cathedral,
99.7% for the combined theatre and palace, 97.0% for Palacio Municipal,
99.4% for the museum, 94.9% for La Merced with both chapels, and 99.0%
for San José. This checks agreement with the mapped plans only.
