[Ancón](README.md) · [#150](https://github.com/Rolilink/open-pty/issues/150)

# Ancón · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Puerto de Balboa · w330811048 · CANAL01

[w330811048](https://www.openstreetmap.org/way/330811048) · 8.957542, -79.562630 · **hold**

**Observación**

OSM maps Puerto de Balboa as industrial port land. Service way w1115599893 and nearby road w1496714463 are each listed 25.1 m from the sample center. Gate location and access remain unresolved.

**Contraste**

The v26 tags landuse=industrial and industrial=port establish use. Neither nearby road has a matched gate view.

**Decisión de modelado**

Preserve the polygon and mapped roads. Check shared nodes and access tags before routing across the seam. Hold gates, quay edges, cranes and channel geometry for matched views.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w330811048
~~~

## Puente Centenario · w974370432 · CANAL01

[w974370432](https://www.openstreetmap.org/way/974370432) · 9.033018, -79.633360 · **limited**

**Observación**

January 2024 frames 24–26 show a slender pylon, diagonal stays and deck barriers. A wooded slope rises behind the roadway in 24. OSM v5 maps a layer 1 bridge outline near Vía Centenario ways w147612784 and w147612785 and Lago Gatún r1410768.

**Contraste**

Frame 24 lies southwest of the target and 25–26 northeast, all within 84 m of the same point. Opposing rays do not establish opposite bank approaches.

**Decisión de modelado**

Trace both carriageways against the outline and check both shore joins. Retain the visible stay pattern. Hold deck cross-section, pier spacing, abutments and grades for a side profile.

- canal01:24 · [Mapillary 468318265757974](https://www.mapillary.com/app/?pKey=468318265757974) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.032531, -79.633807 · 72.9 m
- canal01:25 · [Mapillary 832065305408298](https://www.mapillary.com/app/?pKey=832065305408298) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033613, -79.633003 · 76.7 m
- canal01:26 · [Mapillary 1468738697412409](https://www.mapillary.com/app/?pKey=1468738697412409) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033564, -79.632832 · 83.9 m

~~~sh
python3 field.py feature w974370432
~~~

## Puente de las Américas · w147612377 · CANAL01

[w147612377](https://www.openstreetmap.org/way/147612377) · 8.944869, -79.560990 · **limited**

**Observación**

January 2024 frames 27–28 show lane arrows, a double yellow centerline and mesh fencing. A distant structure appears in 28. Frame 29 is largely obscured. OSM v23 tags the four-lane trunk bridge layer=1 and foot=no.

**Contraste**

Frames 27–28 show contrasting road views, but the rays point to the sample center. Calle College w180594081 is listed 107.6 m away without a confirmed crossing.

**Decisión de modelado**

Trace the trunk across both banks and verify any overlap with Calle College before testing clearance. Check w1294803421 and w1294803418 separately for foot access. Hold structural form despite bridge:structure=suspension on w745707421.

- canal01:27 · [Mapillary 3084426961694935](https://www.mapillary.com/app/?pKey=3084426961694935) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.944878, -79.561096 · 11.7 m
- canal01:28 · [Mapillary 390029900377725](https://www.mapillary.com/app/?pKey=390029900377725) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.944975, -79.560862 · 18.4 m
- canal01:29 · [Mapillary 1556891141544781](https://www.mapillary.com/app/?pKey=1556891141544781) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.944947, -79.561006 · 8.8 m

~~~sh
python3 field.py feature w147612377
~~~

## Albrook Mall · w72503652 · CANAL01

[w72503652](https://www.openstreetmap.org/way/72503652) · 8.973611, -79.553065 · **limited**

**Observación**

January 2024 west-side frames 30 and 32 show the same colorful frontage beyond palms and hedges. A gray block partly blocks the view in 32. East-side frame 31 shows a projecting canopy, column and paneled wall beside the curb. OSM separates retail land w72503652 from the two-level building w273732972.

**Contraste**

The projecting canopy in 31 hides part of the frontage. A specific doorway cannot be located from this view or from the retail boundary.

**Decisión de modelado**

Use the building footprint and tagged levels. Match wall returns and the canopy edge to that footprint before assigning depth. Hold the gray block, doors and pedestrian links pending corner and endpoint checks.

- canal01:30 · [Mapillary 423965013896738](https://www.mapillary.com/app/?pKey=423965013896738) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.973802, -79.554029 · 108.1 m
- canal01:31 · [Mapillary 1149806673024189](https://www.mapillary.com/app/?pKey=1149806673024189) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.973550, -79.551970 · 120.6 m
- canal01:32 · [Mapillary 455292604109577](https://www.mapillary.com/app/?pKey=455292604109577) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.973216, -79.554078 · 119.6 m

~~~sh
python3 field.py feature w72503652
~~~

## Calle 2da · w179875559 · CURB01

[w179875559](https://www.openstreetmap.org/way/179875559) · 9.040177, -79.529827 · **hold**

**Observación**

CURB01 frame 120 places the concrete separator on the approach. CURB01 frame 121 supplies an older frontage cue near the corner with the exact facing street unresolved.

**Contraste**

CURB01 frame 120 (2024-01-08) looks across a concrete separator from the southwest approach by the mapped motorway link. CURB01 frame 121 (2015-11-16) shows a walled frontage across a narrow planted strip near the opposite junction. The two rays roughly follow the target axis in reverse, but the photos show different road edges and neither ties its edge to the station on the OSM v5 asphalt residential way.

**Decisión de modelado**

Retain the OSM asphalt line and separately mapped walk and crossing features. Hold wall, verge and curb details until current views along Calle 2da from both junctions show where each footpath meets the roadway.

- curb01:120 · [Mapillary 984450643252706](https://www.mapillary.com/app/?pKey=984450643252706) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039523, -79.530446 · 99.3 m
- curb01:121 · [Mapillary 477680253523549](https://www.mapillary.com/app/?pKey=477680253523549) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040408, -79.529547 · 40.1 m

~~~sh
python3 field.py feature w179875559
~~~

## Calle Luis Bonilla · w1420857927 · CURB01

[w1420857927](https://www.openstreetmap.org/way/1420857927) · 8.999797, -79.585059 · **limited**

**Observación**

CURB01 frame 122 supports a painted return and a paved walk separated from the carriageway by the curb on the visible approach. CURB01 frame 123 adds a lawn and path frontage cue. The pair leaves curb ramps, a dedicated cycle facility and signal placement at the station unresolved.

**Contraste**

CURB01 frame 122 (2024-01-10) is consistent with looking northwest from the southeast approach. It shows an asphalt junction, turn markings, painted curb returns and a paved walk beside lawn. CURB01 frame 123 (2024-01-10) comes from the northwest side, but the pavilion fills its view across the lawn and its visible curb could face an adjoining arm. OSM v1 tags two lanes, two-way traffic and foot and bicycle access. The nearby walks, crossings and signals are mapped separately.

**Decisión de modelado**

Scope the curb and walk treatment to the visible approach and use the mapped path lines. Check the reverse travel view and both corner landings for breaks in the curb, crossing connections and cycle markings.

- curb01:122 · [Mapillary 850521276943211](https://www.mapillary.com/app/?pKey=850521276943211) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.999690, -79.584986 · 14.3 m
- curb01:123 · [Mapillary 327103739696305](https://www.mapillary.com/app/?pKey=327103739696305) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.999900, -79.585153 · 15.4 m

~~~sh
python3 field.py feature w1420857927
~~~

## Calle Parke · w85687329 · CURB01

[w85687329](https://www.openstreetmap.org/way/85687329) · 9.002448, -79.576295 · **hold**

**Observación**

CURB01 frame 124 shows a shaded lawn edge and CURB01 frame 125 shows a more open bend. The target station's curb colour, path and drainage openings remain unresolved.

**Contraste**

CURB01 frame 124 (2024-01-10) looks sideways from the southwest road toward a shaded lawn and low curb, with the building edge mostly screened. CURB01 frame 125 (2024-01-10) looks along that approach toward a bend with a bright curb on one side and open lawn and poles on the other. Both camera positions are off the selected line. The approach and nearby mapped Calle Hill can account for these edges without establishing them on the OSM v11 asphalt residential way.

**Decisión de modelado**

Retain the tagged asphalt line, mapped vegetation and existing culvert topology. Walk both ends of the selected bend and photograph the curb transitions and any visible drain inlet or outlet before adding frontage detail.

- curb01:124 · [Mapillary 469684508890186](https://www.mapillary.com/app/?pKey=469684508890186) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.002254, -79.576880 · 67.8 m
- curb01:125 · [Mapillary 1185706975795649](https://www.mapillary.com/app/?pKey=1185706975795649) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.001465, -79.576441 · 109.9 m

~~~sh
python3 field.py feature w85687329
~~~

## Puerto de Balboa · w330811048 · EDGE01

[w330811048](https://www.openstreetmap.org/way/330811048) · 8.957323, -79.560623 · **hold**

**Observación**

OSM v26 maps Puerto de Balboa as industrial port land. On 2024-01-06, EDGE01 44 shows a broad paved junction and EDGE01 45 shows crossing stripes through blur. EDGE01 46 (2024-01-08) shows signals and a low building across the junction. Its connection to the port is unverified. The street surface gives no deck height for the mapped layer 1 construction viaduct w1070056036.

**Contraste**

The CANAL01 proximity of w1115599893 and w1496714463 to the interior point does not locate a gate. Haze obscures EDGE01 44 and EDGE01 45. A bus blocks the frontage in EDGE01 46.

**Decisión de modelado**

Retain the port outline, surface roads, rail and viaduct separately. Check access tags and shared nodes against a clear gate approach before routing. Seek a side view for deck clearance and a waterside view for quays, cranes and channel edges.

- edge01:44 · [Mapillary 1570692640161350](https://www.mapillary.com/app/?pKey=1570692640161350) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.957191, -79.560482 · 21.3 m
- edge01:45 · [Mapillary 1077679200205850](https://www.mapillary.com/app/?pKey=1077679200205850) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.957440, -79.560358 · 31.9 m
- edge01:46 · [Mapillary 1644925519586875](https://www.mapillary.com/app/?pKey=1644925519586875) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.957276, -79.560290 · 37.0 m

~~~sh
python3 field.py feature w330811048
~~~

## Boulevard Paseo del Dorado · w1261915361 · LOCAL01

[w1261915361](https://www.openstreetmap.org/way/1261915361) · 9.034937, -79.532192 · **limited**

**Observación**

LOCAL01 315 shows a raised grass median with young trees and a dashed lane line. Frame 314 shows the rounded median tip in the visible reach.

**Contraste**

LOCAL01 314 and 315 look roughly along the mapped boulevard from opposite approaches. The divider and wall swap sides in the views. OSM v2 tags the selected way as one-way with two lanes. Glare in 314 hides details beyond the divider tip.

**Decisión de modelado**

Shape the local median tip and planted strip. Stop at the visible limits and verify the next median break and any crossing before extending it.

- local01:314 · [Mapillary 1759785657853929](https://www.mapillary.com/app/?pKey=1759785657853929) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035125, -79.532156 · 21.1 m
- local01:315 · [Mapillary 1122422662441158](https://www.mapillary.com/app/?pKey=1122422662441158) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034800, -79.532379 · 25.6 m

~~~sh
python3 field.py feature w1261915361
~~~

## Vía Principal Condado del Rey · w1264867961 · LOCAL01

[w1264867961](https://www.openstreetmap.org/way/1264867961) · 9.037060, -79.529336 · **limited**

**Observación**

LOCAL01 317 shows a palm-planted verge against a wall. Frame 316 shows a paved corner apron and overhead utility lines. The curb transition at the corner is unclear.

**Contraste**

LOCAL01 317 looks southeast along the mapped corridor. Frame 316 looks obliquely across a commercial corner near the mapped side connection. The double yellow center marking and separate white dash in 317 leave the lane allocation under the OSM v3 two-lane tag unresolved.

**Decisión de modelado**

Add the planted verge along the visible wall and keep the corner apron local. Verify the lane transitions and curb ramp from a clear view across the junction.

- local01:316 · [Mapillary 2845237178985179](https://www.mapillary.com/app/?pKey=2845237178985179) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.036855, -79.529244 · 24.9 m
- local01:317 · [Mapillary 3799124863634418](https://www.mapillary.com/app/?pKey=3799124863634418) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037166, -79.529462 · 18.1 m

~~~sh
python3 field.py feature w1264867961
~~~

## Calle de Rofi · w631889555 · LOCAL01

[w631889555](https://www.openstreetmap.org/way/631889555) · 9.007457, -79.567573 · **limited**

**Observación**

LOCAL01 318 shows a paved apron meeting the road beside a yellow curb. Frame 319 shows a concrete walk behind a grass strip, with a rectangular cover and a low wall at one end.

**Contraste**

LOCAL01 318 looks up the wooded bend on the OSM v6 asphalt alignment. Frame 319 faces a wooded edge and omits the road axis, leaving its position relative to the bend uncertain.

**Decisión de modelado**

Model the apron and visible curb return from 318. Hold placement of the walk and cover from 319 until an along-road view ties them to the bend.

- local01:318 · [Mapillary 991762685743055](https://www.mapillary.com/app/?pKey=991762685743055) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.007216, -79.567528 · 27.1 m
- local01:319 · [Mapillary 1410741163203595](https://www.mapillary.com/app/?pKey=1410741163203595) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.007645, -79.567485 · 22.9 m

~~~sh
python3 field.py feature w631889555
~~~

## Holden Place · w380801977 · LOCAL01

[w380801977](https://www.openstreetmap.org/way/380801977) · 8.954921, -79.554909 · **hold**

**Observación**

LOCAL01 320 and 321 leave the curb break and surface of the OSM v2 concrete-tagged spur unconfirmed.

**Contraste**

LOCAL01 320 looks along the east–west street. Frame 321 looks toward the mapped northward spur but shows a fence and an oblique paved opening. Neither 2015 view distinguishes a public spur entrance from adjoining access.

**Decisión de modelado**

Retain the mapped spur without photo-derived edge geometry. Verify the junction and surface with a current view looking directly up the spur from the through street.

- local01:320 · [Mapillary 317802579750753](https://www.mapillary.com/app/?pKey=317802579750753) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.954842, -79.555096 · 22.5 m
- local01:321 · [Mapillary 911478663031594](https://www.mapillary.com/app/?pKey=911478663031594) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.954824, -79.554927 · 11.0 m

~~~sh
python3 field.py feature w380801977
~~~

## Calle Espalaba · w62161515 · LOCAL01

[w62161515](https://www.openstreetmap.org/way/62161515) · 9.031727, -79.626273 · **limited**

**Observación**

LOCAL01 322 shows an asphalt-tagged residential reach with a grassy bank on the right in the southeast view. Frame 323 leaves the junction curb and drainage unresolved.

**Contraste**

LOCAL01 322 looks southeast along the OSM v8 alignment, with the carriageway between shaded edges. Frame 323 looks back from near the southeast side connection, but rain and darkness hide the corner edges. Both views date to 2015.

**Decisión de modelado**

Use a soft grass transition beside the visible midblock pavement. Stop before the southeast connection and check its curb, runoff path and current verge in daylight.

- local01:322 · [Mapillary 904812020299436](https://www.mapillary.com/app/?pKey=904812020299436) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031885, -79.626434 · 24.8 m
- local01:323 · [Mapillary 490960125439083](https://www.mapillary.com/app/?pKey=490960125439083) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031503, -79.625942 · 44.1 m

~~~sh
python3 field.py feature w62161515
~~~

## Calle Tobago · w62161611 · LOCAL01

[w62161611](https://www.openstreetmap.org/way/62161611) · 9.020166, -79.610665 · **limited**

**Observación**

LOCAL01 324 shows an open grassy bank and tall palms on the left approaching the bend. Frame 325 leaves the pavement branches and pedestrian crossing treatment unclear.

**Contraste**

LOCAL01 324 looks east-southeast into a rightward bend consistent with OSM v14. Frame 325 is near the mapped junction, where raindrops obscure the northwest return and prevent a reliable curb match. Both views date to 2015.

**Decisión de modelado**

Keep the outside bank open at the visible bend and stop the edge treatment before the junction. Verify the curb returns and any crossing with a clear view from the southeast leg.

- local01:324 · [Mapillary 218996009678796](https://www.mapillary.com/app/?pKey=218996009678796) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.020241, -79.610843 · 21.2 m
- local01:325 · [Mapillary 937415973725620](https://www.mapillary.com/app/?pKey=937415973725620) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019957, -79.610368 · 40.1 m

~~~sh
python3 field.py feature w62161611
~~~

## Avenida Santos Jorge · w619188398 · LOCAL01

[w619188398](https://www.openstreetmap.org/way/619188398) · 8.978221, -79.558531 · **limited**

**Observación**

LOCAL01 326 shows a curb and grass strip separating the roadway from a narrow paved walk on the right in the southeast view. Frame 327 shows grass at the roadway edge.

**Contraste**

LOCAL01 326 and 327 look in opposite directions along the built-up diagonal of OSM v18. Frame 326 resolves the roadside edge clearly. Glare in 327 limits the reverse check.

**Decisión de modelado**

Add the curb, grass strip and walk on the visible frontage in 326. Stop before the bend and verify walk continuity and driveway breaks beyond it.

- local01:326 · [Mapillary 1508891063026452](https://www.mapillary.com/app/?pKey=1508891063026452) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978326, -79.558687 · 20.8 m
- local01:327 · [Mapillary 1648844888990892](https://www.mapillary.com/app/?pKey=1648844888990892) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978084, -79.558333 · 26.5 m

~~~sh
python3 field.py feature w619188398
~~~

## Calle Camaron · w860392896 · LOCAL01

[w860392896](https://www.openstreetmap.org/way/860392896) · 8.981310, -79.567354 · **limited**

**Observación**

LOCAL01 328 and 329 support a shaded eastern edge with dense low vegetation beneath the canopy. The western side is more open around the visible setbacks.

**Contraste**

LOCAL01 328 looks north with dense vegetation on the right, and 329 looks south with it on the left. That reversal matches the mapped green edge east of OSM v4. Shade obscures the pavement margins.

**Decisión de modelado**

Concentrate canopy and undergrowth on the east side between the two views. Hold any curb, drain or path geometry until a clear edge view ties it to the mapped side turn.

- local01:328 · [Mapillary 493823099749904](https://www.mapillary.com/app/?pKey=493823099749904) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.981071, -79.567319 · 26.7 m
- local01:329 · [Mapillary 746739590720500](https://www.mapillary.com/app/?pKey=746739590720500) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.981582, -79.567423 · 31.0 m

~~~sh
python3 field.py feature w860392896
~~~

## Vía Principal Condado del Rey · w1264867960 · LOCAL01

[w1264867960](https://www.openstreetmap.org/way/1264867960) · 9.034254, -79.527761 · **limited**

**Observación**

331 shows worn transverse white stripes near a grassy strip and a paved walk at the blue wall. 330 shows the walk behind the verge and a yellow curb at a local opening.

**Contraste**

330 faces south-southeast with the blue wall on the left. 331 faces northwest with that wall on the right, consistent with the diagram. The reverse view and markings do not resolve the v3 one-way way's lane assignment across the corridor.

**Decisión de modelado**

Place the walk and verge along the visible wall frontage and confine the stripes to the photographed approach. Verify the carriageway assignment and both curb landings before joining the stripes to a mapped path or adding ramps.

- local01:330 · [Mapillary 1466872227548124](https://www.mapillary.com/app/?pKey=1466872227548124) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034431, -79.527820 · 20.6 m
- local01:331 · [Mapillary 837318358273103](https://www.mapillary.com/app/?pKey=837318358273103) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034103, -79.527651 · 20.7 m

~~~sh
python3 field.py feature w1264867960
~~~

## Vía Principal Condado del Rey · w620712332 · LOCAL01

[w620712332](https://www.openstreetmap.org/way/620712332) · 9.027531, -79.524421 · **limited**

**Observación**

332 and 333 show paved frontage access beside the retail side, with a grassy strip in 332 and a curved yellow curb at an opening in 333.

**Contraste**

332 looks south-southeast with the retail frontage on the right. 333 looks north-northwest with retail on the left, consistent with the diagram. The double yellow and broken white lines leave the limits of the v13 two-lane section uncertain.

**Decisión de modelado**

Shape the curved retail access curb and separate frontage paving from the roadway with the visible grass strip. End the detail at the photographed opening and verify where the extra marked space starts and ends before setting lane or bicycle geometry.

- local01:332 · [Mapillary 1118202952745852](https://www.mapillary.com/app/?pKey=1118202952745852) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.027745, -79.524534 · 26.7 m
- local01:333 · [Mapillary 1143512363492975](https://www.mapillary.com/app/?pKey=1143512363492975) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.027289, -79.524321 · 29.0 m

~~~sh
python3 field.py feature w620712332
~~~

## Avenida Demetrio B. Lakas · w619201352 · LOCAL01

[w619201352](https://www.openstreetmap.org/way/619201352) · 9.003829, -79.564478 · **limited**

**Observación**

334 shows a grassy cut slope rising from the north verge and a hedge opposite. 335 shows the same bank and hedge arrangement from the reverse direction.

**Contraste**

The cut bank appears on the left in east-southeast-facing 334 and on the right in west-facing 335, consistent with the v3 curve and two-way asphalt tags. Shade hides the pavement edge in 335.

**Decisión de modelado**

Blend the north verge into the visible cut slope and use a lower hedge edge on the opposite side. Stop at the visible bend and verify the shaded edge before adding a gutter, path or continuous shoulder.

- local01:334 · [Mapillary 1625738121591405](https://www.mapillary.com/app/?pKey=1625738121591405) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.003912, -79.564659 · 21.9 m
- local01:335 · [Mapillary 1673060256802406](https://www.mapillary.com/app/?pKey=1673060256802406) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.003805, -79.564254 · 24.7 m

~~~sh
python3 field.py feature w619201352
~~~

## Calle D · w180300645 · LOCAL01

[w180300645](https://www.openstreetmap.org/way/180300645) · 8.988880, -79.561052 · **limited**

**Observación**

336 shows a yellow raised traffic-calming strip and paved driveway aprons. 337 shows a grass verge with curb openings at driveways on the return view.

**Contraste**

The south-southwest view in 336 and north-northeast view in 337 fit the diagram's residential axis. Parked vehicles and shade interrupt the curb view, and the v3 concrete material is a mapped tag.

**Decisión de modelado**

Place the raised strip only where visible in 336 and interrupt the curb at the visible aprons. Stop at the last clear curb segment and verify the bump profile and pedestrian continuity where vehicles hide the edge.

- local01:336 · [Mapillary 1035483438171500](https://www.mapillary.com/app/?pKey=1035483438171500) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.989017, -79.560980 · 17.2 m
- local01:337 · [Mapillary 3035588926582038](https://www.mapillary.com/app/?pKey=3035588926582038) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.988603, -79.561141 · 32.1 m

~~~sh
python3 field.py feature w180300645
~~~

##  · w152587030 · LOCAL01

[w152587030](https://www.openstreetmap.org/way/152587030) · 9.040624, -79.529763 · **limited**

**Observación**

338 and 339 show a raised curb at the open northeast grass edge beneath overhead utilities and residential frontage on the southwest side.

**Contraste**

338 looks northwest with the grassy utility corridor to the right, while 339 looks southeast with it to the left, matching the v8 diagram. Both views date to 2015 and establish historical conditions only.

**Decisión de modelado**

Use the curb and open grass edge only in a historical depiction of the visible reach. Stop at the visible frontage and verify the current curb, side-street transitions and verge before using them in the current model.

- local01:338 · [Mapillary 1623821311135691](https://www.mapillary.com/app/?pKey=1623821311135691) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040533, -79.529618 · 18.9 m
- local01:339 · [Mapillary 496675604746602](https://www.mapillary.com/app/?pKey=496675604746602) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040803, -79.529951 · 28.6 m

~~~sh
python3 field.py feature w152587030
~~~

## Vía Principal Condado del Rey · w1264867962 · LOCAL01

[w1264867962](https://www.openstreetmap.org/way/1264867962) · 9.033728, -79.527545 · **limited**

**Observación**

341 shows yellow diagonal hatching flush with the roadway and a white directional arrow. 340 shows the opposite view of the junction approach with worn white paint and a grassy edge.

**Contraste**

340 looks south-southeast with the blue frontage wall on the left, and 341 looks northwest with it on the right, consistent with the paired alignments in the diagram. Neither view securely assigns every marking to the v2 one-way way.

**Decisión de modelado**

Use flat paint for the visible hatched area and stop it at the photographed taper. Verify which way carries the arrow and how the side-street curb ties in before assigning turn lanes or continuing the markings.

- local01:340 · [Mapillary 1387744335184394](https://www.mapillary.com/app/?pKey=1387744335184394) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033904, -79.527636 · 21.8 m
- local01:341 · [Mapillary 1883389572088145](https://www.mapillary.com/app/?pKey=1883389572088145) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033607, -79.527391 · 21.6 m

~~~sh
python3 field.py feature w1264867962
~~~

## Rainforest Village · w1177967928 · LOCAL01

[w1177967928](https://www.openstreetmap.org/way/1177967928) · 9.035222, -79.541100 · **hold**

**Observación**

342 shows traffic and a yellow barrier at the arterial. 343 shows the arterial lanes and a shaded roadside. Neither resolves the side-road throat or its curb transitions.

**Contraste**

342 looks roughly north across the divided arterial toward the target approach. 343 looks northwest along the arterial, leaving the north-northeast side-road reach unconfirmed in the diagram. The v1 one-way and concrete tags remain unverified by these views.

**Decisión de modelado**

Hold side-road entrance geometry beyond the pinned alignment. Check a view along the branch and a reverse view at its mouth for the gate or setback, surface transition, pedestrian access and barrier ends.

- local01:342 · [Mapillary 26271492669104566](https://www.mapillary.com/app/?pKey=26271492669104566) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035025, -79.541166 · 22.9 m
- local01:343 · [Mapillary 328752933061872](https://www.mapillary.com/app/?pKey=328752933061872) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035140, -79.540945 · 19.3 m

~~~sh
python3 field.py feature w1177967928
~~~

## Calle Rufina Alfaro · w620351906 · LOCAL01

[w620351906](https://www.openstreetmap.org/way/620351906) · 8.986775, -79.573167 · **limited**

**Observación**

344 shows a grass strip and a paved strip on the left. 345 shows a raised curb beside the treed verge on the right and parking obscuring the opposite edge.

**Contraste**

344 looks northeast and 345 looks southwest along the v9 residential alignment. The treed verges fit both views, but cars and shade obscure edge continuity and concrete is the mapped surface tag.

**Decisión de modelado**

Keep the visible paved strip distinct from the northwest grass verge and set the streetlights behind the curb where visible. Stop the strip at the first obscured connection and verify the curb opening and path continuity at the mapped side junction.

- local01:344 · [Mapillary 2108846002833101](https://www.mapillary.com/app/?pKey=2108846002833101) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.986599, -79.573287 · 23.5 m
- local01:345 · [Mapillary 424670739899424](https://www.mapillary.com/app/?pKey=424670739899424) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.986977, -79.573066 · 25.0 m

~~~sh
python3 field.py feature w620351906
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
