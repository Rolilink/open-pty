[Arraiján Centro](README.md) · [#151](https://github.com/Rolilink/open-pty/issues/151)

# Arraiján Centro · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Vía Centenario · w1262628877 · CANAL01

[w1262628877](https://www.openstreetmap.org/way/1262628877) · 8.972535, -79.643458 · **limited**

**Observación**

OSM v2 maps two one-way, two-lane motorway bridges with concrete pavement at layer 1, w1262628877 east and w1262628880 west. Río Perico w835872424 crosses both in plan. January 2024 frames 33 and 35 show barriers and wooded margins. Frame 34 shows a striped barrier end side-on.

**Contraste**

OSM surface=concrete describes pavement. Frame 35 is on the western alignment and cannot establish the target bridge material or barrier layout.

**Decisión de modelado**

Trace each directed approach separately and keep stream flow continuous. Hold exact barrier assignment, shared or separate supports and stream clearance for a bank view.

- canal01:33 · [Mapillary 3731972910463916](https://www.mapillary.com/app/?pKey=3731972910463916) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.972612, -79.643528 · 11.5 m
- canal01:34 · [Mapillary 276462731907556](https://www.mapillary.com/app/?pKey=276462731907556) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.972413, -79.643459 · 13.5 m
- canal01:35 · [Mapillary 1004513014345239](https://www.mapillary.com/app/?pKey=1004513014345239) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.972281, -79.643629 · 33.8 m

~~~sh
python3 field.py feature w1262628877
~~~

## Vía Arraiján · w1263867485 · CANAL01

[w1263867485](https://www.openstreetmap.org/way/1263867485) · 8.938298, -79.641833 · **limited**

**Observación**

OSM v1 maps a layer 1 tertiary bridge on Vía Arraiján. Frame 36 from the south in January 2024 and 37 from the north in September 2024 show open rails, end posts and dense roadside vegetation. A narrow edge strip is visible in 37. Frame 38 shows a grassy verge.

**Contraste**

Frame 37 shows a narrow raised strip beside the right rail. Frame 38 faces the verge and cannot establish pedestrian continuity or the banks below.

**Decisión de modelado**

Retain the rails and check the deck ends against w1263867484 and w443640464 for shared nodes and smooth joins. Hold sidewalk status, width, underside and terrain clearance.

- canal01:36 · [Mapillary 1057602355547938](https://www.mapillary.com/app/?pKey=1057602355547938) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.938160, -79.641825 · 15.2 m
- canal01:37 · [Mapillary 1226759715125311](https://www.mapillary.com/app/?pKey=1226759715125311) · [angelort15](https://www.mapillary.com/app/user/angelort15) · 2024-09-03 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.938457, -79.641879 · 18.3 m
- canal01:38 · [Mapillary 25447163871565099](https://www.mapillary.com/app/?pKey=25447163871565099) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.938463, -79.641793 · 18.8 m

~~~sh
python3 field.py feature w1263867485
~~~

## Línea 3 (en construcción) · w1271397042 · CANAL01

[w1271397042](https://www.openstreetmap.org/way/1271397042) · 8.956721, -79.618432 · **limited**

**Observación**

OSM v12 tags layer 1 monorail construction beside parallel construction way w1318362661 and Panamericana w1337750752. January 2024 frame 39 shows a concrete beam, pier and work platform. Frames 40 and 41 show repeating elevated spans beside the road and wooded verge.

**Contraste**

The pier platform in 39 and repeated spans in 40–41 support the dated construction description. Parallel viaduct w1318362661 is only 3.8 m away.

**Decisión de modelado**

Preserve both layer 1 construction ways separately from w1337750752. Keep the road open beneath any confirmed overlap. Hold beam ownership, pier positions, heights and operating status.

- canal01:39 · [Mapillary 2086748481696639](https://www.mapillary.com/app/?pKey=2086748481696639) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956854, -79.618455 · 14.9 m
- canal01:40 · [Mapillary 25752405044346801](https://www.mapillary.com/app/?pKey=25752405044346801) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956953, -79.618275 · 31.0 m
- canal01:41 · [Mapillary 1085763419231859](https://www.mapillary.com/app/?pKey=1085763419231859) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956808, -79.618813 · 43.0 m

~~~sh
python3 field.py feature w1271397042
~~~

## Avenida Panamá Pacífico · w1307559072 · CANAL01

[w1307559072](https://www.openstreetmap.org/way/1307559072) · 8.953570, -79.589941 · **limited**

**Observación**

OSM v1 maps w1307559072 and w1307559081 as parallel one-way secondary bridges at layer 1. January 2024 frames 43–44 show beam undersides, paneled walls and an inclined wall edge at the crossing. Frame 42 gives limited underside detail.

**Contraste**

Frame 42 is dark and smeared. Frames 43–44 show a sloping wall edge below deck level without resolving the approach pavement profile.

**Decisión de modelado**

Trace each deck to its own end nodes. Preserve lower roadway continuity. Allow turns to w1337750754 or w97340964 only at verified directed connections. Hold wall assignment, ramp grades and clearance.

- canal01:42 · [Mapillary 851669293428892](https://www.mapillary.com/app/?pKey=851669293428892) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.953654, -79.589899 · 10.4 m
- canal01:43 · [Mapillary 329618402750754](https://www.mapillary.com/app/?pKey=329618402750754) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.953492, -79.589847 · 13.4 m
- canal01:44 · [Mapillary 786807156755939](https://www.mapillary.com/app/?pKey=786807156755939) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.953675, -79.590071 · 18.4 m

~~~sh
python3 field.py feature w1307559072
~~~

## Calle del Cedro · w630302398 · CURB01

[w630302398](https://www.openstreetmap.org/way/630302398) · 8.946401, -79.667949 · **hold**

**Observación**

CURB01 frame 126 supports a vegetated motorway shoulder there. CURB01 frame 127 confirms motorway context and leaves the Cedro spur and its junction out of view.

**Contraste**

CURB01 frame 126 (2024-01-10) looks across a paved motorway shoulder toward tall growth from the southeast. CURB01 frame 127 (2024-01-11) is an along-motorway view from farther southwest with lanes visible beyond an occlusion. The cameras sit on the southern corridor and the target rays leave it toward the short residential spur. The layered motorway bridge and nearby concrete Calle del Limón have separate tags. OSM v2 gives Cedro no surface tag.

**Decisión de modelado**

Keep Cedro's mapped residential alignment with unspecified surface. Preserve the motorway's mapped layer and check Cedro from the Limón junction looking along the spur, then look back from the other end for the surface, drainage and pedestrian edge.

- curb01:126 · [Mapillary 1543382983171735](https://www.mapillary.com/app/?pKey=1543382983171735) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.945868, -79.667274 · 94.7 m
- curb01:127 · [Mapillary 1200868781278078](https://www.mapillary.com/app/?pKey=1200868781278078) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.945267, -79.668487 · 138.6 m

~~~sh
python3 field.py feature w630302398
~~~

## Vía Juan Demóstenes Arosemena · w1262659145 · CURB01

[w1262659145](https://www.openstreetmap.org/way/1262659145) · 8.955272, -79.654583 · **limited**

**Observación**

CURB01 frame 129 supports different edges on the two sides of the visible approach. CURB01 frame 128 supports local overhead shade with its connection to the street or a stop unresolved. Neither frame resolves the pedestrian landings.

**Contraste**

CURB01 frame 128 (2024-01-10) faces a roofed edge and railings from the east side, with the foreground screening the street toward the station. CURB01 frame 129 (2024-01-11) is consistent with the northward approach from the south junction, with covered building frontage to the left and a fenced green edge to the right. OSM v1 marks a tertiary way. The steps w1262659151 and layer 1 footbridge w1262659152 are separate features whose connection and elevation are unresolved in the photos.

**Decisión de modelado**

Keep the tagged tertiary way, steps and footbridge on their mapped alignments and layers. Restrict frontage cues to the visible junction and hold details for the covered structure. Check both approaches at pedestrian height and take a side view of the step and footbridge landings.

- curb01:128 · [Mapillary 293097987189480](https://www.mapillary.com/app/?pKey=293097987189480) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.955360, -79.654325 · 30.0 m
- curb01:129 · [Mapillary 3633539493525466](https://www.mapillary.com/app/?pKey=3633539493525466) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.954995, -79.654527 · 31.3 m

~~~sh
python3 field.py feature w1262659145
~~~

## Calle Bethel · w623562616 · CURB01

[w623562616](https://www.openstreetmap.org/way/623562616) · 8.945483, -79.637865 · **hold**

**Observación**

CURB01 frame 130 shows a grass slope with planting and overhead lines. CURB01 frame 131 shows a possible adjoining access and a different grade. The target surface, retaining edge and runoff route remain unresolved.

**Contraste**

CURB01 frame 130 (2024-09-23) is from the northeast along the target bend, but faces across a grassy slope and shows little of the carriageway. CURB01 frame 131 (2024-09-23) is by the west junction and shows an unsealed-looking inclined access. Its tie to the bend is unclear because another residential line meets the area. OSM v6 gives the selected residential way no surface or pedestrian-edge detail.

**Decisión de modelado**

Retain the mapped residential alignment and existing terrain. Check from the west junction along the selected bend and back from the northeast junction. Include any surface transition, drain, retaining edge and break in the pedestrian verge.

- curb01:130 · [Mapillary 509233295375316](https://www.mapillary.com/app/?pKey=509233295375316) · [angelort15](https://www.mapillary.com/app/user/angelort15) · 2024-09-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.945862, -79.637700 · 45.7 m
- curb01:131 · [Mapillary 1273057530721390](https://www.mapillary.com/app/?pKey=1273057530721390) · [angelort15](https://www.mapillary.com/app/user/angelort15) · 2024-09-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.945223, -79.638478 · 73.3 m

~~~sh
python3 field.py feature w623562616
~~~

## Vía Arraiján · w623840426 · LOCAL01

[w623840426](https://www.openstreetmap.org/way/623840426) · 8.942141, -79.643917 · **limited**

**Observación**

LOCAL01 346 shows cropped white pavement bars and a raised roadside strip. LOCAL01 347 shows hard paving by the blue frontage, a utility pole and a grassy edge across the road.

**Contraste**

LOCAL01 346 looks southeast and 347 looks northwest along the v7 secondary way. The blue frontage switches from right to left, supporting the match.

**Decisión de modelado**

Model the visible paved frontage beside the blue wall and break it at the visible access. Stop at the photographed edges. Check a wider view of the junction for the full marking pattern, curb ramps and sidewalk continuity.

- local01:346 · [Mapillary 1395403148520231](https://www.mapillary.com/app/?pKey=1395403148520231) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.942329, -79.644070 · 26.7 m
- local01:347 · [Mapillary 2650530328430893](https://www.mapillary.com/app/?pKey=2650530328430893) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.942005, -79.643840 · 17.3 m

~~~sh
python3 field.py feature w623840426
~~~

## Avenida Las Acacias · w623840459 · LOCAL01

[w623840459](https://www.openstreetmap.org/way/623840459) · 8.922631, -79.655518 · **limited**

**Observación**

LOCAL01 348 shows a yellow center marking, a white edge stripe and a narrow paved margin below a low masonry wall. LOCAL01 349 shows a grassy bank, a rough access apron and canopy shade.

**Contraste**

LOCAL01 348 looks west and 349 looks east along the nearly east-west v11 tertiary way. The two-lane tag agrees with the marked pavement in 348. Shade in 349 obscures some markings and edge detail.

**Decisión de modelado**

Build the striped pavement and low wall only where exposed in 348, and use a grass bank and rough apron in the visible part of 349. Check the shaded edge for drainage and any separate walking or cycling space before extending the treatment.

- local01:348 · [Mapillary 746073060764370](https://www.mapillary.com/app/?pKey=746073060764370) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.922646, -79.655277 · 26.5 m
- local01:349 · [Mapillary 437789052206594](https://www.mapillary.com/app/?pKey=437789052206594) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.922625, -79.655907 · 42.8 m

~~~sh
python3 field.py feature w623840459
~~~

## Vía Arraiján · w443640464 · LOCAL01

[w443640464](https://www.openstreetmap.org/way/443640464) · 8.932381, -79.643180 · **limited**

**Observación**

LOCAL01 351 shows asphalt meeting sloped paved frontage aprons beneath shop awnings. LOCAL01 350 supplies junction context, with the curb transition and crossing area obscured.

**Contraste**

LOCAL01 351 looks south-southeast along the v11 tertiary approach. LOCAL01 350 looks northeast from the southwest leg toward the mapped junction, with a bus blocking the near corner.

**Decisión de modelado**

Model the visible apron-to-road transitions on the 351 approach and stop before the obscured corner. Check a clear view from the southwest leg for curb returns, crossing markings and pedestrian access.

- local01:350 · [Mapillary 1192733931720044](https://www.mapillary.com/app/?pKey=1192733931720044) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.932217, -79.643270 · 20.7 m
- local01:351 · [Mapillary 780674170873576](https://www.mapillary.com/app/?pKey=780674170873576) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.932544, -79.643235 · 19.1 m

~~~sh
python3 field.py feature w443640464
~~~

## Calle 1a · w443637528 · LOCAL01

[w443637528](https://www.openstreetmap.org/way/443637528) · 8.931842, -79.647560 · **hold**

**Observación**

Use LOCAL01 352 only as feeder context for the white edge stripe and mown verge. LOCAL01 353 shows vegetation beyond the roadside, with the target surface and entrance unresolved.

**Contraste**

LOCAL01 352 looks northwest along the mapped feeder. LOCAL01 353 looks northeast toward the v7 residential branch, but vegetation conceals the orange way's pavement and the junction mouth.

**Decisión de modelado**

Retain the pinned branch alignment and defer any branch-specific junction, curb or grade detail. Check an unobstructed view from the feeder into Calle 1a and a reverse view from inside the branch.

- local01:352 · [Mapillary 1077909526932421](https://www.mapillary.com/app/?pKey=1077909526932421) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.931683, -79.647443 · 21.8 m
- local01:353 · [Mapillary 1526807531583902](https://www.mapillary.com/app/?pKey=1526807531583902) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.931759, -79.647615 · 11.0 m

~~~sh
python3 field.py feature w443637528
~~~

## Via Loma Coba · w623562627 · LOCAL01

[w623562627](https://www.openstreetmap.org/way/623562627) · 8.941766, -79.637864 · **limited**

**Observación**

LOCAL01 354 shows yellow center marking beside a cut bank and overhead wires. LOCAL01 355 shows the bank opposite a concrete driveway apron and low masonry wall.

**Contraste**

LOCAL01 354 looks northeast and 355 southwest along the curved v7 secondary way. The exposed vegetated bank switches sides between views, consistent with reversing direction.

**Decisión de modelado**

Shape the visible cut bank outside the pavement and preserve the driveway as a separate sloped apron on the opposite edge. Stop at the blind bend and check the ditch and driveway drainage at the toe of the slope.

- local01:354 · [Mapillary 1641542396683905](https://www.mapillary.com/app/?pKey=1641542396683905) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.941662, -79.638001 · 18.9 m
- local01:355 · [Mapillary 1088211292302281](https://www.mapillary.com/app/?pKey=1088211292302281) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.941914, -79.637644 · 29.3 m

~~~sh
python3 field.py feature w623562627
~~~

## Avenida del Espavé · w624098863 · LOCAL01

[w624098863](https://www.openstreetmap.org/way/624098863) · 8.948738, -79.666151 · **limited**

**Observación**

LOCAL01 356 documents concrete joints and a sloped grass verge on the visible historical approach. LOCAL01 357 leaves the curb and junction connection unresolved.

**Contraste**

LOCAL01 356 looks northeast toward the mapped cross street and shows jointed paving consistent with the v3 concrete tag. LOCAL01 357 is a fixed southwest-facing view dominated by a wall and cannot verify the road edge. Both views are from 2015.

**Decisión de modelado**

Keep the tagged concrete material and limit any historical joint detail to the 356 approach. Hold the corner, wall and verge treatment for a current matched view that shows the junction and curb transitions.

- local01:356 · [Mapillary 462800241613819](https://www.mapillary.com/app/?pKey=462800241613819) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.948589, -79.666293 · 22.7 m
- local01:357 · [Mapillary 4062449227144906](https://www.mapillary.com/app/?pKey=4062449227144906) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.948816, -79.666035 · 15.5 m

~~~sh
python3 field.py feature w624098863
~~~

##  · w877636303 · LOCAL01

[w877636303](https://www.openstreetmap.org/way/877636303) · 8.948716, -79.671017 · **hold**

**Observación**

LOCAL01 358 shows an overhead span in the broader corridor. LOCAL01 359 shows a broad paved junction area. These views leave the link surface, pedestrian connections and crossing alignment unresolved.

**Contraste**

LOCAL01 358 looks southwest along the broad road under glare and traffic. LOCAL01 359 looks east-southeast toward the junction. Neither clearly traces the short transverse v1 residential link shown in orange.

**Decisión de modelado**

Preserve the pinned link and existing overhead structures. Defer new ramps, crossings and deck connections until a view from the link and a side view of the span establish each connection and its level.

- local01:358 · [Mapillary 2381354572055709](https://www.mapillary.com/app/?pKey=2381354572055709) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.948835, -79.670853 · 22.3 m
- local01:359 · [Mapillary 351254784391940](https://www.mapillary.com/app/?pKey=351254784391940) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.948770, -79.671211 · 22.2 m

~~~sh
python3 field.py feature w877636303
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
