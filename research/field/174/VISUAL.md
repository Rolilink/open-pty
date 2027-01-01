[Chilibre](README.md) · [#174](https://github.com/Rolilink/open-pty/issues/174)

# Chilibre · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

##  · w1201199949 · CURB01

[w1201199949](https://www.openstreetmap.org/way/1201199949) · 9.165390, -79.619931 · **hold**

**Observación**

CURB01 frame 204 shows the bank across the foreground pavement. CURB01 frame 205 shows the bank continuing beside the marked road in view. Surface, curbs and path provision on the selected residential line remain unknown.

**Contraste**

CURB01 frame 204 (2024-01-07) looks northwest across a grass bank toward trees, a boundary and partially screened frontage. CURB01 frame 205 (2024-01-07) looks west-southwest from farther north and shows the same type of bank obliquely beside a marked road. Both views are from the east, on or near the mapped asphalt primary. The bank and vegetation screen the separate OSM v4 residential line; neither view follows it through the station.

**Decisión de modelado**

Retain the residential alignment and the separate tagged primary and stop locations. Check from inside the residential line in both directions and look back across the bank at each tie-in.

- curb01:204 · [Mapillary 1654972348680426](https://www.mapillary.com/app/?pKey=1654972348680426) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.165248, -79.619805 · 20.9 m
- curb01:205 · [Mapillary 2340377666151791](https://www.mapillary.com/app/?pKey=2340377666151791) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.165491, -79.619754 · 22.4 m

~~~sh
python3 field.py feature w1201199949
~~~

## Carretera Transístmica · w1264540267 · CURB01

[w1264540267](https://www.openstreetmap.org/way/1264540267) · 9.131571, -79.614368 · **limited**

**Observación**

CURB01 frame 206 supports marked asphalt and visibly set-back waiting space on the approach. CURB01 frame 207 supports guardrail context on the reverse approach. Neither view resolves the crossing hardware, platform access or bridge clearance.

**Contraste**

CURB01 frame 206 (2024-01-07) looks northwest along asphalt with center markings, a separate roadside paved area and a covered waiting area. CURB01 frame 207 (2026-02-25) looks southeast across a broad approach with a guardrail and the back of overhead signage. The opposing bearings fit the primary corridor, but the ramp junction allows an adjoining approach in the newer view. OSM v1 tags two asphalt lanes and records a separate primary link, platform node, crossing node and layer-one bridge outline nearby.

**Decisión de modelado**

Keep the tagged two-lane primary through the station and preserve separate adjacent features. Limit markings to the confirmed approach. Check both road edges on foot and take a side-on view of the crossing and ramp split before detailing either.

- curb01:206 · [Mapillary 1157499512264749](https://www.mapillary.com/app/?pKey=1157499512264749) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.131508, -79.614236 · 16.1 m
- curb01:207 · [Mapillary 2233200574152873](https://www.mapillary.com/app/?pKey=2233200574152873) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.131645, -79.614473 · 14.2 m

~~~sh
python3 field.py feature w1264540267
~~~

## La Cantera · w622742184 · CURB01

[w622742184](https://www.openstreetmap.org/way/622742184) · 9.126566, -79.581475 · **limited**

**Observación**

CURB01 frames 208 and 209 support an east-side paved walk separated by grass at the sample. CURB01 frame 209 also shows a local paved interruption. Walk continuity across the bridge and the status of the opposite edge are unresolved.

**Contraste**

CURB01 frame 208 (2024-01-08) looks south with a paved strip on the left beyond grass and poles. CURB01 frame 209 (2024-01-08) looks north with a similar strip on the right and a paved break across the verge. Both place the strip east of the road near the station. OSM v8 tags the target as tertiary and separately maps a layer-one continuation over Quebrada Ancha.

**Decisión de modelado**

Represent the visible east-side separation only within the checked reach. Preserve the separate tagged bridge and stream. Follow the walk from the junction to both bridge approaches to verify its endpoints and driveway breaks.

- curb01:208 · [Mapillary 815978520413583](https://www.mapillary.com/app/?pKey=815978520413583) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.126691, -79.581473 · 13.8 m
- curb01:209 · [Mapillary 355550843950430](https://www.mapillary.com/app/?pKey=355550843950430) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.126446, -79.581485 · 13.4 m

~~~sh
python3 field.py feature w622742184
~~~

## Transbal · w208249638 · EDGE01

[w208249638](https://www.openstreetmap.org/way/208249638) · 9.142379, -79.621757 · **hold**

**Observación**

Near Transbal (OSM v3), EDGE01 20 (2024-01-10) and EDGE01 21 (2024-01-07) show a long pale panel wall beyond a grassy verge on the west side of the road. The wall blocks the interior. EDGE01 19 (2026-02-25) shows a gravel shoulder and vegetation along the approach. The paved road gives no evidence of a deck, yard surface or site access.

**Contraste**

The earlier land-use-only finding stands. EDGE01 20 and EDGE01 21 show a wall without a visible site identifier. The oblique approach in EDGE01 19 cannot establish a gate or a change to that wall.

**Decisión de modelado**

Keep the industrial polygon and road w554039733 separate. Hold wall placement, buildings, yard paving, grades and access. Check the full outline against a signed frontage view and a reverse view tracing any gate to the road.

- edge01:19 · [Mapillary 1220527843535561](https://www.mapillary.com/app/?pKey=1220527843535561) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.142575, -79.621617 · 26.6 m
- edge01:20 · [Mapillary 1354586838502345](https://www.mapillary.com/app/?pKey=1354586838502345) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.142356, -79.621598 · 17.7 m
- edge01:21 · [Mapillary 436520029260077](https://www.mapillary.com/app/?pKey=436520029260077) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.142072, -79.621619 · 37.1 m

~~~sh
python3 field.py feature w208249638
~~~

## Avenida Madden · w554041173 · LOCAL01

[w554041173](https://www.openstreetmap.org/way/554041173) · 9.174033, -79.610530 · **limited**

**Observación**

LOCAL01 278 shows a west-side grass cut beside the pavement. Frame 279 shows a rough access strip on the opposite side.

**Contraste**

LOCAL01 278 looks south with the grassy bank to the right. The bank is on the left in north-looking 279, consistent with OSM v13 and its two-lane asphalt cross-section.

**Decisión de modelado**

Blend the west pavement edge into the existing grassy slope and leave the east access strip locally open. Stop at the visible change of frontage and verify the bank toe and drainage before editing terrain.

- local01:278 · [Mapillary 1488270995603626](https://www.mapillary.com/app/?pKey=1488270995603626) · [edward](https://www.mapillary.com/app/user/edward) · 2025-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.174212, -79.610452 · 21.6 m
- local01:279 · [Mapillary 714137374435983](https://www.mapillary.com/app/?pKey=714137374435983) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-29 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.173859, -79.610579 · 19.9 m

~~~sh
python3 field.py feature w554041173
~~~

## Carretera Transístmica · w554039757 · LOCAL01

[w554039757](https://www.openstreetmap.org/way/554039757) · 9.181267, -79.615420 · **limited**

**Observación**

LOCAL01 280 and 281 show double yellow paint and an irregular roadside apron toward the mapped west-side accesses.

**Contraste**

LOCAL01 280 and 281 look in opposite directions along the mapped primary road. The frontage apron swaps sides across the views, and the double yellow center marking fits the OSM v19 two-lane asphalt section.

**Decisión de modelado**

Reproduce the center paint where visible and keep the west apron distinct from the travel lanes. End the apron treatment at the visible access limits and verify its current edge and any crossing before extending it.

- local01:280 · [Mapillary 1212458483249291](https://www.mapillary.com/app/?pKey=1212458483249291) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.181034, -79.615481 · 26.6 m
- local01:281 · [Mapillary 1190926278995815](https://www.mapillary.com/app/?pKey=1190926278995815) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.181535, -79.615379 · 30.0 m

~~~sh
python3 field.py feature w554039757
~~~

## Calle El Pedernal · w622800596 · LOCAL01

[w622800596](https://www.openstreetmap.org/way/622800596) · 9.124799, -79.609827 · **hold**

**Observación**

LOCAL01 282 and 283 support a wooded junction context. The patched pavement and green verge in 282 cannot be assigned confidently to the target branch.

**Contraste**

LOCAL01 282 looks southeast along the through pavement. Frame 283 looks back from the east branch toward the split. OSM v6 places the target on the branch curving south, whose outgoing edges neither view follows.

**Decisión de modelado**

Keep the mapped fork and hold the branch edge, surface patches and grade treatment. Check a view from south of the split that shows both edges through the curve.

- local01:282 · [Mapillary 3448498555442459](https://www.mapillary.com/app/?pKey=3448498555442459) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.124967, -79.609971 · 24.4 m
- local01:283 · [Mapillary 1487177451835983](https://www.mapillary.com/app/?pKey=1487177451835983) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.124734, -79.609645 · 21.2 m

~~~sh
python3 field.py feature w622800596
~~~

##  · w1257612385 · LOCAL01

[w1257612385](https://www.openstreetmap.org/way/1257612385) · 9.200665, -79.625328 · **hold**

**Observación**

LOCAL01 284 shows directional paint on adjacent pavement. LOCAL01 285 shows a grass embankment and a pavement edge with the branch alignment unresolved.

**Contraste**

The painted arrows in LOCAL01 284 are on a through-looking carriageway beside the OSM v1 split. LOCAL01 285 faces across pavement toward a grassy bank and cannot tie those markings to the mapped branch.

**Decisión de modelado**

Keep the pinned split and omit branch-specific paint or curb geometry pending a view along the orange way. Verify which pavement edge and arrow serve the branch at the split.

- local01:284 · [Mapillary 3573362912904644](https://www.mapillary.com/app/?pKey=3573362912904644) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.200905, -79.625330 · 26.5 m
- local01:285 · [Mapillary 815944367211891](https://www.mapillary.com/app/?pKey=815944367211891) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.200522, -79.625187 · 22.2 m

~~~sh
python3 field.py feature w1257612385
~~~

## Carretera Transístmica · w177689246 · LOCAL01

[w177689246](https://www.openstreetmap.org/way/177689246) · 9.190906, -79.617708 · **limited**

**Observación**

LOCAL01 286 shows a grass bank rising east of the pavement and a lower, rough west verge. In 287 the foreground west edge opens into a broad paved apron.

**Contraste**

LOCAL01 286 looks south along the orange primary road and 287 looks north. Both show asphalt and a yellow center marking, consistent with the pinned two-lane section. The east junction is less clear than the main road.

**Decisión de modelado**

Retain the asphalt axis and model the visible verge and apron as separate profiles. Stop at the visible edge transitions and verify the east junction mouth and any pedestrian route before extending them.

- local01:286 · [Mapillary 1251801455781784](https://www.mapillary.com/app/?pKey=1251801455781784) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.191093, -79.617744 · 21.1 m
- local01:287 · [Mapillary 818577573036550](https://www.mapillary.com/app/?pKey=818577573036550) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.190750, -79.617690 · 17.4 m

~~~sh
python3 field.py feature w177689246
~~~

##  · w622800641 · LOCAL01

[w622800641](https://www.openstreetmap.org/way/622800641) · 9.176780, -79.615939 · **hold**

**Observación**

LOCAL01 289 shows a sandy shoulder along the through road. Use it as approach context only. LOCAL01 288 leaves the residential branch mouth obscured, and the two dates establish no change there.

**Contraste**

LOCAL01 288 looks obliquely toward the east branch from the north, but a bus conceals the near corner in the 2026 fixed frame. LOCAL01 289 looks north along the through road in 2024. The east branch surface and curb return cannot be matched between views.

**Decisión de modelado**

Retain the pinned residential axis. Leave its curb return, surface and crossing on hold until a clear view looks into the east branch and shows both corners.

- local01:288 · [Mapillary 818433977932704](https://www.mapillary.com/app/?pKey=818433977932704) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.176960, -79.616050 · 23.3 m
- local01:289 · [Mapillary 1111893373342147](https://www.mapillary.com/app/?pKey=1111893373342147) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.176597, -79.616011 · 21.8 m

~~~sh
python3 field.py feature w622800641
~~~

##  · w620938641 · LOCAL01

[w620938641](https://www.openstreetmap.org/way/620938641) · 9.169584, -79.611579 · **limited**

**Observación**

LOCAL01 290 supports a local break in the grassy edge at the road mouth. LOCAL01 291 supports blue shelter panels and a gravel frontage as through-road context only.

**Contraste**

LOCAL01 290 looks east across the through road toward the mapped residential turnoff and shows an apron beside grass. LOCAL01 291 looks northeast along the through-road bend. The fixed 2021 view shows a shelter, but its relation to the 2024 apron is uncertain.

**Decisión de modelado**

Represent the visible apron meeting the through road and stop where grass and foreground perspective hide its continuation. Verify the shelter placement, branch surface and drainage beyond the apron before placing them.

- local01:290 · [Mapillary 1837578683345051](https://www.mapillary.com/app/?pKey=1837578683345051) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.169598, -79.611684 · 11.6 m
- local01:291 · [Mapillary 297120342139299](https://www.mapillary.com/app/?pKey=297120342139299) · [gondola](https://www.mapillary.com/app/user/gondola) · 2021-01-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.169458, -79.611767 · 24.9 m

~~~sh
python3 field.py feature w620938641
~~~

## Calle Calzada Larga · w835071393 · LOCAL01

[w835071393](https://www.openstreetmap.org/way/835071393) · 9.157617, -79.582260 · **limited**

**Observación**

LOCAL01 292 and 293 place a metal guardrail on the south side of the visible curve. LOCAL01 293 shows a grassy slope beyond it.

**Contraste**

LOCAL01 292 looks southeast and 293 west-southwest along the mapped curve. The rail swaps image sides between approaches, consistent with a shared roadside edge. The pale pavement in both frames leaves the exact finish uncertain despite the asphalt tag.

**Decisión de modelado**

Follow the pinned curve and place the rail along the visible south edge. Stop at the blind ends of the views and verify actual rail termini, pavement finish and the concealed roadside grade.

- local01:292 · [Mapillary 1654848868589573](https://www.mapillary.com/app/?pKey=1654848868589573) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.157738, -79.582445 · 24.4 m
- local01:293 · [Mapillary 7246688295437675](https://www.mapillary.com/app/?pKey=7246688295437675) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.157642, -79.582147 · 12.7 m

~~~sh
python3 field.py feature w835071393
~~~

## Avenida Madden · w621616541 · LOCAL01

[w621616541](https://www.openstreetmap.org/way/621616541) · 9.142998, -79.616198 · **limited**

**Observación**

LOCAL01 294 shows an open west-side apron near the pylon. LOCAL01 295 shows a recessed west-side covered waiting area beside an open roadside drain.

**Contraste**

LOCAL01 294 looks south-southeast and 295 north-northwest along the mapped secondary road. The pylon and blue-roofed frontage swap image sides consistently with reciprocal views of the paved section.

**Decisión de modelado**

Model the visible west-side drain and the gap between pavement and the covered area. Stop before the obscured drain continuation and verify the apron connection, shelter access and pylon footprint separately.

- local01:294 · [Mapillary 1106468314141738](https://www.mapillary.com/app/?pKey=1106468314141738) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.143265, -79.616303 · 31.7 m
- local01:295 · [Mapillary 784488807083801](https://www.mapillary.com/app/?pKey=784488807083801) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.142880, -79.616167 · 13.4 m

~~~sh
python3 field.py feature w621616541
~~~

## Calle del IDAAN · w365762201 · LOCAL01

[w365762201](https://www.openstreetmap.org/way/365762201) · 9.183897, -79.610637 · **hold**

**Observación**

LOCAL01 296 shows a grass bank and worn uphill tracks in approach context. LOCAL01 297 shows a blue roadside shelter whose relation to the target branch and mapped footpaths remains unclear.

**Contraste**

LOCAL01 296 looks northeast from the through road and shows a hillside track on the left, opposite the mapped branch side for that approach. LOCAL01 297 looks southeast across a paved foreground toward a shelter. Neither clearly traces the orange Calle del IDAAN branch past its mouth.

**Decisión de modelado**

Keep the pinned branch alignment. Hold the shelter placement, curb and footpath connections until an eastward view from the junction shows the branch mouth and the first bend.

- local01:296 · [Mapillary 356448013823327](https://www.mapillary.com/app/?pKey=356448013823327) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.183724, -79.610743 · 22.4 m
- local01:297 · [Mapillary 391707083846283](https://www.mapillary.com/app/?pKey=391707083846283) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.184036, -79.610727 · 18.3 m

~~~sh
python3 field.py feature w365762201
~~~

##  · w620933472 · LOCAL01

[w620933472](https://www.openstreetmap.org/way/620933472) · 9.163657, -79.616473 · **hold**

**Observación**

LOCAL01 298 shows a grassy road embankment and a sloping access at the edge of view. LOCAL01 299 shows a broad grassy verge, with the branch entrance hidden.

**Contraste**

LOCAL01 298 looks obliquely southeast from the north side and shows the through road beside a grassy bank. LOCAL01 299 looks east-northeast, with a pickup masking the edge by the mapped southeast branch. The turnoff is indistinct in both.

**Decisión de modelado**

Retain the mapped branch and hold its entrance grading, surface and any crossing. Verify the branch corner from the southeast looking back toward the through road, with the verge clear of vehicles.

- local01:298 · [Mapillary 1573648000086395](https://www.mapillary.com/app/?pKey=1573648000086395) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.163826, -79.616507 · 19.0 m
- local01:299 · [Mapillary 1595114317915610](https://www.mapillary.com/app/?pKey=1595114317915610) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.163600, -79.616614 · 16.7 m

~~~sh
python3 field.py feature w620933472
~~~

## Transbal · w208249638 · NORTH01

[w208249638](https://www.openstreetmap.org/way/208249638) · 9.141329, -79.623549 · **hold**

**Observación**

OSM v3 maps Transbal as industrial land use. The panel is filled by the target polygon at this crop. The supplied sample has no matched frame, nearby access line or building outline for the site.

**Contraste**

The cropped landuse=industrial fill identifies land use only. The empty nearby sample leaves structures and access unknown.

**Decisión de modelado**

Retain the full mapped boundary independently of the crop. Hold buildings, fencing, paving, yard levels and road links pending a wider plan and matched gate views.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w208249638
~~~

## Puente Sobre El Rio Chagres · w1257548424 · NORTH01

[w1257548424](https://www.openstreetmap.org/way/1257548424) · 9.204035, -79.626403 · **limited**

**Observación**

Opposing views 17 and 18 show asphalt, edge barriers and wooded approaches. Frame 19 shows a roadside guardrail and dense vegetation. The bridge outline aligns with w177689218, tagged primary, two lanes and layer 1, across Río Chagres w31299938.

**Contraste**

The man_made=bridge outline aligns with w177689218, tagged bridge=yes, layer=1 and lanes=2. Hatching in 18 and the roadside guardrail in 19 cannot establish another lane or a walkway.

**Decisión de modelado**

Keep one crossing over Río Chagres w31299938. Trace pavement to both banks independently of water and terrain. Hold supports, clearances, edge access and deck elevations pending side and underside views.

- north01:17 · [Mapillary 1115942876207835](https://www.mapillary.com/app/?pKey=1115942876207835) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-09 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.204315, -79.626372 · 31.2 m
- north01:18 · [Mapillary 448186850969931](https://www.mapillary.com/app/?pKey=448186850969931) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.203666, -79.626408 · 40.8 m
- north01:19 · [Mapillary 756110656415905](https://www.mapillary.com/app/?pKey=756110656415905) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.203905, -79.626364 · 15.0 m

~~~sh
python3 field.py feature w1257548424
~~~

## Zona Paga - Bahia 1 · w1135261723 · NORTH01

[w1135261723](https://www.openstreetmap.org/way/1135261723) · 9.131334, -79.615036 · **limited**

**Observación**

Frame 21 from the southeast in January 2024 and frame 22 from the north in April 2025 show ribbed panels, projecting eaves and yellow curb edges. Frame 20 is largely obscured. OSM places platform n13046794655, Puerta 1, near the center of Bahia 1. The visible openings remain unassigned.

**Contraste**

A truck blocks 20. Neither 21 nor 22 identifies Puerta 1 on the visible frontage, and nearby Bahia 2 w619260396 also carries building=yes and amenity=bus_station.

**Decisión de modelado**

Keep the two bay footprints and mapped platform distinct. Match both frontage ends before assigning canopy depth or doors. Hold step-free access and links to the crossing, steps and elevated bridge until both landings and levels are verified.

- north01:20 · [Mapillary 1469644466969303](https://www.mapillary.com/app/?pKey=1469644466969303) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.131411, -79.614876 · 19.5 m
- north01:21 · [Mapillary 467324089101515](https://www.mapillary.com/app/?pKey=467324089101515) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.131220, -79.614855 · 23.5 m
- north01:22 · [Mapillary 1076102014331360](https://www.mapillary.com/app/?pKey=1076102014331360) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-29 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.131598, -79.614990 · 29.7 m

~~~sh
python3 field.py feature w1135261723
~~~

## Gimnasio de Chilibre · w389761263 · NORTH01

[w389761263](https://www.openstreetmap.org/way/389761263) · 9.162354, -79.618036 · **hold**

**Observación**

Frames 23 and 25 show grass, a roadside sidewalk, floodlights and a distant low roof. Frame 24 is an oblique, glare-obscured approach. The target is tagged as a baseball pitch. Nearby w1135532362 is a separate basketball sports hall.

**Contraste**

The target carries leisure=pitch and sport=baseball. Glare and distance in 23–25 prevent assigning the low roof to the separate basketball hall w1135532362.

**Decisión de modelado**

Retain the pitch and hall as separate features. Check the roadside walk, verge and field edge from opposite sides before adding an entrance, field markings, roof geometry or a graded connection.

- north01:23 · [Mapillary 752878836451889](https://www.mapillary.com/app/?pKey=752878836451889) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.161953, -79.617410 · 81.9 m
- north01:24 · [Mapillary 2781104285373199](https://www.mapillary.com/app/?pKey=2781104285373199) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.162537, -79.617132 · 101.4 m
- north01:25 · [Mapillary 1055345635744765](https://www.mapillary.com/app/?pKey=1055345635744765) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.162152, -79.617318 · 82.1 m

~~~sh
python3 field.py feature w389761263
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
