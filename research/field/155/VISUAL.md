[Don Bosco](README.md) · [#155](https://github.com/Rolilink/open-pty/issues/155)

# Don Bosco · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Cantabria · w387208563 · CURB01

[w387208563](https://www.openstreetmap.org/way/387208563) · 9.056332, -79.427135 · **limited**

**Observación**

At the station on Cantabria, CURB01 frames 150 and 151 support mostly solid wall fronts, intermittent tree shade and a narrow grass verge at the curb. The pair leaves paved walkway continuity and individual gate or curb cut locations unresolved.

**Contraste**

Both frames are from 2024-01-08. CURB01 frame 150 looks southeast with a long gray wall on the right and warm-toned wall panels on the left. CURB01 frame 151 looks northwest, with the wall colors swapping sides and the right curb and patchy verge clearer. The opposing wall sequence fits the diagonal OSM v7 residential line and nearby trees. The examples place the gate and dirt playground at separate mapped features and do not establish a public connection across either frontage.

**Decisión de modelado**

Keep wall fronts, verge and tree spacing specific to this reach. Preserve mapped service lines and the separate gate. Walk both curb lines through the nearest openings to check steps, driveway breaks and whether the verge contains a continuous paved path.

- curb01:150 · [Mapillary 1134518807880415](https://www.mapillary.com/app/?pKey=1134518807880415) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.056442, -79.427182 · 13.2 m
- curb01:151 · [Mapillary 1176883376635661](https://www.mapillary.com/app/?pKey=1176883376635661) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.056228, -79.427048 · 14.9 m

~~~sh
python3 field.py feature w387208563
~~~

## Avenida Tercera · w326924952 · CURB01

[w326924952](https://www.openstreetmap.org/way/326924952) · 9.062374, -79.421286 · **limited**

**Observación**

Use CURB01 frame 153 for the visible curved curb, verge and painted split at the merge. CURB01 frame 152 provides the station-side arterial context. Path links, exact marking endpoints and any cycle provision remain unresolved.

**Contraste**

CURB01 frame 152 (2026-01-14) shows a multilane approach toward the station connection with rail infrastructure to the left. It could be on the adjacent primary carriageway. CURB01 frame 153 (2024-01-05) looks roughly southwest, with elevated rail to the right and a curving lane edge, grass and walk beside a painted split. The rail reversal and split fit the plan, but the two images do not isolate the same pavement. OSM v7 tags Avenida Tercera as one-way tertiary and maps the three-lane Domingo Díaz primary, layer-2 rail, station entrance and steps separately.

**Decisión de modelado**

Maintain the tertiary curve and separate arterial, rail and pedestrian ways. Limit curb and verge detailing to the matched split. Check from the Tercera leg toward the merge and from the sidewalk toward the entrance before connecting any paths or assigning frontage to the tertiary way.

- curb01:152 · [Mapillary 25522388170764600](https://www.mapillary.com/app/?pKey=25522388170764600) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062365, -79.421408 · 13.5 m
- curb01:153 · [Mapillary 1158406372192364](https://www.mapillary.com/app/?pKey=1158406372192364) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062421, -79.421199 · 10.8 m

~~~sh
python3 field.py feature w326924952
~~~

## Verada W · w179996841 · CURB01

[w179996841](https://www.openstreetmap.org/way/179996841) · 9.040083, -79.409055 · **hold**

**Observación**

CURB01 frame 154 records a guardrail edge on the adjoining road. CURB01 frame 155 records a residential corner in the vicinity. Neither supports transferring a guardrail, corner curb, wall line or drain crossing to the Verada W sample.

**Contraste**

CURB01 frame 154 (2024-01-05) looks northward across a guardrail and vegetation from the wider road south of the sample. CURB01 frame 155 (2024-01-08) shows a walled residential corner with a grass verge, curb return and overhead wiring from the north. The diagram puts both cameras off the short southwest–northeast target. Neither view establishes the stub or its dead-end edge. OSM v2 tags a residential way and maps Avenida Quarta Manzana 11 and the drain w842455758 separately.

**Decisión de modelado**

Use only the tagged stub and separate drain alignment. Hold the curb, utilities, frontage and drainage interface at the stub. Take views from the junction into the stub and from its end back toward the junction, plus a side view tracing the drain and any physical separation.

- curb01:154 · [Mapillary 1171872237120454](https://www.mapillary.com/app/?pKey=1171872237120454) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039580, -79.409158 · 56.7 m
- curb01:155 · [Mapillary 1360862707891718](https://www.mapillary.com/app/?pKey=1360862707891718) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040676, -79.409061 · 65.6 m

~~~sh
python3 field.py feature w179996841
~~~

## Zona Uno Parque Industrial · w1288411941 · EAST01

[w1288411941](https://www.openstreetmap.org/way/1288411941) · 9.035537, -79.407299 · **hold**

**Observación**

Zona Uno is mapped as industrial land near one-way road w682095419 and mangrove wetland w225909465. Their proximity leaves gate access and the physical transition to the wetland unresolved.

**Contraste**

OSM v4 gives landuse=industrial and layer=1. With no matched frame, the 4.1–11.0 m display-grade range cannot establish a raised pad or its boundary.

**Decisión de modelado**

Retain the three mapped features separately. Hold pad levels, gates, buildings and changes to the wetland edge pending a verified access view and a terrain section.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1288411941
~~~

## Piquera Las Acacias · w1288411930 · EAST01

[w1288411930](https://www.openstreetmap.org/way/1288411930) · 9.057801, -79.432643 · **hold**

**Observación**

OSM v1 maps Piquera Las Acacias near service road w1256101487, one-way link w687669299 and layer 1 road bridge w81947017. Frame 19 shows piers and ground pavement. The 2024 and 2026 views do not establish which surface serves buses or how it changed.

**Contraste**

Frame 19 shows pavement under a viaduct. The barriers in frames 18 and 20 obscure the station side, so the three views cannot locate a boarding edge.

**Decisión de modelado**

Keep the service road, link and elevated roadway distinct. Hold the stopping surface, boarding edge and pedestrian connection until ground views trace the service approach into the station polygon.

- east01:18 · [Mapillary 725869620597485](https://www.mapillary.com/app/?pKey=725869620597485) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.057965, -79.432708 · 19.5 m
- east01:19 · [Mapillary 1488522778687103](https://www.mapillary.com/app/?pKey=1488522778687103) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.058048, -79.432453 · 34.4 m
- east01:20 · [Mapillary 1781271585706356](https://www.mapillary.com/app/?pKey=1781271585706356) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.057889, -79.432930 · 33.0 m

~~~sh
python3 field.py feature w1288411930
~~~

## Avenida Costanera · w1290515748 · EAST01

[w1290515748](https://www.openstreetmap.org/way/1290515748) · 9.044910, -79.414181 · **limited**

**Observación**

OSM v2 records an asphalt road bridge with a separately mapped right sidewalk. Road w1290515748 and footway w1510437987 both carry bridge=yes and layer=1 near stream w1290515746. Frames 21–22 show a low edge and a wall on opposite sides. Frame 23 shows a verge path whose connection across the stream is unresolved.

**Contraste**

The right side in sidewalk:right=separate follows OSM way direction. Frames 21–22 face opposite ways, and the patterned patch in frame 22 cannot identify the separate footbridge.

**Decisión de modelado**

Check way direction and both footway endpoints before routing. Keep each crossing above the channel without duplicating the sidewalk. Hold physical deck separation, surface changes and elevations for a side view.

- east01:21 · [Mapillary 448395004242211](https://www.mapillary.com/app/?pKey=448395004242211) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.045010, -79.414117 · 13.1 m
- east01:22 · [Mapillary 3502878073356649](https://www.mapillary.com/app/?pKey=3502878073356649) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044857, -79.414269 · 11.3 m
- east01:23 · [Mapillary 1337368920110371](https://www.mapillary.com/app/?pKey=1337368920110371) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044694, -79.414419 · 35.4 m

~~~sh
python3 field.py feature w1290515748
~~~

## Torre 200 · r17929860 · EAST01

[r17929860](https://www.openstreetmap.org/relation/17929860) · 9.062970, -79.416914 · **limited**

**Observación**

OSM v2 records 12 apartment levels for Torre 200. In frame 25 a candidate tower has pale projecting wings flanking a deep recess spanned near the top. A wall hides the base. Frame 24 shows multiple blocks behind a canopy, and vegetation screens the distant view in frame 26. The January 2024 views leave the tower assignment open.

**Contraste**

Frame 25 shows a similar tower in the background. Nearby r17929861 and r17929862 make the camera ray alone insufficient to identify the foreground building.

**Decisión de modelado**

Keep the relation outline and tagged levels. Match the bend on w1229542320 and two footprint returns against frames 24–25 before assigning the recess. Hold its depth, base, entrances and roof details.

- east01:24 · [Mapillary 1393555007996977](https://www.mapillary.com/app/?pKey=1393555007996977) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.063172, -79.417532 · 71.6 m
- east01:25 · [Mapillary 470059995351691](https://www.mapillary.com/app/?pKey=470059995351691) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062604, -79.417093 · 45.0 m
- east01:26 · [Mapillary 1118960815815036](https://www.mapillary.com/app/?pKey=1118960815815036) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.064059, -79.417589 · 141.5 m

~~~sh
python3 field.py feature r17929860
~~~

## Zona Uno Parque Industrial · w1288411941 · EDGE01

[w1288411941](https://www.openstreetmap.org/way/1288411941) · 9.038169, -79.404899 · **hold**

**Observación**

On 2024-01-05, EDGE01 59 and EDGE01 60 show a paved junction, grassy verge and long low building beyond. EDGE01 61 shows a curb and cones. None establishes a Zona Uno gate or public access. The OSM v4 industrial area’s layer=1 tag proves neither a deck nor a pad elevation.

**Contraste**

EDGE01 59 and EDGE01 60 show a distant roofline beyond grass. Glare obscures detail in EDGE01 61. The nearby ramp w702915702 does not establish a connection to w682095419 or a site entrance.

**Decisión de modelado**

Preserve the outline, roads, stream w1290515763 and wetland w225909465 separately. Seek a full plan, a view tracing the road to a marked gate and a section across the wetland margin.

- edge01:59 · [Mapillary 401618342251566](https://www.mapillary.com/app/?pKey=401618342251566) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.038273, -79.404715 · 23.3 m
- edge01:60 · [Mapillary 1121373572429845](https://www.mapillary.com/app/?pKey=1121373572429845) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037955, -79.404723 · 30.6 m
- edge01:61 · [Mapillary 7440064002752142](https://www.mapillary.com/app/?pKey=7440064002752142) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.038490, -79.404899 · 35.5 m

~~~sh
python3 field.py feature w1288411941
~~~

## Calle Primera · w560127227 · LOCAL01

[w560127227](https://www.openstreetmap.org/way/560127227) · 9.060054, -79.418137 · **limited**

**Observación**

LOCAL01 430 and 431 show driveway aprons and grass breaking up the frontage edge. Parked vehicles obscure parts of both edges.

**Contraste**

LOCAL01 430 looks southeast and 431 northwest along the mapped axis. Both show pale, jointed pavement that looks more like concrete than the v5 asphalt tag. Material is unconfirmed.

**Decisión de modelado**

Model the visible apron interruptions beside this reach. Stop the edge detail at occlusions and verify pavement material and the pedestrian connection at the next junction.

- local01:430 · [Mapillary 3406203603021825](https://www.mapillary.com/app/?pKey=3406203603021825) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060213, -79.418230 · 20.3 m
- local01:431 · [Mapillary 766067792212438](https://www.mapillary.com/app/?pKey=766067792212438) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.059908, -79.418029 · 20.1 m

~~~sh
python3 field.py feature w560127227
~~~

##  · w180464207 · LOCAL01

[w180464207](https://www.openstreetmap.org/way/180464207) · 9.055106, -79.414971 · **limited**

**Observación**

LOCAL01 432 shows a rounded curb around a narrow grass edge. In 433 an adjacent driveway apron cuts through the frontage strip.

**Contraste**

LOCAL01 432 looks east-southeast across the junction and 433 looks north-northeast back toward the same blue corner frontage. The oblique views support the junction match, with limited coverage along the short northeast v2 residential leg.

**Decisión de modelado**

Tie a short rounded curb to the visible corner and break the frontage edge at the apron. Stop at the corner frontage and verify which curb continues along the target leg before extending it.

- local01:432 · [Mapillary 1166629637841593](https://www.mapillary.com/app/?pKey=1166629637841593) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055161, -79.415118 · 17.3 m
- local01:433 · [Mapillary 711739454360620](https://www.mapillary.com/app/?pKey=711739454360620) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055010, -79.415020 · 11.9 m

~~~sh
python3 field.py feature w180464207
~~~

## Calle Uyama · w180582144 · LOCAL01

[w180582144](https://www.openstreetmap.org/way/180582144) · 9.060409, -79.415906 · **hold**

**Observación**

LOCAL01 434 shows a sloped apron at a gate and 435 shows narrow verge patches along the road. The pair cannot tie either edge treatment to the target bend or establish change between years.

**Contraste**

The v8 diagram bends near the target. LOCAL01 435 looks southeast along a plausible road approach in 2019. The fixed 2024 frame 434 faces a gate and lacks an along-road view to confirm the nominal northwest bearing.

**Decisión de modelado**

Keep the mapped bend and hold frontage and drainage details there. Verify the station with a current view along the road from the southeast that also shows the junction.

- local01:434 · [Mapillary 910210307525612](https://www.mapillary.com/app/?pKey=910210307525612) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060268, -79.415755 · 22.8 m
- local01:435 · [Mapillary 471059984156902](https://www.mapillary.com/app/?pKey=471059984156902) · [jorge12](https://www.mapillary.com/app/user/jorge12) · 2019-10-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060560, -79.416032 · 21.7 m

~~~sh
python3 field.py feature w180582144
~~~

## Calle Rodolfo Aguilera · w842456147 · LOCAL01

[w842456147](https://www.openstreetmap.org/way/842456147) · 9.051705, -79.409387 · **limited**

**Observación**

LOCAL01 436 shows a grass strip beside the road. In 437 a raised curb turns around a grass corner next to a raised paved frontage.

**Contraste**

LOCAL01 436 looks northwest down the straight corridor and 437 southeast through the cross street toward the sample, consistent with the v3 tertiary axis. Tire marks and lighting make the tagged asphalt hard to confirm.

**Decisión de modelado**

Model the visible corner return and keep the raised frontage separate from the road surface. Stop at the side-street mouth and verify crossing treatment and vertical offsets before carrying the curb through.

- local01:436 · [Mapillary 1374839886544682](https://www.mapillary.com/app/?pKey=1374839886544682) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.051500, -79.409264 · 26.4 m
- local01:437 · [Mapillary 404222439088656](https://www.mapillary.com/app/?pKey=404222439088656) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.051944, -79.409546 · 31.7 m

~~~sh
python3 field.py feature w842456147
~~~

## Calle 9a · w179996946 · LOCAL01

[w179996946](https://www.openstreetmap.org/way/179996946) · 9.045592, -79.404813 · **limited**

**Observación**

LOCAL01 438 shows a low curb at the grass edge and mature shade trees. LOCAL01 439 confirms the tree-lined park frontage, with parked vehicles hiding sections of curb.

**Contraste**

The mapped greenspace is northwest of the v4 residential way. It appears on the left looking northeast in LOCAL01 438 and on the right looking southwest in 439.

**Decisión de modelado**

Place shade trees behind the visible park-side curb along the sampled frontage. End the curb detail where parked vehicles hide it and verify a visible path-to-street connection before adding an entrance.

- local01:438 · [Mapillary 1827642091046693](https://www.mapillary.com/app/?pKey=1827642091046693) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.045505, -79.404979 · 20.6 m
- local01:439 · [Mapillary 433399379272883](https://www.mapillary.com/app/?pKey=433399379272883) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.045723, -79.404620 · 25.7 m

~~~sh
python3 field.py feature w179996946
~~~

## Avenida Segunda · w380443204 · LOCAL01

[w380443204](https://www.openstreetmap.org/way/380443204) · 9.049214, -79.412486 · **limited**

**Observación**

LOCAL01 440 shows a low yellow-and-dark transverse feature consistent with a speed hump. LOCAL01 441 leaves its earlier presence unresolved.

**Contraste**

LOCAL01 440 looks northwest in 2025 with a teal frontage on the right. LOCAL01 441 looks southeast in 2024 with a similar frontage on the left, consistent with the v10 residential axis. The darker 441 view cannot confirm the feature across the road in 440.

**Decisión de modelado**

Keep the road profile pending confirmation. Reserve a localized hump at the 440 sightline only and verify its station, extent and current presence with a matched reverse view before adding it.

- local01:440 · [Mapillary 1158661282428531](https://www.mapillary.com/app/?pKey=1158661282428531) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-20 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.049051, -79.412349 · 23.5 m
- local01:441 · [Mapillary 1167800834665667](https://www.mapillary.com/app/?pKey=1167800834665667) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.049425, -79.412594 · 26.1 m

~~~sh
python3 field.py feature w380443204
~~~

## Avenida de los Colegios · w1260679604 · LOCAL01

[w1260679604](https://www.openstreetmap.org/way/1260679604) · 9.028986, -79.416275 · **limited**

**Observación**

LOCAL01 442 shows a raised grass median and a separate walk along the wall. LOCAL01 443 shows a paved access opening on the development side and a tapered median nose.

**Contraste**

LOCAL01 442 looks west with development on the right, and 443 looks east with development on the left. The side swap agrees with the north carriageway in the v3 one-way diagram. The virtual bearings alone cannot verify legal travel direction.

**Decisión de modelado**

Model the paired carriageways and visible median nose, with a separate development-side walk up to the paved access. Verify walk continuity across the opening and any bicycle provision before extending either.

- local01:442 · [Mapillary 1480910709509376](https://www.mapillary.com/app/?pKey=1480910709509376) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.029026, -79.416056 · 24.5 m
- local01:443 · [Mapillary 416652397676145](https://www.mapillary.com/app/?pKey=416652397676145) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.028970, -79.416543 · 29.5 m

~~~sh
python3 field.py feature w1260679604
~~~

## Avenida Andalucía · w1256366707 · LOCAL01

[w1256366707](https://www.openstreetmap.org/way/1256366707) · 9.042685, -79.411600 · **limited**

**Observación**

LOCAL01 444 shows a rounded planted edge at a frontage corner. LOCAL01 445 shows an open side-street mouth and overhead wires along the reach.

**Contraste**

LOCAL01 444 looks southeast and 445 northwest along the v1 residential axis. The visible side openings fit the diagram, though their individual way matches and the asphalt material are uncertain.

**Decisión de modelado**

Leave the visible side-street mouth open and end the planted edge at the visible return. Verify the junction match and the grade beyond the mouth before continuing curb geometry.

- local01:444 · [Mapillary 356072907191235](https://www.mapillary.com/app/?pKey=356072907191235) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042872, -79.411714 · 24.2 m
- local01:445 · [Mapillary 773943531253312](https://www.mapillary.com/app/?pKey=773943531253312) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042495, -79.411443 · 27.2 m

~~~sh
python3 field.py feature w1256366707
~~~

## Avenida Domingo Díaz · w387201933 · LOCAL01

[w387201933](https://www.openstreetmap.org/way/387201933) · 9.064684, -79.416505 · **limited**

**Observación**

LOCAL01 446 shows an open span on piers beside the main roadway. 447 shows a panel-faced wall and a narrow green strip separating the lane from a raised roadside strip.

**Contraste**

LOCAL01 446 shows a multilane asphalt carriageway with an elevated deck to the right. 447 looks along a narrow lane with a solid wall to the left. The rays approach the target from different angles, and the diagram shows parallel ways beside the elevated corridor.

**Decisión de modelado**

Keep the three-lane OSM alignment. Trace the wall and green strip only after matching 447 to its lane. Verify where the solid wall gives way to open spans and hold deck clearance and pedestrian continuity.

- local01:446 · [Mapillary 399223075976405](https://www.mapillary.com/app/?pKey=399223075976405) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.064877, -79.416425 · 23.1 m
- local01:447 · [Mapillary 370318238652622](https://www.mapillary.com/app/?pKey=370318238652622) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.064471, -79.416744 · 35.2 m

~~~sh
python3 field.py feature w387201933
~~~

## Quintas de las Acacias · w176380854 · LOCAL01

[w176380854](https://www.openstreetmap.org/way/176380854) · 9.060007, -79.424881 · **limited**

**Observación**

LOCAL01 448 and 449 show a paved residential reach with recessed frontage on one side and a long wall on the other. Foreground edges are partly obscured.

**Contraste**

LOCAL01 448 looks northeast and 449 southwest along the mapped residential axis. A pitched entry canopy and the long wall trade sides across the pair. Shadows and the 2015 capture date limit the pavement and curb reading.

**Decisión de modelado**

Retain the asphalt tag as OSM evidence. Use shallow frontage setbacks and a wall edge only within the common visible reach. Check current curb, walkway and access transitions before drawing a continuous sidewalk.

- local01:448 · [Mapillary 473888200536432](https://www.mapillary.com/app/?pKey=473888200536432) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.059926, -79.425063 · 22.0 m
- local01:449 · [Mapillary 216969296574901](https://www.mapillary.com/app/?pKey=216969296574901) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060148, -79.424732 · 22.6 m

~~~sh
python3 field.py feature w176380854
~~~

## Avenida José Agustín Arango · w1489524926 · LOCAL01

[w1489524926](https://www.openstreetmap.org/way/1489524926) · 9.055682, -79.434031 · **limited**

**Observación**

LOCAL01 451 shows an asphalt junction approach with a double yellow marking and a grassy roadside edge. 450 confirms pavement but provides a limited view of the junction and curb.

**Contraste**

LOCAL01 450 looks south along the mapped approach with the low red boundary on the left, while 451 looks northeast with that boundary on the right near the junction. The truck masks much of 450. The double yellow in 451 leaves its fit to the pinned two-lane one-way segment uncertain.

**Decisión de modelado**

Keep the pinned way geometry and defer lane arrows and crossing paint. Check which side of the mapped junction contains the double yellow and verify the curb opening and ramp before adding a pedestrian crossing.

- local01:450 · [Mapillary 1359418108055995](https://www.mapillary.com/app/?pKey=1359418108055995) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055875, -79.433978 · 22.1 m
- local01:451 · [Mapillary 1267020710939467](https://www.mapillary.com/app/?pKey=1267020710939467) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055512, -79.434159 · 23.5 m

~~~sh
python3 field.py feature w1489524926
~~~

## Calle Roberto Cordero · w561930064 · LOCAL01

[w561930064](https://www.openstreetmap.org/way/561930064) · 9.052535, -79.433219 · **limited**

**Observación**

LOCAL01 452 and 453 show grassy curbside strips and frontage access along the bend. A curbside grate is visible in the foreground of 453.

**Contraste**

LOCAL01 452 looks east into a right bend and 453 west into a left bend, consistent with the orange curve. Both show the asphalt tagged in OSM, with edge lines and a broken yellow center marking.

**Decisión de modelado**

Follow the mapped curve with the visible markings and add a curbside grate only at the matched edge. Break the verge where driveway aprons are visible. Verify drainage past the bend and whether either green map path connects at the curb.

- local01:452 · [Mapillary 1322706435082699](https://www.mapillary.com/app/?pKey=1322706435082699) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052485, -79.433434 · 24.4 m
- local01:453 · [Mapillary 907135777532009](https://www.mapillary.com/app/?pKey=907135777532009) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052573, -79.432997 · 24.7 m

~~~sh
python3 field.py feature w561930064
~~~

## Vía Tocumen · w561434998 · LOCAL01

[w561434998](https://www.openstreetmap.org/way/561434998) · 9.058643, -79.421770 · **hold**

**Observación**

LOCAL01 454 shows a straight paved reach with a green edge and overhead utility lines. Hold the curb and lawn edge in 455 for this way pending location confirmation.

**Contraste**

LOCAL01 454 looks northwest with a green verge on the left and built frontage on the right, consistent with the north-up diagram. The 2024 frame 455 looks across a curb and facade with no usable axial view to match the 2026 road scene or test the asphalt tag.

**Decisión de modelado**

Retain the mapped alignment and surface tag. Hold new curb, driveway and pavement details until an axial view confirms the mapped side-road mouth and shows the pavement seams and both edges.

- local01:454 · [Mapillary 804607925929057](https://www.mapillary.com/app/?pKey=804607925929057) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.058478, -79.421648 · 22.6 m
- local01:455 · [Mapillary 430337739925746](https://www.mapillary.com/app/?pKey=430337739925746) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.058813, -79.421898 · 23.5 m

~~~sh
python3 field.py feature w561434998
~~~

## Costa Sur · w1030179666 · LOCAL01

[w1030179666](https://www.openstreetmap.org/way/1030179666) · 9.033846, -79.426474 · **limited**

**Observación**

LOCAL01 456 shows a rounded grass-and-curb corner at the opening. 457 shows a straight curb with a yellow edge line and a grass verge by the white frontage.

**Contraste**

LOCAL01 456 looks west-northwest toward a side opening on the left, consistent with the south-side junction in the diagram. 457 looks east-southeast with the white frontage on the opposite side of the view. Visible slab seams suggest concrete despite the OSM asphalt tag.

**Decisión de modelado**

Use the visible slab joints as a candidate finish and model the rounded return only at the matched junction. Verify the pavement material and opposite curb before extending the finish or adding a ramp or cycle facility.

- local01:456 · [Mapillary 1721469371711500](https://www.mapillary.com/app/?pKey=1721469371711500) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033805, -79.426260 · 24.0 m
- local01:457 · [Mapillary 1018281716287470](https://www.mapillary.com/app/?pKey=1018281716287470) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033905, -79.426694 · 25.1 m

~~~sh
python3 field.py feature w1030179666
~~~

## El Doral · w1260667744 · LOCAL01

[w1260667744](https://www.openstreetmap.org/way/1260667744) · 9.033235, -79.424181 · **hold**

**Observación**

LOCAL01 458 and 459 document a grassy margin and a curved curb beside the adjoining road. Spur pavement, crossing and access control remain unverified.

**Contraste**

LOCAL01 458 looks southwest across the planted margin. 459 looks southeast along the broader road beside an orange wall. Neither looks down the short south-running one-way spur highlighted in the diagram.

**Decisión de modelado**

Keep the spur footprint from OSM and hold new surface, gate and sidewalk details. Obtain an axial view from the main road into the spur to check its entry curb and pedestrian connection.

- local01:458 · [Mapillary 1589386801902958](https://www.mapillary.com/app/?pKey=1589386801902958) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033402, -79.424056 · 23.1 m
- local01:459 · [Mapillary 1440184240182769](https://www.mapillary.com/app/?pKey=1440184240182769) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033341, -79.424348 · 21.8 m

~~~sh
python3 field.py feature w1260667744
~~~

## Costa Sur · w247528764 · LOCAL01

[w247528764](https://www.openstreetmap.org/way/247528764) · 9.034140, -79.427169 · **limited**

**Observación**

LOCAL01 460 and 461 show a dashed white divider, a yellow line beside a grass strip and intermittent tree shade on the visible avenue reach.

**Contraste**

LOCAL01 460 looks east-southeast roughly along the diagram's avenue axis. 461 looks northwest at a more oblique angle. The white frontage changes sides in the pair, and jointed light pavement in both views calls the mapped asphalt finish into question.

**Decisión de modelado**

Place the dashed line and planted strip only on the confirmed carriageway. Verify which mapped way borders the yellow line and confirm pavement material before carrying either detail past the station. Hold any cycle-lane assignment.

- local01:460 · [Mapillary 3608973592686774](https://www.mapillary.com/app/?pKey=3608973592686774) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034207, -79.427376 · 23.9 m
- local01:461 · [Mapillary 1436804960551082](https://www.mapillary.com/app/?pKey=1436804960551082) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033990, -79.427039 · 21.9 m

~~~sh
python3 field.py feature w247528764
~~~

## Avenida Costanera · w621481446 · LOCAL01

[w621481446](https://www.openstreetmap.org/way/621481446) · 9.041843, -79.419158 · **limited**

**Observación**

LOCAL01 462 and 463 show a dashed white divider, a yellow edge by a planted separator and a set-back path on the landscaped side.

**Contraste**

LOCAL01 462 looks west-southwest with commercial frontage on the right. 463 looks east with that frontage on the left. Those side changes fit the diagram's north-side frontage, but the opposite viewing directions leave carriageway assignment open. Joint lines suggest a local finish different from the OSM asphalt tag.

**Decisión de modelado**

Keep the mapped split and trace the visible planted separator and path only after matching the carriageway. Verify pavement finish and path connections at the side-road opening. Leave the commercial landmark footprint intact.

- local01:462 · [Mapillary 1317013402299031](https://www.mapillary.com/app/?pKey=1317013402299031) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041926, -79.418950 · 24.7 m
- local01:463 · [Mapillary 1334978680546876](https://www.mapillary.com/app/?pKey=1334978680546876) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041799, -79.419386 · 25.6 m

~~~sh
python3 field.py feature w621481446
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
