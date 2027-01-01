[Pacora](README.md) · [#159](https://github.com/Rolilink/open-pty/issues/159)

# Pacora · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle 3era · w1360885004 · CURB01

[w1360885004](https://www.openstreetmap.org/way/1360885004) · 9.084884, -79.289660 · **limited**

**Observación**

At this station, CURB01 frame 174 supports a north-side open drain and CURB01 frame 175 supports short south-side paved frontage sections beside light masonry and shaded entrances. Both show a painted road edge. The paved pieces establish no continuous sidewalk.

**Contraste**

Both views are from September 2018. CURB01 frame 174 looks roughly west along the OSM v1 residential axis, with an open grassy drain on the right beside the mapped open frontage. CURB01 frame 175 looks roughly east, putting the opposite frontage on the right, where patchy paved access, a fence and a shaded porch replace the open verge. The opposing directions and frontage swap fit the diagram. The residential tag establishes the route and leaves edge details unspecified.

**Decisión de modelado**

Retain the centerline and use the dated edge cues only along the visible patches. Check both sides from the adjoining corners for current drain crossings, driveway steps, curb breaks and the link to the mapped stop.

- curb01:174 · [Mapillary 2816300165299986](https://www.mapillary.com/app/?pKey=2816300165299986) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-09-04 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084866, -79.289545 · 12.8 m
- curb01:175 · [Mapillary 1982242025273963](https://www.mapillary.com/app/?pKey=1982242025273963) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-09-04 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084903, -79.289801 · 15.6 m

~~~sh
python3 field.py feature w1360885004
~~~

## Avenida B · w1172360430 · CURB01

[w1172360430](https://www.openstreetmap.org/way/1172360430) · 9.098235, -79.297360 · **limited**

**Observación**

CURB01 frame 176 shows separated highway pavement and a partial landing. CURB01 frame 177 confirms an elevated pedestrian deck and stair approach, consistent with the separate OSM layer-one footway and steps. The frames leave the connector curb, crossing markings and stop shade unresolved.

**Contraste**

Both views are from January 2024. CURB01 frame 176 looks across the divided highway toward the north frontage, with the footbridge end to the left, consistent with the span lying west of the target. CURB01 frame 177 looks obliquely along the highway from the southwest approach and shows the deck overhead and stairs to the left. The bridge is the common anchor. Traffic lanes, the deck and the oblique view obscure the exact join to the OSM v4 one-way residential connector.

**Decisión de modelado**

Keep Avenida B, the highway carriageways, mapped crossings and elevated footway on their own tagged alignments and levels. Check the connector from its north approach and from each landing for sidewalk continuity, ramp gaps, stop cover and the road-to-deck relationship. Use a site-specific bridge review.

- curb01:176 · [Mapillary 1589015591871033](https://www.mapillary.com/app/?pKey=1589015591871033) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098024, -79.297300 · 24.2 m
- curb01:177 · [Mapillary 4393151880910961](https://www.mapillary.com/app/?pKey=4393151880910961) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098049, -79.297639 · 36.9 m

~~~sh
python3 field.py feature w1172360430
~~~

##  · w1257548169 · CURB01

[w1257548169](https://www.openstreetmap.org/way/1257548169) · 9.127009, -79.292987 · **hold**

**Observación**

CURB01 frames 178 and 179 support planted separation and changing roadside grades in the vicinity. The exact station side, curb returns and connection to the mapped paths remain open.

**Contraste**

Both views are from January 2024. CURB01 frame 178 shows a long descending paved run with a tree in the planted divider on the left. CURB01 frame 179 shows a curving paved approach with a grassy divider left and a bank right. Each has overhead utilities, but the diagram places the cameras on or near different sides of the OSM v1 one-way pair. Neither view clearly ties the divider ends or the eastern junction to the selected southern line.

**Decisión de modelado**

Keep the two OSM one-way alignments and separately mapped paths. Check the eastern junction and take a longitudinal view on each carriageway before assigning the bank, verge or curb to either line.

- curb01:178 · [Mapillary 388850097078996](https://www.mapillary.com/app/?pKey=388850097078996) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.127074, -79.292888 · 13.1 m
- curb01:179 · [Mapillary 760416112875182](https://www.mapillary.com/app/?pKey=760416112875182) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.127014, -79.293101 · 12.5 m

~~~sh
python3 field.py feature w1257548169
~~~

## Parque Industrial De Las Americas · w1295026921 · EAST01

[w1295026921](https://www.openstreetmap.org/way/1295026921) · 9.089429, -79.309907 · **hold**

**Observación**

OSM v2 maps industrial land use. Nearby service way w621238052 is tagged one-way. The panel has no matched view of the industrial edge.

**Contraste**

OSM v2 landuse=industrial and w621238052 v10 oneway=yes support the draft. The service way's proximity leaves gate location unresolved.

**Decisión de modelado**

Preserve the area and mapped travel direction. Check shared access nodes before assigning an entrance. Hold sheds, loading bays, fences and setbacks.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1295026921
~~~

## Centro Comercial Pacora · w548772408 · EAST01

[w548772408](https://www.openstreetmap.org/way/548772408) · 9.099904, -79.285480 · **hold**

**Observación**

OSM v3 maps named retail land use. Service way w1058708097 is nearby. The panel has no matched frontage.

**Contraste**

OSM v3 landuse=retail establishes the site extent. The nearby highway=service way w1058708097 alone cannot identify an entrance.

**Decisión de modelado**

Retain the retail area and service line separately. Check pedestrian links across w1172360444 and w1172360445 before adding access. Hold building outlines, frontage depth and heights.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w548772408
~~~

## Carretera José Múñoz Meneses · w1172360379 · EAST01

[w1172360379](https://www.openstreetmap.org/way/1172360379) · 9.108085, -79.301268 · **limited**

**Observación**

OSM v2 maps a two-way, two-lane asphalt road bridge on layer 1 with sidewalk:right=separate. A separate layer-1 footway bridge is mapped as w1482390942. In January 2024, frame 48 shows low road walls and a pipe alongside a green member. Side views 49–50 show roadside barriers and vegetation that obscure the bank connections.

**Contraste**

Frame 48 shows a green side member and frame 50 shows a pipe behind a guardrail. Neither establishes which structure carries w1482390942.

**Decisión de modelado**

Trace both mapped ways to their own endpoints over the channel. Hold the pipe attachment, walkway support, bank profiles and deck clearance pending side and landing views.

- east01:48 · [Mapillary 790446116229522](https://www.mapillary.com/app/?pKey=790446116229522) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.108107, -79.301484 · 23.9 m
- east01:49 · [Mapillary 240091062520102](https://www.mapillary.com/app/?pKey=240091062520102) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.108059, -79.301069 · 22.1 m
- east01:50 · [Mapillary 410422595152894](https://www.mapillary.com/app/?pKey=410422595152894) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.108145, -79.301081 · 21.6 m

~~~sh
python3 field.py feature w1172360379
~~~

## San Juan-I · n10892869920 · EAST01

[n10892869920](https://www.openstreetmap.org/node/10892869920) · 9.098643, -79.303319 · **limited**

**Observación**

OSM v2 maps a bus platform. Frame 51 shows a low median and grassy verge. Frame 52 shows an elevated pedestrian span. Frame 53 shows a road-edge building in 2023. The 2024 views leave the boarding edge unclear.

**Contraste**

Frame 52 agrees with the layer-1 footway w1172360415. The building in 2023 frame 53 and the opposite-verge view in 2024 frame 51 do not identify a shelter for San Juan-I.

**Decisión de modelado**

Keep the north-side platform distinct from n10892869921. Trace steps w1172360416 and w1172360417 separately from crossing n10892869930. Hold curb joins, step-free access and shelter geometry.

- east01:51 · [Mapillary 3683465025207360](https://www.mapillary.com/app/?pKey=3683465025207360) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098442, -79.303232 · 24.2 m
- east01:52 · [Mapillary 924540339625234](https://www.mapillary.com/app/?pKey=924540339625234) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098464, -79.303547 · 31.9 m
- east01:53 · [Mapillary 139264152332389](https://www.mapillary.com/app/?pKey=139264152332389) · [JacobMendoza](https://www.mapillary.com/app/user/JacobMendoza) · 2023-01-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098596, -79.303127 · 21.7 m

~~~sh
python3 field.py feature n10892869920
~~~

## Centro Comercial Pacora · w548772408 · EDGE01

[w548772408](https://www.openstreetmap.org/way/548772408) · 9.098521, -79.285777 · **hold**

**Observación**

OSM v3 maps retail land. On 2024-01-08, poles and traffic partly obscure EDGE01 71–72. EDGE01 73 shows grass beside a surface drive leading toward a stepped orange parapet and shaded bays. The building match and pedestrian route remain unresolved.

**Contraste**

EDGE01 71–72 place the orange frontage across the divided road. EDGE01 73 shows a paved approach near the south edge, but no readable site name or confirmed tie to the earlier service way w1058708097.

**Decisión de modelado**

Keep the parcel and roads separate. Check w1058708096 at the edge against w1058708097 farther north. Seek a signed second angle and continuous curb views across the trunk links before modeling the building or a walking route.

- edge01:71 · [Mapillary 703073288526556](https://www.mapillary.com/app/?pKey=703073288526556) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098353, -79.285635 · 24.3 m
- edge01:72 · [Mapillary 1759888614508981](https://www.mapillary.com/app/?pKey=1759888614508981) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098272, -79.285956 · 33.8 m
- edge01:73 · [Mapillary 1137158304193470](https://www.mapillary.com/app/?pKey=1137158304193470) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098566, -79.285581 · 22.1 m

~~~sh
python3 field.py feature w548772408
~~~

## Parque Industrial De Las Americas · w1295026921 · EDGE01

[w1295026921](https://www.openstreetmap.org/way/1295026921) · 9.098243, -79.309944 · **limited**

**Observación**

OSM v2 maps industrial land. On 2024-01-08, EDGE01 74–75 show a blue park sign spanning a surface drive beside a curbed island with palms and poles. Foliage and a truck obscure the far side. EDGE01 76 shows the roadside obliquely on 2025-02-18 and cannot locate a gate.

**Contraste**

EDGE01 75 identifies the park by name, filling the EAST01 frontage gap. The earlier access caution stands. One-way w621238052 lies farther south than the frontage way w613052411.

**Decisión de modelado**

Retain both mapped one-way roads. Keep the sign above the drive without adding a deck. Seek a face-on view past the island and check shared nodes before placing a gate or connecting paths. Public access remains unverified.

- edge01:74 · [Mapillary 1827439791032735](https://www.mapillary.com/app/?pKey=1827439791032735) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098924, -79.310015 · 75.7 m
- edge01:75 · [Mapillary 1418872638823104](https://www.mapillary.com/app/?pKey=1418872638823104) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098900, -79.309709 · 77.2 m
- edge01:76 · [Mapillary 1663525767572022](https://www.mapillary.com/app/?pKey=1663525767572022) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-18 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098980, -79.310429 · 97.4 m

~~~sh
python3 field.py feature w1295026921
~~~

##  · w620929046 · LOCAL01

[w620929046](https://www.openstreetmap.org/way/620929046) · 9.109204, -79.321424 · **limited**

**Observación**

LOCAL01 514 shows grassy margins around the rough traveled strip. LOCAL01 515 appears to show a small access slab over a roadside depression, with its position along the target uncertain.

**Contraste**

LOCAL01 514 looks down a rough, earth-toned approach on the mapped southbound axis. LOCAL01 515 is side-on at a hedge and gate and cannot confirm surface continuity. OSM gives no surface tag.

**Decisión de modelado**

Limit rough surface treatment to the approach visible in 514. Hold the slab location and drainage alignment pending a view along the west-side junction and the gated edge.

- local01:514 · [Mapillary 774878493153054](https://www.mapillary.com/app/?pKey=774878493153054) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109408, -79.321443 · 22.7 m
- local01:515 · [Mapillary 937600043682921](https://www.mapillary.com/app/?pKey=937600043682921) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.108909, -79.321367 · 33.2 m

~~~sh
python3 field.py feature w620929046
~~~

##  · w388779850 · LOCAL01

[w388779850](https://www.openstreetmap.org/way/388779850) · 9.107572, -79.325014 · **hold**

**Observación**

LOCAL01 516–517 do not establish whether either opening belongs to the connector tagged asphalt.

**Contraste**

LOCAL01 516 faces a hedge and driveway opening. LOCAL01 517 shows a narrow paved-looking opening partly screened by shrubs. Neither clearly follows the short mapped connector between both junctions.

**Decisión de modelado**

Keep the pinned connector geometry. Hold any driveway, hedge or pavement detail until an axial view ties one opening to the northeast or southwest junction.

- local01:516 · [Mapillary 4283459418353512](https://www.mapillary.com/app/?pKey=4283459418353512) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.107796, -79.324839 · 31.4 m
- local01:517 · [Mapillary 753258102025087](https://www.mapillary.com/app/?pKey=753258102025087) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.107406, -79.325074 · 19.5 m

~~~sh
python3 field.py feature w388779850
~~~

## Avenida E · w192701889 · LOCAL01

[w192701889](https://www.openstreetmap.org/way/192701889) · 9.082859, -79.289712 · **limited**

**Observación**

LOCAL01 518 shows a yellow centerline and planted wall-side verge. LOCAL01 519 shows a broad paved opening on the opposite side near the mapped east branch.

**Contraste**

LOCAL01 518 looks south with the white wall on the right. LOCAL01 519 looks north with a similar wall on the left, supporting the west-side alignment. The 2025 center marking is visible in 518 and unclear in the 2018 view.

**Decisión de modelado**

Use the latest visible center marking on the clear approach and keep the east branch mouth open. Stop markings at the visible limit. Verify present markings across the junction and the pedestrian route around the corner.

- local01:518 · [Mapillary 1377642136984300](https://www.mapillary.com/app/?pKey=1377642136984300) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-18 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083098, -79.289659 · 27.0 m
- local01:519 · [Mapillary 304032357958208](https://www.mapillary.com/app/?pKey=304032357958208) · [maxbernal](https://www.mapillary.com/app/user/maxbernal) · 2018-08-01 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082651, -79.289717 · 23.0 m

~~~sh
python3 field.py feature w192701889
~~~

##  · w620917559 · LOCAL01

[w620917559](https://www.openstreetmap.org/way/620917559) · 9.111586, -79.317128 · **limited**

**Observación**

LOCAL01 520 shows a low retaining edge on the east side and a sloping frontage opposite. LOCAL01 521 shows rough patches at the junction on the way tagged asphalt.

**Contraste**

LOCAL01 520 looks south between parallel road edges. LOCAL01 521 is consistent with the northbound approach at the south junction, though patching and shadow obscure the pavement edge and curb.

**Decisión de modelado**

Keep the carriageway on the pinned grade and show separate raised frontage edges only where visible in 520. Hold the curb and any crossing treatment at the south junction until the approaches can be seen clearly.

- local01:520 · [Mapillary 399764551027079](https://www.mapillary.com/app/?pKey=399764551027079) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.111790, -79.317100 · 22.9 m
- local01:521 · [Mapillary 423237045553117](https://www.mapillary.com/app/?pKey=423237045553117) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.111373, -79.317156 · 23.7 m

~~~sh
python3 field.py feature w620917559
~~~

## Calle 7ma N · w365613561 · LOCAL01

[w365613561](https://www.openstreetmap.org/way/365613561) · 9.115735, -79.340764 · **limited**

**Observación**

LOCAL01 522 shows a grass-edged corner and puddles at the junction. LOCAL01 523 shows overhead lines crossing the opposite mouth.

**Contraste**

LOCAL01 522 looks north-northeast from the south junction and 523 looks back from the north junction. The wet paved link fits OSM v5 residential asphalt, with glare hiding parts of the edges.

**Decisión de modelado**

Use the tagged asphalt and shape the grass-edged return at the south mouth only. Check a dry edge-on view before placing a ramp or drain.

- local01:522 · [Mapillary 345617970230039](https://www.mapillary.com/app/?pKey=345617970230039) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.115472, -79.340852 · 30.6 m
- local01:523 · [Mapillary 168043021919397](https://www.mapillary.com/app/?pKey=168043021919397) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.115979, -79.340728 · 27.3 m

~~~sh
python3 field.py feature w365613561
~~~

## Avenida Primera · w388771267 · LOCAL01

[w388771267](https://www.openstreetmap.org/way/388771267) · 9.114521, -79.334704 · **limited**

**Observación**

LOCAL01 524 and 525 show low blue edging around grass. LOCAL01 525 shows a paved strip inside the curved street curb near a white entrance frame.

**Contraste**

LOCAL01 524 looks south and 525 is an oblique panorama aimed from the east. The rounded verge and blue edging fit the mapped opening between green blocks, but the views mainly show park corners along the OSM v3 asphalt street.

**Decisión de modelado**

Model the rounded park curb and short paved strip where visible. Verify the route through the entrance and across the road before adding a ramp, marked crossing or continuous path.

- local01:524 · [Mapillary 486051320754715](https://www.mapillary.com/app/?pKey=486051320754715) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.114716, -79.334745 · 22.0 m
- local01:525 · [Mapillary 1425809434810436](https://www.mapillary.com/app/?pKey=1425809434810436) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.114456, -79.334521 · 21.4 m

~~~sh
python3 field.py feature w388771267
~~~

## Santa Isabel · w389936379 · LOCAL01

[w389936379](https://www.openstreetmap.org/way/389936379) · 9.115603, -79.321099 · **limited**

**Observación**

LOCAL01 526 shows a curb and grassy setback. LOCAL01 527 shows a rounded curb returning around a corner lawn.

**Contraste**

LOCAL01 526 looks east along the street and 527 looks roughly west with a side-street corner in view. This fits the OSM v3 residential axis and side junctions. Surface material is untagged.

**Decisión de modelado**

Carry the visible curb around the photographed corner and leave the grass setback behind it. Verify the far corner and pavement material before extending that treatment.

- local01:526 · [Mapillary 933211297238226](https://www.mapillary.com/app/?pKey=933211297238226) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.115612, -79.321305 · 22.7 m
- local01:527 · [Mapillary 2777925969134990](https://www.mapillary.com/app/?pKey=2777925969134990) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.115564, -79.320812 · 31.8 m

~~~sh
python3 field.py feature w389936379
~~~

## Carretera José Múñoz Meneses · w620921998 · LOCAL01

[w620921998](https://www.openstreetmap.org/way/620921998) · 9.103898, -79.288680 · **hold**

**Observación**

LOCAL01 528 shows a break in the roadside edge at an entrance. LOCAL01 529 shows bare ground below trees, with its placement on the target uncertain.

**Contraste**

LOCAL01 528 looks obliquely across a paved junction beside a roofed entrance. LOCAL01 529 mainly shows a roadside verge. The pair leaves the edges of the sampled OSM v7 secondary asphalt reach and its two tagged lanes unresolved in view.

**Decisión de modelado**

Retain the pinned alignment and tagged surface. Hold entrance and verge geometry and lane markings until a longitudinal junction view identifies the target edges.

- local01:528 · [Mapillary 846231467532972](https://www.mapillary.com/app/?pKey=846231467532972) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103744, -79.288556 · 21.8 m
- local01:529 · [Mapillary 964005775512670](https://www.mapillary.com/app/?pKey=964005775512670) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103849, -79.288466 · 24.1 m

~~~sh
python3 field.py feature w620921998
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
