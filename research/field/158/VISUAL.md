[24 de Diciembre](README.md) · [#158](https://github.com/Rolilink/open-pty/issues/158)

# 24 de Diciembre · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle 53 · w621261222 · CURB01

[w621261222](https://www.openstreetmap.org/way/621261222) · 9.087872, -79.345190 · **hold**

**Observación**

CURB01 frame 168 shows paving close to one corner frontage, while CURB01 frame 169 shows grass interrupted by access paving. Both are historical neighborhood context. The selected street's current sidewalk, curb and drainage pattern remain unverified.

**Contraste**

CURB01 frame 168 (2015-11-13) shows a hard-edged corner and shaded arched frontage between diverging streets. CURB01 frame 169 (2015-11-13) shows a grassy corner with scattered painted masonry frontages and a curb return. The north and southeast camera points are on other streets, well outside the selected station. Neither corner supplies a distinctive tie to w621261222 v2 or its junction with a nearby mapped residential way.

**Decisión de modelado**

Keep the v2 residential asphalt alignment. Hold curb, sidewalk and frontage treatments. Get current views from both directions on the selected line, including close views of its own curb returns and verge breaks.

- curb01:168 · [Mapillary 1010731812999635](https://www.mapillary.com/app/?pKey=1010731812999635) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088790, -79.345208 · 101.5 m
- curb01:169 · [Mapillary 599850670998205](https://www.mapillary.com/app/?pKey=599850670998205) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.087581, -79.344374 · 95.3 m

~~~sh
python3 field.py feature w621261222
~~~

## Avenida Principal Nuevo Tocumen · w180398072 · CURB01

[w180398072](https://www.openstreetmap.org/way/180398072) · 9.101848, -79.349503 · **hold**

**Observación**

CURB01 frames 170 and 171 support road-level margins below an elevated rail deck in the surrounding corridor. The older construction view and newer covered-span view leave the connector's exact curb side, crossing and stop connection uncertain.

**Contraste**

CURB01 frame 170 (2026-12-30) shows a grass-backed curb beside a viaduct pier and a covered pedestrian span ahead. CURB01 frame 171 (2024-01-08) shows a yellow hard edge under a similar viaduct, with roadworks and much of the roadway obscured. Both cameras are south of the selected station, and the along-viaduct views could show the nearby concrete trunk w557664978 instead of the short asphalt tertiary connector. Layer-2 rail w684887067 fits the corridor context.

**Decisión de modelado**

Keep the v14 two-lane one-way asphalt connector distinct from the trunk and the layer-2 rail. Preserve tagged path, steps and stop locations. Check the connector mouth from both approaches and cross-view the two carriageways to place the curb, crossing and any refuge.

- curb01:170 · [Mapillary 1703285911575926](https://www.mapillary.com/app/?pKey=1703285911575926) · [edward](https://www.mapillary.com/app/user/edward) · 2026-12-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.101750, -79.349478 · 11.2 m
- curb01:171 · [Mapillary 1563362134444701](https://www.mapillary.com/app/?pKey=1563362134444701) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.101731, -79.349623 · 18.4 m

~~~sh
python3 field.py feature w180398072
~~~

## Calle 5ta El Valle de Cerro Azul · w885380461 · CURB01

[w885380461](https://www.openstreetmap.org/way/885380461) · 9.122021, -79.367093 · **limited**

**Observación**

CURB01 frame 172 shows how the grass follows the road. CURB01 frame 173 resolves a bare patch at the pavement edge and raised grass toward the gate and wall. The visible frontage supports a soft verge. The wall's structural role and runoff path remain uncertain.

**Contraste**

CURB01 frame 172 (2024-01-08), looking along the southwest–northeast alignment, shows trees on the left and rising grass with a gate and masonry wall on the right. CURB01 frame 173 (2024-01-08) looks sideways across the road edge at the same distinctive gate and wall arrangement. The frontage fits the mapped outlines southeast of the tagged two-lane asphalt residential way, even though the second ray points back toward the station.

**Decisión de modelado**

Use a local grass and soil edge following the existing grade at this frontage. Keep the tagged road alignment and limit the treatment to the matched reach. Check farther along both edges and across the grade for drains, hard curb breaks and any retaining structure.

- curb01:172 · [Mapillary 1844482549305678](https://www.mapillary.com/app/?pKey=1844482549305678) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.121957, -79.367198 · 13.5 m
- curb01:173 · [Mapillary 2022760644792972](https://www.mapillary.com/app/?pKey=2022760644792972) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.122093, -79.366990 · 13.9 m

~~~sh
python3 field.py feature w885380461
~~~

## Parque Escondido Altos de Cerro Azul · w1130875762 · EAST01

[w1130875762](https://www.openstreetmap.org/way/1130875762) · 9.209684, -79.396169 · **hold**

**Observación**

OSM v1 maps a recreation ground near residential road w164638350. The nearby entrance node has no confirmed park connection in this sample. Estimated display grades span 759.4–772.3 m over 150 m. No matched view resolves the approach.

**Contraste**

The wheelchair=no tag belongs to entrance n10293017936. Its proximity to the recreation ground cannot establish a park entrance or site-wide accessibility.

**Decisión de modelado**

Preserve the mapped features and pinned terrain. Check boundary membership and path continuity before linking the entrance. Hold steps, path slopes, landscaping and access claims.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1130875762
~~~

## Parque Logístico Panamá · w1292264226 · EAST01

[w1292264226](https://www.openstreetmap.org/way/1292264226) · 9.106390, -79.357719 · **hold**

**Observación**

OSM v4 maps Parque Logístico Panamá as industrial land. Separate records identify industrial building w1292264227 with two tagged levels and stream w1577950213. No matched view establishes site access or drainage works.

**Contraste**

The landuse=industrial panel is clipped. Neither containment of w1292264227 nor a crossing of stream w1577950213 follows from proximity.

**Decisión de modelado**

Keep all three geometries distinct. Check the full boundary against the building and stream course. Hold gates, loading yards, channel works and any crossing elevations.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1292264226
~~~

## Centro Comercial Megamall · w618627375 · EAST01

[w618627375](https://www.openstreetmap.org/way/618627375) · 9.098833, -79.351597 · **limited**

**Observación**

OSM v7 maps the Megamall building. Eastern views 43–44 show projecting blue and green volumes along a grass verge in 2015. The closer 2021 view in 42 shows the Megamall sign, a blue frontage, a sloping canopy edge toward Madison and curbed planting islands. Door position and recess depth remain unresolved.

**Contraste**

Frame 42 shows a diagonal roof edge between signed volumes, but palms screen the lower frontage. Frames 43–44 are both from November 2015 and cannot confirm a current entrance recess.

**Decisión de modelado**

Match the projecting corners to the footprint using Madison Store n10856704315 as a landmark. Hold present finishes, doors, west elevation and levels. Check layer -1 service way w675309592 separately before inferring loading access.

- east01:42 · [Mapillary 1010385443150802](https://www.mapillary.com/app/?pKey=1010385443150802) · [JacobMendoza](https://www.mapillary.com/app/user/JacobMendoza) · 2021-10-22 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098369, -79.350146 · 167.6 m
- east01:43 · [Mapillary 2854194004898312](https://www.mapillary.com/app/?pKey=2854194004898312) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.099382, -79.349602 · 227.5 m
- east01:44 · [Mapillary 1140900989743764](https://www.mapillary.com/app/?pKey=1140900989743764) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098907, -79.349537 · 226.7 m

~~~sh
python3 field.py feature w618627375
~~~

## Metro Bus Patio Nueva Doña · w555514736 · EAST01

[w555514736](https://www.openstreetmap.org/way/555514736) · 9.100758, -79.356683 · **limited**

**Observación**

Bus station area v3. In 2022, 46 and 47 show a curbed lane, open paved yard and low open-sided shelter roofs. Frame 45 shows an unlocated utility wall close-up.

**Contraste**

Frames 46–47 show the curbed lane and open-sided roofs in January 2022. The close-up in 45 cannot locate a gate or establish public access.

**Decisión de modelado**

Retain the bus station area and service way w628886838. Check shared nodes toward w1448110623 independently of Plaza Nuevo Tocumen w1179634033. Hold public access, gate position, shelter dimensions and internal grades.

- east01:45 · [Mapillary 1097815147427330](https://www.mapillary.com/app/?pKey=1097815147427330) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2022-01-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.100452, -79.357039 · 51.8 m
- east01:46 · [Mapillary 3405553066338192](https://www.mapillary.com/app/?pKey=3405553066338192) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2022-01-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.099834, -79.356251 · 112.8 m
- east01:47 · [Mapillary 459404199137090](https://www.mapillary.com/app/?pKey=459404199137090) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2022-01-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.101274, -79.357767 · 132.1 m

~~~sh
python3 field.py feature w555514736
~~~

## Parque Logístico Panamá · w1292264226 · EDGE01

[w1292264226](https://www.openstreetmap.org/way/1292264226) · 9.102696, -79.358129 · **hold**

**Observación**

OSM v4 maps industrial land. EDGE01 70 shows a pale building above a fenced bank on 2024-01-08. On 2026-12-30, traffic and hedges limit EDGE01 68. EDGE01 69 shows fencing and a lattice tower beside the surface road. The elevated Línea 2 deck is separate. The building and fence remain unassigned.

**Contraste**

EAST01 45–47 concern the separate bus depot. EDGE01 68–70 do not identify the two-level building w1292264227 farther northwest or show a crossing of stream w1577950213.

**Decisión de modelado**

Keep the industrial area, building, streams and surface service way w1577975987 distinct. Check the full outline and seek a signed approach and stream-bank view before adding gates, drainage works or crossing grades.

- edge01:68 · [Mapillary 1908563320171543](https://www.mapillary.com/app/?pKey=1908563320171543) · [edward](https://www.mapillary.com/app/user/edward) · 2026-12-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.102362, -79.358162 · 37.1 m
- edge01:69 · [Mapillary 1662989914916820](https://www.mapillary.com/app/?pKey=1662989914916820) · [edward](https://www.mapillary.com/app/user/edward) · 2026-12-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.102602, -79.357777 · 40.1 m
- edge01:70 · [Mapillary 1140683313595333](https://www.mapillary.com/app/?pKey=1140683313595333) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.102554, -79.358289 · 23.6 m

~~~sh
python3 field.py feature w1292264226
~~~

##  · w388518506 · LOCAL01

[w388518506](https://www.openstreetmap.org/way/388518506) · 9.096438, -79.324471 · **hold**

**Observación**

LOCAL01 502–503 leave the north leg and its connection opposite the mapped footpath unresolved.

**Contraste**

LOCAL01 502 and 503 both face grassy frontages at the south junction. Neither follows the northbound target enough to verify the residential way tagged unpaved.

**Decisión de modelado**

Keep the pinned centerline. Hold the surface boundary and pedestrian connection at the south junction until a view looks north along the target.

- local01:502 · [Mapillary 1091657517992792](https://www.mapillary.com/app/?pKey=1091657517992792) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.096115, -79.324554 · 36.9 m
- local01:503 · [Mapillary 147630850709685](https://www.mapillary.com/app/?pKey=147630850709685) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.096093, -79.324295 · 42.9 m

~~~sh
python3 field.py feature w388518506
~~~

##  · w621263596 · LOCAL01

[w621263596](https://www.openstreetmap.org/way/621263596) · 9.090393, -79.349774 · **limited**

**Observación**

LOCAL01 504 shows curved corner curbs next to grass and visibly worn paving. LOCAL01 505 shows paved frontage access along the return view.

**Contraste**

LOCAL01 504 looks northeast through the mapped corner onto a puddled, patchy approach. LOCAL01 505 looks back southwest along a darker paved reach. The asphalt tag gives no basis for a uniform finish.

**Decisión de modelado**

Use a worn corner apron and short curb returns at the visible intersection. Stop the wear treatment where the corner leaves view. Check the present surface and curb breaks before extending it.

- local01:504 · [Mapillary 515445976157219](https://www.mapillary.com/app/?pKey=515445976157219) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.090257, -79.350014 · 30.4 m
- local01:505 · [Mapillary 979269636211855](https://www.mapillary.com/app/?pKey=979269636211855) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.090542, -79.349644 · 21.8 m

~~~sh
python3 field.py feature w621263596
~~~

## Calle Libertad · w620953318 · LOCAL01

[w620953318](https://www.openstreetmap.org/way/620953318) · 9.105864, -79.333566 · **limited**

**Observación**

LOCAL01 506 shows a grass buffer between asphalt and the strip along the wall. LOCAL01 507 shows wider paved frontage access on that side.

**Contraste**

LOCAL01 506 looks northwest and 507 looks southeast on the mapped axis. Both show asphalt and a light pedestrian strip on the same northeast side, right in 506 and left in 507.

**Decisión de modelado**

Model the visible wall-side walking strip and its change from grass buffer to paved access. End where the edge disappears. Check the side-street curb transition and strip width before connecting it.

- local01:506 · [Mapillary 359398920201475](https://www.mapillary.com/app/?pKey=359398920201475) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.105676, -79.333398 · 27.8 m
- local01:507 · [Mapillary 1584292692324529](https://www.mapillary.com/app/?pKey=1584292692324529) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.106081, -79.333749 · 31.3 m

~~~sh
python3 field.py feature w620953318
~~~

## Calle Paseo Tocumen Oeste · w387391654 · LOCAL01

[w387391654](https://www.openstreetmap.org/way/387391654) · 9.091097, -79.353632 · **limited**

**Observación**

LOCAL01 508 shows a curb and grass with trees opposite the commercial frontage. LOCAL01 509 shows a curved curb around a planted edge, with the mapped footpath connection obscured.

**Contraste**

LOCAL01 508 follows the northeast road axis beside commercial frontage. LOCAL01 509 looks across a planted edge, with vegetation blocking the southwest approach. The different capture years leave continuity unclear.

**Decisión de modelado**

Retain the tagged concrete and place a short planted curb edge on the visible approach in 508. Hold the crossing and island extent until a clear southwest-facing view locates the footpath tie-in.

- local01:508 · [Mapillary 1833283164131977](https://www.mapillary.com/app/?pKey=1833283164131977) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.091000, -79.353815 · 22.8 m
- local01:509 · [Mapillary 852454990027316](https://www.mapillary.com/app/?pKey=852454990027316) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.091231, -79.353494 · 21.2 m

~~~sh
python3 field.py feature w387391654
~~~

## Calle Libertad · w620953263 · LOCAL01

[w620953263](https://www.openstreetmap.org/way/620953263) · 9.110214, -79.342988 · **limited**

**Observación**

LOCAL01 510 shows a bare shoulder by a gated setback. LOCAL01 511 shows a wider grass margin opening into the side street.

**Contraste**

LOCAL01 510 looks northwest on cracked asphalt. LOCAL01 511 looks southeast with a grassy corner on its left, consistent with the mapped northeast branch. The visible margins vary along the approach.

**Decisión de modelado**

Shape the grass corner and bare shoulder as separate edge treatments at the visible junction. Stop at the last clear shoulder. Verify crossing treatment and drainage before joining either edge beyond the corner.

- local01:510 · [Mapillary 7745135905519827](https://www.mapillary.com/app/?pKey=7745135905519827) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110089, -79.342920 · 15.7 m
- local01:511 · [Mapillary 1466947697222181](https://www.mapillary.com/app/?pKey=1466947697222181) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110445, -79.343194 · 34.2 m

~~~sh
python3 field.py feature w620953263
~~~

## Calle 5ta El Valle de Cerro Azul · w380123450 · LOCAL01

[w380123450](https://www.openstreetmap.org/way/380123450) · 9.123106, -79.366005 · **limited**

**Observación**

LOCAL01 512 shows a planted verge at the wall. LOCAL01 513 shows a shaded roadside edge with the roadway descending away in the view.

**Contraste**

LOCAL01 512 and 513 look northeast and southwest along the mapped diagonal. Both support the tagged asphalt and show a yellow center marking and pale edge lines on the visible reach.

**Decisión de modelado**

Add the visible center and edge markings, with verge planting kept outside the pavement. Stop markings where visibility ends. Check the southeast branch for marking continuity and verify grade against pinned terrain.

- local01:512 · [Mapillary 2495383357319293](https://www.mapillary.com/app/?pKey=2495383357319293) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123017, -79.366137 · 17.6 m
- local01:513 · [Mapillary 1084353172890255](https://www.mapillary.com/app/?pKey=1084353172890255) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123324, -79.365841 · 30.1 m

~~~sh
python3 field.py feature w380123450
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
