[Mateo Iturralde](README.md) · [#165](https://github.com/Rolilink/open-pty/issues/165)

# Mateo Iturralde · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Circunvalación · w44883649 · CURB01

[w44883649](https://www.openstreetmap.org/way/44883649) · 9.031481, -79.500064 · **limited**

**Observación**

CURB01 frames 18 and 19 support paired solid yellow barriers along the visible reach. The reverse view reveals structures beyond the barriers. Neither view establishes where the tagged deck begins or ends, or whether a lower path continues beneath it.

**Contraste**

CURB01 frame 18 (2024-01-05) looks plausibly north with the peach building on the right. CURB01 frame 19 (2024-01-06) puts the same frontage on the left and looks back toward the structures at the south end. Both show yellow barriers on both edges. The v33 secondary one-way tags give the road topology. The separate bridge w82225434 is tagged layer 1 and foot=no.

**Decisión de modelado**

Use the barriers only along the matched approach and retain the separate mapped links, crossing nodes and bridge layer. Leave deck elevations and clearance to a side view tying both barrier ends to the ramp, bridge and lower roads.

**Segunda comprobación**

At Circunvalación, yellow sidewalls continue into the ramp approach. The one-way approach w44883649 has no deck tag. At the join, w82225434 is bridge=yes, layer=1, foot=no. Check both landings before lifting any part of the approach. The shared walking node on w44883649 cannot be extended across the restricted bridge.

- curb01:18 · [Mapillary 1313038739381923](https://www.mapillary.com/app/?pKey=1313038739381923) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031339, -79.500068 · 15.8 m
- curb01:19 · [Mapillary 961958748972754](https://www.mapillary.com/app/?pKey=961958748972754) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031641, -79.500068 · 17.7 m

~~~sh
python3 field.py feature w44883649
~~~

## Circunvalación · w1262286619 · CURB01

[w1262286619](https://www.openstreetmap.org/way/1262286619) · 9.031189, -79.491762 · **limited**

**Observación**

CURB01 frame 21 supports an asymmetric junction edge. CURB01 frame 20 adds a local stair and wall cue, with the exact landing unresolved. The mapped footbridge w1266554837 and metal steps w1324862091 are separate records. A view of steps on the bank does not identify either record.

**Contraste**

CURB01 frame 20 (2024-01-06) looks across pavement at a tree, sloping bank, stepped access and curved wall. CURB01 frame 21 (2024-01-05) looks roughly northwest along the junction approach with the bank and tree on the left and a yellow-edged grass verge on the right. That fits a junction-side station on the v5 asphalt tertiary, with some frontage possibly on the adjoining link.

**Decisión de modelado**

Keep the different edge treatments local to the junction. Preserve mapped link, footway and stair alignments. Walk the bank-side edge from the junction to the stair foot and stop to verify sidewalk gaps, drainage, landing connections and any shelter.

- curb01:20 · [Mapillary 707328064773537](https://www.mapillary.com/app/?pKey=707328064773537) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031298, -79.491702 · 13.7 m
- curb01:21 · [Mapillary 1102133084257233](https://www.mapillary.com/app/?pKey=1102133084257233) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031054, -79.491695 · 16.7 m

~~~sh
python3 field.py feature w1262286619
~~~

## Calle K · w45057398 · CURB01

[w45057398](https://www.openstreetmap.org/way/45057398) · 9.036942, -79.495032 · **hold**

**Observación**

CURB01 frame 22 offers a fence and grade cue near Calle K. CURB01 frame 23 shows a setback and stairs at another possible frontage. The pair does not establish one gate line, sidewalk profile or drainage treatment for the selected station.

**Contraste**

CURB01 frame 22 (2024-09-27) is close to the station and plausibly looks southwest along the bend, with a fenced frontage on a sloping paved edge and the near curb largely hidden. CURB01 frame 23 (2024-01-06) looks across a verge toward raised stepped entries from much farther north. The older view could be on an adjoining frontage. The v17 residential curve and nearby living street w694287640 are distinct mapped ways.

**Decisión de modelado**

Keep the v17 residential centerline and the separately mapped living street. Hold new frontage, curb and stair details. Take a ground-level view in each direction from the bend and a cross-street-level photo that ties the fence and any steps to entrances on that way.

- curb01:22 · [Mapillary 1229985201676968](https://www.mapillary.com/app/?pKey=1229985201676968) · [ELasso](https://www.mapillary.com/app/user/ELasso) · 2024-09-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037025, -79.494942 · 13.5 m
- curb01:23 · [Mapillary 500317115678199](https://www.mapillary.com/app/?pKey=500317115678199) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037670, -79.495447 · 92.6 m

~~~sh
python3 field.py feature w45057398
~~~

## Instituto Dr. Alfredo Cantón · w824630082 · EDGE01

[w824630082](https://www.openstreetmap.org/way/824630082) · 9.033521, -79.495470 · **hold**

**Observación**

EDGE01 2 shows houses and gates above the street. EDGE01 3 shows a speed hump and a planted slope. EDGE01 4 shows barred residential frontage. Walls, buildings and trees screen the site beyond. These are surface street-level photos with no identifiable school building, deck or through route. The shelter in SM01 25 remains unassigned.

**Contraste**

SM01 25 (2024-09-27) shows a northwest gate beside a vegetated bank without clear school identification. EDGE01 2, EDGE01 3 and EDGE01 4 (all 2024-01-05) approach the southern boundary and cannot verify that gate.

**Decisión de modelado**

Keep only the v1 school area and name. Leave buildings, grades and access on hold. Seek a public uphill view tying the w1223989785 bend to a signed school gate and its threshold.

- edge01:2 · [Mapillary 1064535124821892](https://www.mapillary.com/app/?pKey=1064535124821892) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033233, -79.495505 · 32.2 m
- edge01:3 · [Mapillary 1131936211554627](https://www.mapillary.com/app/?pKey=1131936211554627) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033276, -79.495779 · 43.4 m
- edge01:4 · [Mapillary 421763010448072](https://www.mapillary.com/app/?pKey=421763010448072) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033142, -79.495189 · 52.1 m

~~~sh
python3 field.py feature w824630082
~~~

## Instituto Dr. Alfredo Cantón · w824630082 · SM01

[w824630082](https://www.openstreetmap.org/way/824630082) · 9.034502, -79.494914 · **hold**

**Observación**

OSM v1 maps Instituto Dr. Alfredo Cantón as an amenity=school area near service way w1223989785. Frame 25 from September 2024 shows a gate and projecting shelter beside a vegetated bank with fencing above. Their connection to the school is unresolved.

**Contraste**

Frame 25 looks uphill from the northwest, 115.6 m from the site center. The bank screens the grounds and the visible sign does not identify the school.

**Decisión de modelado**

Retain the school perimeter and name. Match the gate to the service bend and a signed entrance from a second approach before assigning access or buildings. Keep the estimated 47.6–85.5 m neighborhood range separate from entrance grade.

- sm01:25 · [Mapillary 1002633224993969](https://www.mapillary.com/app/?pKey=1002633224993969) · [ELasso](https://www.mapillary.com/app/user/ELasso) · 2024-09-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035480, -79.495286 · 115.6 m

~~~sh
python3 field.py feature w824630082
~~~

## Zona Paga · w593230846 · SM01

[w593230846](https://www.openstreetmap.org/way/593230846) · 9.030834, -79.501836 · **limited**

**Observación**

Frames 26 and 28 look along the same Avenida Domingo Díaz frontage in opposite directions. Frame 27 faces the stepped mall envelope and low screened strip. OSM v2 tags the narrow strip as a platform with tactile paving. Adjacent w593230839 has two tagged levels.

**Contraste**

Frame 26 shows the screen turning under a thin projecting roof in 2026. Frames 27–28 distinguish the low strip from the taller Las Colinas wall in 2024. Only w593230839 carries building:levels=2 in this pair.

**Decisión de modelado**

Preserve the narrow platform footprint, screen return and canopy underside separately from the mall. Check the ends against both dates. Retain tactile_paving=yes as a tag and hold its layout, individual bay changes and links to the footbridge or parking passage.

- sm01:26 · [Mapillary 1517035233203186](https://www.mapillary.com/app/?pKey=1517035233203186) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030795, -79.501460 · 41.6 m
- sm01:27 · [Mapillary 1004637667840555](https://www.mapillary.com/app/?pKey=1004637667840555) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030658, -79.501793 · 20.0 m
- sm01:28 · [Mapillary 278394508596743](https://www.mapillary.com/app/?pKey=278394508596743) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030753, -79.502038 · 23.9 m

~~~sh
python3 field.py feature w593230846
~~~

## Estadio Bernardo "Candela" Gil · w387218858 · SM01

[w387218858](https://www.openstreetmap.org/way/387218858) · 9.030533, -79.498632 · **limited**

**Observación**

OSM v3 maps the Estadio Bernardo “Candela” Gil site. Frame 30 shows its signed, banded avenue wall below an overhanging roof with exposed trusses. Steps and railings are visible beside a recessed opening under a separate projecting canopy. Frame 31 shows the adjoining span in January 2024. Frame 29 crops the signed frontage in January 2026.

**Contraste**

Frame 30 places the named wall beside a projecting canopy. Frame 31 shows a transverse span at that end, so the canopy and steps cannot yet be assigned to stadium access.

**Decisión de modelado**

Keep the roof projection, open truss bays and wall setback on the visible frontage. Trace footbridge w1266553500, covered steps w1266553499 and subway entrance n12259341074 to their actual landings before assigning the canopy, interior or pedestrian links.

- sm01:29 · [Mapillary 1392567929315368](https://www.mapillary.com/app/?pKey=1392567929315368) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030167, -79.498642 · 40.5 m
- sm01:30 · [Mapillary 1948631395538734](https://www.mapillary.com/app/?pKey=1948631395538734) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030272, -79.498929 · 43.6 m
- sm01:31 · [Mapillary 1486355971961844](https://www.mapillary.com/app/?pKey=1486355971961844) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030355, -79.499138 · 59.0 m

~~~sh
python3 field.py feature w387218858
~~~

## Circunvalación · w82225434 · SM01

[w82225434](https://www.openstreetmap.org/way/82225434) · 9.030725, -79.500185 · **limited**

**Observación**

OSM v5 tags Circunvalación as a one-way secondary bridge with layer=1 and foot=no. Línea 2 w684868237 has layer=2. Frame 33 shows a narrow railed roadway below a transverse elevated span. Frames 32 and 34 show a green building from different positions without tracing the full crossing.

**Contraste**

Frame 33 shows vertical separation but does not uniquely identify either deck. The green frontage in frames 32 and 34 gives no reliable evidence of building use.

**Decisión de modelado**

Keep the vehicle bridge distinct from rail and exclude pedestrian routing on this way. Check w1324729458 and w1324729459 against separate ground approaches. Hold span attribution, pier positions and clearance until both ends and the underside can be matched.

- sm01:32 · [Mapillary 1388222508559567](https://www.mapillary.com/app/?pKey=1388222508559567) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030653, -79.500291 · 14.2 m
- sm01:33 · [Mapillary 1697252667348986](https://www.mapillary.com/app/?pKey=1697252667348986) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030852, -79.500160 · 14.3 m
- sm01:34 · [Mapillary 1447092212685975](https://www.mapillary.com/app/?pKey=1447092212685975) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030687, -79.500028 · 17.8 m

~~~sh
python3 field.py feature w82225434
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
