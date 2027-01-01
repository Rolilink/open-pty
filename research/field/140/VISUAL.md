[Bella Vista](README.md) · [#140](https://github.com/Rolilink/open-pty/issues/140)

# Bella Vista · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle Uruguay · n13086111243 · CENTRO01

[n13086111243](https://www.openstreetmap.org/node/13086111243) · 8.979074, -79.525879 · **hold**

**Observación**

OSM v3 records Calle Uruguay as a MiBus platform with bench=yes and shelter=yes near one-way Avenida Nicanor de Obarrio w1257581789 v5, tagged sidewalk=both. January 2024 frames 12–14 show roadside businesses and vehicle entrances. The stop furniture and its position relative to the curb remain unverified.

**Contraste**

Frame 14 shows a fuel forecourt canopy. The commercial driveways in frames 12–13 do not identify the boarding edge of C1409-1.

**Decisión de modelado**

Retain the platform tags. Check walking continuity past driveway cuts on the mapped stop side. Hold shelter shape, bench position and accessible boarding until a view links the marker, waiting space and curb.

- centro01:12 · [Mapillary 1204536530709473](https://www.mapillary.com/app/?pKey=1204536530709473) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.979189, -79.525823 · 14.1 m
- centro01:13 · [Mapillary 425591273656647](https://www.mapillary.com/app/?pKey=425591273656647) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.979150, -79.526000 · 15.8 m
- centro01:14 · [Mapillary 284066094692082](https://www.mapillary.com/app/?pKey=284066094692082) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.979039, -79.526027 · 16.7 m

~~~sh
python3 field.py feature n13086111243
~~~

## Avenida Martín Sosa · w29426333 · CENTRO01

[w29426333](https://www.openstreetmap.org/way/29426333) · 8.978284, -79.536750 · **limited**

**Observación**

OSM v13 maps a two-way secondary bridge at layer 1 with foot=no. Frame 15 from June 2026 and frame 16 from January 2024 show opposing roadway views with barriers. January 2024 frame 17 shows a rail above a slab edge, an opening and lower pavement. The lower alignment remains unresolved.

**Contraste**

Frame 17 shows pavement beside a dark opening. It cannot identify which nearby ramp, if any, continues through it.

**Decisión de modelado**

Trace both bridge ends and compare w148286760 and w148286753 against the opening before assigning a lower road. Keep steps w1293513197 independent and exclude pedestrian routing on the deck. Hold support layout, approach slopes and clearance. The 12.2–29.6 m sample range describes estimated terrain.

- centro01:15 · [Mapillary 1009546818198956](https://www.mapillary.com/app/?pKey=1009546818198956) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978305, -79.536855 · 11.7 m
- centro01:16 · [Mapillary 1664425177426989](https://www.mapillary.com/app/?pKey=1664425177426989) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978254, -79.536641 · 12.5 m
- centro01:17 · [Mapillary 442178048508577](https://www.mapillary.com/app/?pKey=442178048508577) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978453, -79.536769 · 18.9 m

~~~sh
python3 field.py feature w29426333
~~~

## BICSA · w387006639 · CENTRO01

[w387006639](https://www.openstreetmap.org/way/387006639) · 8.976139, -79.522453 · **limited**

**Observación**

OSM v5 records BICSA as a 68-level office building. January 2024 frames 18–19 show pale vertical strips, reflective glazing and overlapping lower volumes partly obscured by palms. Frame 20 shows a slim framed tower beside stepped shafts and an elevated crossing at right. The podium boundary and crossing identity remain uncertain.

**Contraste**

Frame 20 shows a red-railed elevated crossing. Nearby w300746727 v2 is tagged highway=footway, bridge=yes and layer=1, so a roadway viaduct label is premature.

**Decisión de modelado**

Separate YOO w387006638 before checking BICSA pier returns and glazing recesses in oblique and close views. Trace the footbridge independently of surface crossing n9139054207. Hold crown geometry, parking ownership, passage access and landing grades.

- centro01:18 · [Mapillary 7494687367235235](https://www.mapillary.com/app/?pKey=7494687367235235) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.975731, -79.521604 · 103.7 m
- centro01:19 · [Mapillary 1146811079924682](https://www.mapillary.com/app/?pKey=1146811079924682) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.975230, -79.522964 · 115.2 m
- centro01:20 · [Mapillary 1670645807006765](https://www.mapillary.com/app/?pKey=1670645807006765) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.974949, -79.522190 · 134.7 m

~~~sh
python3 field.py feature w387006639
~~~

## Soho Mall & Plaza · w521926466 · CENTRO01

[w521926466](https://www.openstreetmap.org/way/521926466) · 8.983831, -79.519704 · **limited**

**Observación**

OSM v4 records Soho Mall & Plaza without a level count. From the southeast, frame 9 shows glazing, a projecting canopy and planting above traffic. From the west, frame 10 shows a dark projection beneath a glazed shaft and a fenced lot. From the east, frame 11 shows a pale wall partly hidden by a tree and fence. The three faces remain unmatched at the corners.

**Contraste**

The bus in June 2026 frame 9 hides the threshold. The two January 2024 side views cannot establish a continuous podium or permanent fencing there.

**Decisión de modelado**

Keep the mall outline. Match corner returns before testing canopy depth and recessed glazing in oblique and close views. Hold shaft ownership, fence permanence, entrances, roofline and passage access.

- centro01:9 · [Mapillary 1679026520136372](https://www.mapillary.com/app/?pKey=1679026520136372) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.982698, -79.519001 · 147.2 m
- centro01:10 · [Mapillary 351659440867698](https://www.mapillary.com/app/?pKey=351659440867698) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.984136, -79.520858 · 131.4 m
- centro01:11 · [Mapillary 1598309590949984](https://www.mapillary.com/app/?pKey=1598309590949984) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.983708, -79.518615 · 120.5 m

~~~sh
python3 field.py feature w521926466
~~~

## Calle Elida Diez · w380094510 · CURB01

[w380094510](https://www.openstreetmap.org/way/380094510) · 8.996307, -79.524037 · **limited**

**Observación**

CURB01 frame 60 shows alternating hard driveway aprons, recessed gate lines, porch shade and a tree along a grass edge. CURB01 frame 61 shows a longer grass verge on one side and more exposed paved gates on the other. Both support mixed frontage within the sampled concrete reach with overhead utilities in context.

**Contraste**

Both frames are from January 6, 2024. CURB01 frame 60 approaches from the northeast and CURB01 frame 61 from the southwest, consistent with opposing views along the mapped residential line. Concrete joints fit the surface tag. The green path branching southeast near the station is a mapped line whose entrance is unconfirmed in either view.

**Decisión de modelado**

Use continuous concrete carriageway and vary grass strips, driveway breaks and ordinary gate setbacks only along visible frontages. Check the southeast path mouth and driveway lips at walking height before placing curb ramps or extending the verge pattern.

- curb01:60 · [Mapillary 1103186980763910](https://www.mapillary.com/app/?pKey=1103186980763910) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.996409, -79.523979 · 12.9 m
- curb01:61 · [Mapillary 1135378431015083](https://www.mapillary.com/app/?pKey=1135378431015083) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.996189, -79.524210 · 23.1 m

~~~sh
python3 field.py feature w380094510
~~~

## Avenida Central España · w383662605 · CURB01

[w383662605](https://www.openstreetmap.org/way/383662605) · 8.980095, -79.528720 · **limited**

**Observación**

CURB01 frame 62 shows the tree and raised edge in profile along the road. CURB01 frame 63 shows a narrow planted strip and paved institutional frontage face-on, partly shaded. The two angles support a local curb and planted strip. Nearby mapped crossings, steps and the MEF stop remain separate features whose exact connections are unconfirmed.

**Contraste**

CURB01 frame 62 from January 6, 2024 follows the avenue toward the northeast beside a raised edge and trees. CURB01 frame 63 from January 7 is positioned northeast of the station but looks across the lanes toward the institution, making its station bearing an unreliable viewing heading. The canopy and blue-trimmed frontage support the vicinity match. OSM has a four-lane one-way asphalt road and nearby subway alignments tagged as tunnels.

**Decisión de modelado**

Keep the avenue surface and underground rail separate. Use the planted strip only where matched to the frontage. Walk both curb lines past the institution and the stop to verify edges, stairs, crossing ramps and any shelter.

- curb01:62 · [Mapillary 2245424699127641](https://www.mapillary.com/app/?pKey=2245424699127641) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.980015, -79.528837 · 15.6 m
- curb01:63 · [Mapillary 3322483324717282](https://www.mapillary.com/app/?pKey=3322483324717282) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.980172, -79.528635 · 12.6 m

~~~sh
python3 field.py feature w383662605
~~~

## Avenida Simón Bolívar · w619843368 · CURB01

[w619843368](https://www.openstreetmap.org/way/619843368) · 8.984055, -79.535446 · **limited**

**Observación**

CURB01 frame 64 shows a grass divider toward the opposite carriageway and the shelter beyond a paved strip. CURB01 frame 65 shows the grass divider on the other side of the view and exposes more of the roofed waiting edge. The pair supports a sheltered roadside edge at this stop cluster while leaving the exact service-way and boarding boundary unclear.

**Contraste**

CURB01 frame 64 from January 6, 2024 approaches the station from the northeast with the long shelter on the left. CURB01 frame 65 from January 7 approaches from the southwest with a matching shelter profile on the right and the footbridge ahead. The side swap fits a common roadside corridor viewed from opposing carriageways. OSM tags the target as three-lane one-way primary and separately maps a bus platform, service way, footbridge and steps.

**Decisión de modelado**

Keep the grass median, stop platform, service way and footbridge separate at this station. Use shelter shade only at the matched platform. Check from both ends of the stop at pedestrian height for curb breaks, boarding edge, stair landing and route between them.

- curb01:64 · [Mapillary 1417626592291165](https://www.mapillary.com/app/?pKey=1417626592291165) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.984132, -79.535351 · 13.5 m
- curb01:65 · [Mapillary 455914120259258](https://www.mapillary.com/app/?pKey=455914120259258) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.983992, -79.535538 · 12.2 m

~~~sh
python3 field.py feature w619843368
~~~

## Vía Argentina · n5213877058 · EDGE01

[n5213877058](https://www.openstreetmap.org/node/5213877058) · 8.988833, -79.522640 · **hold**

**Observación**

On 2024-01-06, EDGE01 82 shows storefronts and a curbside panel. EDGE01 83 shows blue-green enclosures along Avenida Central España. Traffic and oblique views obscure the thresholds. OSM v4 locates the Vía Argentina subway station. The older Line 1 CSV point is 65.0 m horizontally from that node and cannot locate an entrance.

**Contraste**

CENTRO01 12–14 concern the Calle Uruguay bus stop. At Vía Argentina, EDGE01 82 and EDGE01 83 show glazed structures from opposite sides of the station node. Neither clearly shows a station name or descent.

**Decisión de modelado**

Preserve the station position and surface road w1423785806 above the separate layer -2 tunnels w1434142020 and w346387795. Hold entrance geometry until sidewalk views link a Metro sign to stairs or a lift on each candidate side.

- edge01:82 · [Mapillary 1128205828468055](https://www.mapillary.com/app/?pKey=1128205828468055) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.989033, -79.522519 · 25.8 m
- edge01:83 · [Mapillary 1877885959391445](https://www.mapillary.com/app/?pKey=1877885959391445) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.988679, -79.522712 · 18.7 m

~~~sh
python3 field.py feature n5213877058
~~~

## Avenida Argentina · w179823480 · LOCAL01

[w179823480](https://www.openstreetmap.org/way/179823480) · 8.988952, -79.527666 · **limited**

**Observación**

LOCAL01 78 shows a bollard edge and colored paving beside grass. LOCAL01 79 shows a curb against a planted strip. The function of the colored bands is unconfirmed.

**Contraste**

LOCAL01 78 west-southwest and 79 east-southeast show similar frontage and planted separation, with grass on the right in both views. Opposing crops can show different sides of the separator. The one-way asphalt tag alone cannot assign the colored paving in 78.

**Decisión de modelado**

Represent grass, curb and the visible bollard edge near the sample. Stop at the side-street opening and verify which carriageway the bands border, their pedestrian or bicycle use and the crossing connection.

- local01:78 · [Mapillary 1212038576632314](https://www.mapillary.com/app/?pKey=1212038576632314) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.989018, -79.527489 · 20.7 m
- local01:79 · [Mapillary 477019138174440](https://www.mapillary.com/app/?pKey=477019138174440) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.988996, -79.527845 · 20.3 m

~~~sh
python3 field.py feature w179823480
~~~

## Avenida Ricardo Arango · w37959059 · LOCAL01

[w37959059](https://www.openstreetmap.org/way/37959059) · 8.985654, -79.517770 · **limited**

**Observación**

LOCAL01 80 shows a paved corner access and canopy. LOCAL01 81 shows a grass setback at a wall beneath utility lines.

**Contraste**

LOCAL01 80 southwest and 81 northeast broadly follow the orange asphalt axis. The corner apron in 80 and long wall in 81 show different edge conditions. The fixed frame and tree cover leave the corner seam uncertain.

**Decisión de modelado**

Show the paved access only at the visible opening and the grass setback along the visible wall. Stop at the junction and verify footway continuity, driveway crossfall and drainage before shaping the seam.

- local01:80 · [Mapillary 359963580176613](https://www.mapillary.com/app/?pKey=359963580176613) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.985748, -79.517580 · 23.3 m
- local01:81 · [Mapillary 1150314652600047](https://www.mapillary.com/app/?pKey=1150314652600047) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.985585, -79.517880 · 14.3 m

~~~sh
python3 field.py feature w37959059
~~~

## Calle José Batalia · w385901063 · LOCAL01

[w385901063](https://www.openstreetmap.org/way/385901063) · 8.998025, -79.526035 · **hold**

**Observación**

Treat the islands in LOCAL01 82 and 83 as junction context. Their curb returns and current configuration on the selected way are unconfirmed.

**Contraste**

LOCAL01 82 eastward mainly follows the larger carriageway, with an island off to the right. LOCAL01 83 southeast shows a closer curb return. The rays approach from different arms, and the 2026 and 2024 views do not securely place either return on the short orange one-way connector.

**Decisión de modelado**

Keep the pinned connector axis and defer island and crossing geometry. Verify both connector endpoints with a view along the short way that includes the curb nose and downstream tie-in.

- local01:82 · [Mapillary 2539783359811062](https://www.mapillary.com/app/?pKey=2539783359811062) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.997983, -79.526243 · 23.3 m
- local01:83 · [Mapillary 1942340152866949](https://www.mapillary.com/app/?pKey=1942340152866949) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998205, -79.526134 · 22.7 m

~~~sh
python3 field.py feature w385901063
~~~

## Calle Ricardo Miró · w557066893 · LOCAL01

[w557066893](https://www.openstreetmap.org/way/557066893) · 8.994577, -79.523841 · **limited**

**Observación**

LOCAL01 84 and 85 support a concrete carriageway and a shaded park-side walk behind a grass verge and curb.

**Contraste**

LOCAL01 84 east-southeast puts the mapped park on the left and 85 west puts it on the right, with the boundary wall opposite in both. The jointed pavement looks consistent with tagged concrete. Parked vehicles obscure parts of the tagged sidewalk edges.

**Decisión de modelado**

Use jointed concrete on the visible reach and keep the park walk behind the verge. Stop at the corner returns and verify the wall-side walk and park entrance ramps at ground level.

- local01:84 · [Mapillary 1393187634673119](https://www.mapillary.com/app/?pKey=1393187634673119) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.994697, -79.524030 · 24.7 m
- local01:85 · [Mapillary 467123275758040](https://www.mapillary.com/app/?pKey=467123275758040) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.994531, -79.523607 · 26.3 m

~~~sh
python3 field.py feature w557066893
~~~

## Avenida Central España · w619827524 · LOCAL01

[w619827524](https://www.openstreetmap.org/way/619827524) · 8.978759, -79.531138 · **limited**

**Observación**

LOCAL01 86 shows a paved nose followed by planting. LOCAL01 87 supports the curb beside the shaded divider. The purple alignment supplies no visible crossing detail here.

**Contraste**

LOCAL01 86 southwest shows the rounded end of a planted divider on the left. The more oblique LOCAL01 87 east-southeast shows the planted edge on the right near a fork. Both fit the orange corridor, but the views cannot allocate all four tagged lanes through the split.

**Decisión de modelado**

Model the rounded curb nose and paved-to-planted transition where visible. Stop before the fork merges with adjacent approaches and verify lane allocation and any walkway connection at the nose.

- local01:86 · [Mapillary 1449024226029604](https://www.mapillary.com/app/?pKey=1449024226029604) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978888, -79.531063 · 16.5 m
- local01:87 · [Mapillary 1102486241055254](https://www.mapillary.com/app/?pKey=1102486241055254) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978814, -79.531269 · 15.7 m

~~~sh
python3 field.py feature w619827524
~~~

## Avenida Samuel Lewis · w37959103 · LOCAL01

[w37959103](https://www.openstreetmap.org/way/37959103) · 8.983818, -79.525945 · **limited**

**Observación**

LOCAL01 88 shows a yellow curb and blue paving around the tree-shaded corner. LOCAL01 89 helps locate the corner but leaves the far sidewalk edge obscured.

**Contraste**

LOCAL01 88 looks east from the west approach and 89 looks south from the north approach. The large tree and pale corner frontage plausibly tie the views to the orange bend. The wide foreground lanes may belong to the junction approaches rather than the tagged two-lane leg.

**Decisión de modelado**

Keep the tree and colored corner paving outside the visible travel path. Stop at the corner return and verify which curb belongs to Samuel Lewis and whether the blue strip connects to a crossing or bicycle facility.

- local01:88 · [Mapillary 3692328441085622](https://www.mapillary.com/app/?pKey=3692328441085622) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.983776, -79.526139 · 21.8 m
- local01:89 · [Mapillary 463893596291945](https://www.mapillary.com/app/?pKey=463893596291945) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.983980, -79.525994 · 18.7 m

~~~sh
python3 field.py feature w37959103
~~~

## Calle Aquilino de La Guardia · w380236768 · LOCAL01

[w380236768](https://www.openstreetmap.org/way/380236768) · 8.977730, -79.522935 · **limited**

**Observación**

LOCAL01 90 and 91 show a double yellow centerline, curbside vehicles and planted setbacks at parts of the frontage.

**Contraste**

LOCAL01 90 northwest and 91 southeast align along the orange way. Double yellow lines support two-way separation, but parked vehicles and perspective leave the allocation of the four tagged lanes unclear.

**Decisión de modelado**

Carry the centerline through the visible block and keep setback planting behind the curb. Stop markings at the side-street mouth until travel lanes, parking and garage curb cuts can be checked from the junction.

- local01:90 · [Mapillary 1500958280856059](https://www.mapillary.com/app/?pKey=1500958280856059) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977532, -79.522820 · 25.3 m
- local01:91 · [Mapillary 412167818311189](https://www.mapillary.com/app/?pKey=412167818311189) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977865, -79.523042 · 19.0 m

~~~sh
python3 field.py feature w380236768
~~~

## Avenida 3 A Sur · w41118412 · LOCAL01

[w41118412](https://www.openstreetmap.org/way/41118412) · 8.982102, -79.524282 · **limited**

**Observación**

LOCAL01 92 shows a yellow curb and walk against the arched frontage. LOCAL01 93 shows the canopy and paved forecourt at that edge.

**Contraste**

LOCAL01 92 east-northeast and 93 west put the arched frontage and red canopy on opposite sides of the view, consistent with a reverse look along the short orange asphalt way. The canopy and oblique curb views partly hide the tagged sidewalk transition.

**Decisión de modelado**

Build the curb and walk along the visible frontage and preserve the opening under the canopy. Stop at the forecourt tie-in and verify the driveway break, pedestrian grade and crossing before joining the corners.

- local01:92 · [Mapillary 1010664617383968](https://www.mapillary.com/app/?pKey=1010664617383968) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.982000, -79.524475 · 24.0 m
- local01:93 · [Mapillary 1639599813242595](https://www.mapillary.com/app/?pKey=1639599813242595) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.982114, -79.524113 · 18.7 m

~~~sh
python3 field.py feature w41118412
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
